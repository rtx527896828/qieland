// 地面有多高、地上铺着什么。先按公式算成 1 米一格的表，之后都查表（草、树、走路每帧问很多次）。
import { COASTER } from './coaster';
import { BRIDGES, CASTLE, FLAT, HUB, LAKE, MOUNT, RIDES, RIVER, BOOTHS, pathGap, railGap } from './layout';
import { VOLCANO, islesHeight, kartGap, shore } from './isles';
import { clamp, fbm, mix, noise, ss, toLine } from './math';

export const X0 = -354, Z0 = -276, NX = 660, NZ = 500; // 格点数 = NX + 1、NZ + 1，1 米一格
/** 离海岸多远：岛上为正 */
export function coast(x: number, z: number): number {
  const dx = x / 214, dz = (z - 10) / 181, a = Math.atan2(dz, dx);
  const k = 1 + 0.028 * Math.sin(3 * a + 1) + 0.022 * Math.sin(5 * a + 2.1) + 0.012 * Math.sin(9 * a + 0.4) + 0.012 * noise(x / 19, z / 19);
  return shore((k - Math.hypot(dx, dz)) * 190, x, z);
}
/** 离湖岸、河岸多远：水里为正 */
export function inland(x: number, z: number): number {
  const wob = noise(x / 11 + 40, z / 11) * 1.3, near = Math.abs(x) < 16 ? 0 : 1; // 桥头两边岸线收直
  const lake = (1 - Math.hypot((x - LAKE.x) / LAKE.a, (z - LAKE.z) / LAKE.b)) * 19 + wob * near;
  return Math.max(lake, 4.6 + wob * 0.6 - toLine(x, z, RIVER).d);
}
const flats = [
  { x: 0, z: 160, r: 30 }, { x: HUB.x, z: HUB.z, r: 30 }, ...Object.values(RIDES).filter((r) => !/ferris_frame|dandelion|kart/.test(r.id)).map((r) => ({ x: r.x, z: r.z, r: 17 })), ...Object.values(BOOTHS).map((b) => ({ x: b.x, z: b.z, r: 7 })),
  { x: -128, z: 66, r: 8 }, { x: -100, z: 24, r: 11 }, { x: 52, z: 66, r: 8 },
];
/** 离城堡台地的边多远 */
const court = (x: number, z: number): number => Math.hypot(Math.max(0, Math.abs(x - CASTLE.x) - 25), Math.max(0, Math.abs(z + 76) - 20)) - 8;

