// 糖霜赛道的路面：巧克力路面、粉白相间的糖果路沿、起点棋盘格、加速带；急弯外侧的威化墙和箭头牌。沿样条现算，分段建，看不见的整段不画。
import type { Renderer } from '@dream/engine';
import { KART, KART_BEND, KART_HALF as H, add, type Frame, type Ground, type V3, type World } from '@qie/park';
import type { Models } from '../models';
import type { Palette } from '../palette';
import { basis } from '../puppet';
import type { Near } from './near';
import { Build } from './tracks';

/** 加速带：沿赛道多远、偏多少（右为正） */
export const PADS: readonly (readonly [s: number, u: number])[] = [[50, 1.3], [150, -0.6], [250, 1], [318, -1.2]];
const SEG = 128;
export async function createKartTrack(r: Renderer, pal: Palette, models: Models, ground: Ground, world: World, near: Near): Promise<void> {
  const F = KART.frames, n = F.length, up = (x: number, z: number, y: number): V3 => [x, ground.at(x, z) + y, z];
  const at = (f: Frame, u: number, y: number): V3 => up(f.p[0] + f.r[0] * u, f.p[2] + f.r[2] * u, y);
  const quad = (b: Build, a: V3, c: V3, d: V3, e: V3): void => { const o = b.P.length / 3, g = ground.normal(a[0], a[2]); b.P.push(...a, ...c, ...d, ...e); b.N.push(...g, ...g, ...g, ...g); b.U.push(0, 0, 1, 0, 1, 1, 0, 1); b.I.push(o, o + 1, o + 2, o, o + 2, o + 3); };
  for (let s = 0; s < n; s += SEG) {
    const road = new Build(), dash = new Build(), curb = [new Build(), new Build()] as const, m = Math.min(SEG, n - s), list = Array.from({ length: m + 1 }, (_, i) => F[(s + i) % n]!);
    const COL = [-H - 0.1, -H / 2, 0, H / 2, H + 0.1], rows = list.filter((_, i) => i % 2 === 0 || i === m);
    rows.forEach((f, i) => { for (const u of COL) { const p = at(f, u, 0.055); road.P.push(...p); road.N.push(...ground.normal(p[0], p[2])); road.U.push(u, i); } if (i) for (let k = 0; k < 4; k++) { const a = (i - 1) * 5 + k; road.I.push(a, a + 1, a + 5, a + 1, a + 6, a + 5); } });
    for (let i = 0; i < m; i++) {
      const f = list[i]!, g = list[i + 1]!, q = s + i;
      if (q % 8 < 4 && q > 4) quad(dash, at(f, -0.09, 0.075), at(f, 0.09, 0.075), at(g, 0.09, 0.075), at(g, -0.09, 0.075)); // 中间的虚线
      if (q % 2 === 0) { // 路沿：一块一米，倒圆的一条糖
        const e = list[Math.min(m, i + 2)]!, b = curb[(q / 2) % 2]!;
        for (const k of [-1, 1]) { const prof: [number, number][] = [[0, 0.02], [0.05, 0.1], [0.24, 0.15], [0.43, 0.1], [0.48, -0.1]], o = b.P.length / 3; for (const w of [f, e]) prof.forEach(([u, y], j) => { b.P.push(...at(w, k * (H + u), y)); const t = (j - 2) * 0.45, c = Math.cos(t), v = Math.sin(t) * k; b.N.push(w.r[0] * v, c, w.r[2] * v); b.U.push(j / 4, 0); }); for (let j = 0; j < 4; j++) if (k > 0) b.I.push(o + j, o + j + 1, o + j + 5, o + j + 1, o + j + 6, o + j + 5); else b.I.push(o + j, o + j + 5, o + j + 1, o + j + 1, o + j + 5, o + j + 6); }
      }
    }
    road.add(r, pal, `kart-road-${s}`, 'track_choco', false); dash.add(r, pal, `kart-dash-${s}`, 'paint_cream', false); curb[0].add(r, pal, `kart-curb-a-${s}`, 'paint_pink', false); curb[1].add(r, pal, `kart-curb-b-${s}`, 'paint_white', false);
  }
  // 起点线：三排棋盘格
  const chk = [new Build(), new Build()] as const;
  for (let i = 0; i < 3; i++) for (let k = 0; k < 12; k++) { const a = F[(n + i * 2 - 3) % n]!, b = F[(n + i * 2 - 1) % n]!, w = (H * 2) / 12, u = -H + k * w; quad(chk[(i + k) % 2]!, at(a, u, 0.08), at(a, u + w, 0.08), at(b, u + w, 0.08), at(b, u, 0.08)); }
  chk[0].add(r, pal, 'kart-start-a', 'paint_white', false); chk[1].add(r, pal, 'kart-start-b', 'paint_brown', false);
  // 加速带：粉底上三道发光的箭头
  const pad = new Build(), glow = new Build();
  for (const [s, u] of PADS) { const p = (d: number, v: number, y: number): V3 => at(KART.at(s + d), u + v, y); for (let i = 0; i < 5; i++) quad(pad, p(i, -1.05, 0.08), p(i, 1.05, 0.08), p(i + 1, 1.05, 0.08), p(i + 1, -1.05, 0.08)); for (let i = 0; i < 3; i++) for (const k of [-1, 1]) { const a = p(0.4 + i * 1.5, k * 0.85, 0.11), b = p(1.3 + i * 1.5, 0, 0.11), c = p(1.9 + i * 1.5, 0, 0.11), d = p(1.0 + i * 1.5, k * 0.85, 0.11); if (k < 0) quad(glow, a, b, c, d); else quad(glow, d, c, b, a); } }
  pad.add(r, pal, 'kart-pads', 'paint_lilac', false); glow.add(r, pal, 'kart-pads-glow', 'bulb_yellow', false);
  // 急弯外侧：威化墙，弯心对面一块箭头牌
  if (!models.has('rides/wafer_wall')) return;
  const [wall, left, right] = await Promise.all(['wafer_wall', 'kart_sign_l', 'kart_sign'].map((k) => models.load(`rides/${k}`)));
  const face = (f: Frame, u: number, turn: 1 | -1): { p: V3; m: Float32Array } => { const p = at(f, u, 0), d: V3 = [f.r[0] * turn, 0, f.r[2] * turn], l = Math.hypot(d[0], d[2]); d[0] /= l; d[2] /= l; return { p, m: basis(p, [-d[2], 0, d[0]], [0, 1, 0], d) }; };
  for (let i = 0; i < n; i += 7) {
    const k = KART_BEND[i]!; if (Math.abs(k) < 0.055) continue;
    const out = -Math.sign(k), w = face(F[i]!, out * (H + 1.15), k > 0 ? 1 : -1);
    if (F.some((g, j) => { const e = Math.min(Math.abs(j - i), n - Math.abs(j - i)); return e > 40 && Math.hypot(g.p[0] - w.p[0], g.p[2] - w.p[2]) < H + 0.8; })) continue; // 旁边就是另一段赛道
    near.add(r.addStatic(wall!.mesh, { matrix: w.m, castShadow: false }), w.p[0], w.p[2], 1.2); world.add({ x: w.p[0], z: w.p[2], hw: 1.6, hd: 0.25, yaw: Math.atan2(w.m[8]!, w.m[10]!), y0: w.p[1] - 1, y1: w.p[1] + 1, cam: false });
  }
  const top: number[] = []; KART_BEND.forEach((k, i) => { if (Math.abs(k) > 0.08 && Array.from({ length: 61 }, (_, j) => Math.abs(KART_BEND[(i + j - 30 + n) % n]!)).every((q) => q <= Math.abs(k))) top.push(i); });
  for (const i of top) {
    // 牌子立在进弯的车正前方：弯心往外、再往前一点，脸冲着开过来的车
    const k = KART_BEND[i]!, f = F[i]!, b = F[(i - 16 + n) % n]!, u = -Math.sign(k) * (H + 3.4), p = at(f, u, 0), d: V3 = [b.p[0] - p[0], 0, b.p[2] - p[2]], l = Math.hypot(d[0], d[2]); d[0] /= l; d[2] /= l;
    if (F.some((g) => Math.hypot(g.p[0] - p[0], g.p[2] - p[2]) < H + 1.6)) continue;
    near.add(r.addStatic((k > 0 ? right : left)!.mesh, { matrix: basis(p, [-d[2], 0, d[0]], [0, 1, 0], d) }), p[0], p[2], 2.4); world.add({ x: p[0], z: p[2], hw: 1.5, hd: 0.2, yaw: Math.atan2(d[0], d[2]), y0: p[1] - 1, y1: p[1] + 2.4, cam: false });
  }
  void add;
}