export function rawHeight(x: number, z: number): number {
  const c = coast(x, z);
  let h = mix(-7, FLAT, ss(-30, 15, c + noise(x / 7, z / 7) * 1.2));
  if (c > 0) {
    let calm = ss(1, 16, Math.min(pathGap(x, z), railGap(x, z) - 2, ...flats.map((f) => Math.hypot(x - f.x, z - f.z) - f.r)));
    calm *= ss(8, 40, c);
    h += calm * (0.7 + 1.6 * fbm(x / 34, z / 34, 3) + 1.3 * ss(0.1, 0.6, noise(x / 60 + 3, z / 60 - 8)));
    // 城堡的台地：南边的坡缓（坡道从桥头上去），别的边陡
    const south = z > CASTLE.z + 24, d = Math.max(0, court(x, z)), run = south ? mix(26, 40, ss(24, 4, Math.abs(x))) : 24, t = clamp(d / run), e = mix(t, ss(0, 1, t), 0.55);
    if (t < 1) h = mix(CASTLE.y, Math.min(h, FLAT + 0.5), e);
    // 水晶山
    const m = Math.hypot((x - MOUNT.x) / 42, (z - MOUNT.z) / 36);
    if (m < 1.1) {
      const ridge = 1 - Math.abs(noise(x / 13, z / 13)), k = Math.pow(1 - ss(0.05, 1.08, m), 1.25);
      h += k * (24 + 13 * ridge + 3 * noise(x / 4, z / 4)) * ss(-0.5, 5, pathGap(x, z)) * ss(2.2, 15, railGap(x, z));
    }
    h = islesHeight(h, x, z, c);
  }
  // 湖和河：岸边一条缓坡下去
  const w = inland(x, z);
  if (w > -7 && c > -8) h = mix(h, Math.min(h, mix(0.35, -2.6, ss(0, 7, w))), ss(-6, 0.2, w));
  // 桥头：岸边的缓坡不能从桥面底下就开始往下掉，垫平到桥身里面一米，两边再斜下去
  for (const b of BRIDGES) {
    const u = Math.abs(x - b.x) - b.hw - 0.6, v = Math.abs(z - b.z) - b.hd;
    if (u < 5 && v > -3 && v < 9) h = Math.max(h, mix(h, FLAT, ss(4, 0, u) * ss(-3, -1, v)));
  }
  // 过山车经过的地方把山削开
  if (x > 40 && x < 170 && z > -140 && z < -24) {
    let cut = Infinity;
    for (let i = 0; i < COASTER.frames.length; i += 3) {
      const p = COASTER.frames[i]!.p, d = Math.hypot(p[0] - x, p[2] - z);
      if (d < 12) cut = Math.min(cut, p[1] - 2.2 + Math.max(0, d - 2.6) * 1.9);
    }
    h = Math.min(h, Math.max(cut, FLAT - 0.4));
  }
  return h;
}

export interface Ground { readonly h: Float32Array; at(x: number, z: number): number; normal(x: number, z: number): [number, number, number] }
export const heights = (): Float32Array => Float32Array.from({ length: (NX + 1) * (NZ + 1) }, (_, k) => rawHeight(X0 + (k % (NX + 1)), Z0 + Math.floor(k / (NX + 1))));
/** h = heights() 的结果（游戏里从烘好的文件读） */
export function buildGround(h: Float32Array): Ground {
  const W = NX + 1;
  const at = (x: number, z: number): number => {
    const u = clamp(x - X0, 0, NX - 1e-3), v = clamp(z - Z0, 0, NZ - 1e-3), i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, k = j * W + i;
    return mix(mix(h[k]!, h[k + 1]!, a), mix(h[k + W]!, h[k + W + 1]!, a), b);
  };
  return { h, at, normal: (x, z) => { const a = at(x - 0.6, z) - at(x + 0.6, z), b = at(x, z - 0.6) - at(x, z + 0.6), l = Math.hypot(a, 1.2, b); return [a / l, 1.2 / l, b / l]; } };
}

/** 地上铺什么：八种料各占多少。顺序：草、土、沙、岩石、奶油铺石、紫灰铺石、碎石、砖红铺石 */
export const LAYERS = ['grass', 'soil', 'sand', 'rock', 'cobbleA', 'cobbleB', 'gravel', 'brick'] as const;
export function cover(x: number, z: number, y: number, slope: number, out: Float32Array): void {
  out.fill(0);
  const c = coast(x, z), w = inland(x, z), n = noise(x / 5, z / 5);
  out[0] = 1;
  const put = (i: number, k: number): void => { if (k <= 0) return; for (let j = 0; j < 8; j++) out[j]! *= 1 - k; out[i]! += k; };
  put(1, 0.55 * ss(0.1, 0.45, fbm(x / 26 + 9, z / 26) + n * 0.08) * ss(20, 60, c) * (x < -60 ? 1 : 0.35));
  const m = Math.hypot((x - MOUNT.x) / 42, (z - MOUNT.z) / 36);
  put(3, ss(1.12, 0.92, m + n * 0.05) * ss(3, 5, y));
  put(1, 0.6 * ss(0.8, 0.68, slope) * ss(1.05, 1.3, m)); // 水晶山自己是岩石，不露土
  put(2, ss(15, 9, c + n * 2) * ss(4, 2.6, y));
  put(2, ss(-2.6, -0.8, w + n * 0.8) * ss(2.2, 1.4, y));
  // 椒火山：红土坡，夹着一道道岩石；糖霜赛道：巧克力色的土
  if (x < -190) { const v = Math.hypot(x - VOLCANO.x, z - VOLCANO.z) + n * 1.5; put(1, ss(VOLCANO.r + 1, VOLCANO.r - 3, v)); put(0, 0.55 * ss(VOLCANO.r - 13, VOLCANO.r - 5, v) * ss(0.05, 0.4, fbm(x / 7, z / 7) + n * 0.1) * ss(VOLCANO.r + 1, VOLCANO.r - 2, v)); put(3, ss(12, 10, v)); }
  put(1, ss(0.1, -0.1, kartGap(x, z)));
  const rail = railGap(x, z);
  put(6, ss(1.9, 1.5, rail + n * 0.15));
  for (const pave of [2, 1, 0] as const) put(pave === 2 ? 6 : 4 + pave, ss(0.12, -0.12, Math.min(pathGap(x, z, pave), yards(x, z, pave))));
  // 广场的花纹：砖红和奶油色的一圈圈，中间八瓣；大街两边各一条砖红的人行道
  const hx = x - HUB.x, hz = z - HUB.z, hr = Math.hypot(hx, hz);
  if (hr < HUB.r) {
    const a = Math.atan2(hx, hz), petal = 13.6 + 3.6 * Math.abs(Math.cos(a * 4));
    const red = hr < 9.4 ? 0 : Math.max(ss(petal, petal - 0.3, hr) * ss(9.2, 9.6, hr), ss(19.2, 19.5, hr) * ss(21, 20.7, hr), ss(22.4, 22.7, hr) * ss(25.4, 25.1, hr));
    put(7, red);
  }
  if (z > 77 && z < 150) put(7, ss(4.9, 5.15, Math.abs(x)) * ss(9.4, 9.1, Math.abs(x)));
  if (z > 158 && z < 179 && Math.abs(x) < 26) { const d = Math.hypot(x, z - 169); put(7, Math.max(ss(5.6, 5.3, d) * ss(3.6, 3.9, d), ss(9.6, 9.3, d) * ss(7.4, 7.7, d))); }
  if (Math.hypot(x - 58, z - 110) < 14) { const d = Math.hypot(x - 58, z - 110); put(7, ss(11.4, 11.7, d)); }
  if (Math.abs(x) < 22 && Math.abs(z + 56) < 6.5) put(7, ss(0.3, 0, Math.abs(Math.abs(z + 56) - 4.6) - 0.5));
}
/** 路以外铺着石头的场地：离边多远，负 = 在里面 */
export function yards(x: number, z: number, pave?: 0 | 1 | 2): number {
  const box = (cx: number, cz: number, hw: number, hd: number): number => Math.max(Math.abs(x - cx) - hw, Math.abs(z - cz) - hd), disc = (cx: number, cz: number, r: number): number => Math.hypot(x - cx, z - cz) - r;
  let d = 60;
  if (pave !== 1 && pave !== 2) d = Math.min(d, disc(HUB.x, HUB.z, HUB.r), box(0, 169, 26, 10), box(0, -56, 22, 6.5), disc(58, 110, 14), disc(104, 121.5, 14), box(150, 28, 15, 14), box(98, 52, 18, 15), box(0, 118, 9, 32), box(159, 134, 5.6, 14));
  if (pave !== 0 && pave !== 2) d = Math.min(d, box(78, -34, 16, 9), disc(2, -182, 13), disc(-37, -191, 7), disc(49, -201, 8));
  if (pave !== 0 && pave !== 1) d = Math.min(d, disc(-74, 104, 12), disc(-112, -72, 13), box(-100, 36, 12, 8), disc(-128, 62, 8), box(-230, 102, 12, 5), disc(-172, 152, 10));
  return d;
}
