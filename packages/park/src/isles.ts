// 岛往外长出来的四块：西边的椒火岛、北边的月光湾、西南的蒲公英崖、东南的糖霜赛道。
// 这里放它们的轮廓、小地形，和三条线（漂流的水槽、卡丁车的赛道、滑翔的圈）。
import { clamp, mix, noise, smooth2, ss, toLine, type V3 } from './math';
import { buildTrack, type Knot, type Track } from './track';

/** 椭圆的陆块：中心、半长 */
interface Lobe { x: number; z: number; a: number; b: number; seed: number }
const LOBES: readonly Lobe[] = [
  { x: -258, z: 54, a: 64, b: 70, seed: 1 }, { x: -208, z: 82, a: 34, b: 38, seed: 2 },                                  // 椒火岛
  { x: -46, z: -190, a: 44, b: 42, seed: 3 }, { x: 60, z: -204, a: 60, b: 50, seed: 4 }, { x: 4, z: -174, a: 64, b: 28, seed: 5 }, // 月光湾：东边一只大角、西边一只小角
  { x: -170, z: 150, a: 50, b: 45, seed: 6 },                                                                            // 蒲公英崖
  { x: 206, z: 140, a: 66, b: 54, seed: 7 }, { x: 160, z: 124, a: 34, b: 36, seed: 8 },                                   // 糖霜赛道
];
/** 咬进来的湾 */
const COVES = [{ x: -4, z: -240, r: 33 }] as const;
/** 光滑的取大：交界处填一点弧 */
const smax = (a: number, b: number, k: number): number => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.max(a, b) + h * h * k * 0.25; };
/** 主岛的岸线 c 加上长出来的几块 */
export function shore(c: number, x: number, z: number): number {
  let d = c;
  for (const l of LOBES) {
    const dx = (x - l.x) / l.a, dz = (z - l.z) / l.b, q = Math.hypot(dx, dz);
    if (q > 2.2) continue;
    const a = Math.atan2(dz, dx), k = 1 + 0.035 * Math.sin(3 * a + l.seed * 2.3) + 0.028 * Math.sin(5 * a + l.seed) + 0.03 * noise(x / 15 + l.seed * 7, z / 15);
    d = smax(d, (k - q) * Math.min(l.a, l.b), 18);
  }
  for (const o of COVES) d = -smax(-d, o.r + 2.4 * noise(x / 9, z / 9 + 5) - Math.hypot(x - o.x, z - o.z), 14);
  return d;
}

// ———— 椒火山和漂流 ————
export const VOLCANO = { x: -258, z: 46, r: 37, y: 29 };
const k = (x: number, y: number, z: number): Knot => ({ p: [x, y, z] });
/** 水面的中线：码头 → 小提升 → 树梢上的水渠 → 小落差 → 大提升 → 火山口 → 大落差 → 溅水池 → 急流回码头 */
export const FLUME: Track = buildTrack([
  k(-216, 3, 93), k(-224, 3, 94), k(-236, 3, 94), k(-242, 3.4, 94),
  k(-250, 7, 94), k(-256, 9.6, 93.6), k(-263, 10.2, 92), k(-275, 9.9, 90), k(-287, 9.6, 83), k(-294, 8.8, 75), k(-300, 5.4, 67), k(-304, 4.6, 59), k(-304.5, 4.5, 51), k(-300, 4.5, 46.2),
  k(-294, 5.6, 46), k(-280, 16.6, 46), k(-268, 26.2, 46), k(-263, 28.1, 46), k(-258, 28.3, 46), k(-252, 28.2, 46), k(-248, 27.3, 46), k(-243, 24, 46),
  k(-226, 8.2, 46), k(-219, 4.1, 46), k(-213, 3.3, 46.4), k(-206, 3.2, 49), k(-202.5, 3.2, 56), k(-205, 3.15, 64), k(-211, 3.1, 70), k(-209, 3.05, 79), k(-206, 3.05, 86), k(-209.5, 3, 92),
], 0.5);
const near = (t: Track, p: V3): number => { let b = 0, d = Infinity; t.frames.forEach((f, i) => { const e = Math.hypot(f.p[0] - p[0], f.p[1] - p[1], f.p[2] - p[2]); if (e < d) { d = e; b = i; } }); return b * t.step; };
/** 船停的地方、两段提升、火山口、大落差的顶和底 */
export const FLUME_MARKS = { stop: near(FLUME, [-231, 3, 94]), lift1: [near(FLUME, [-242, 3.4, 94]), near(FLUME, [-260, 10, 92.8])] as const, dip: near(FLUME, [-294, 8.8, 75]), lift2: [near(FLUME, [-297, 5, 46]), near(FLUME, [-263, 28.1, 46])] as const, crater: near(FLUME, [-258, 28.3, 46]), top: near(FLUME, [-248, 27.3, 46]), splash: near(FLUME, [-216, 3.6, 46]) };
/** 水槽里面一半多宽 */
export const FLUME_HALF = 2.1;

// ———— 糖霜赛道 ————
export const KART_LINE: readonly (readonly [number, number])[] = (() => { const p: [number, number][] = [[170, 150], [169, 134], [171, 118], [182, 106], [200, 103], [218, 108], [232, 103], [248, 110], [255, 126], [246, 140], [228, 142], [220, 151], [230, 163], [226, 176], [208, 180], [196, 168], [200, 150], [208, 134], [200, 123], [187, 128], [186, 144], [188, 160], [178, 168]]; const n = p.length; return smooth2([...p.slice(-2), ...p, ...p.slice(0, 3)], 8).slice(16, 16 + n * 8 + 1); })();
export const KART_HALF = 3.9;
/** 赛道按弧长等分；s = 0 在起点拱门底下，车往北开 */
export const KART: Track = (() => { const n = KART_LINE.length - 1, o = KART_LINE.reduce((b, q, i) => (i < n && Math.hypot(q[0] - 169, q[1] - 134) < Math.hypot(KART_LINE[b]![0] - 169, KART_LINE[b]![1] - 134) ? i : b), 0); return buildTrack(Array.from({ length: Math.floor(n / 2) }, (_, i) => { const q = KART_LINE[(o + i * 2) % n]!; return { p: [q[0], 0, q[1]] as V3 }; }), 0.5); })();
/** 每一点往哪边弯、弯多急（1 / 半径，正 = 右弯），前后抹匀过 */
export const KART_BEND: Float32Array = (() => {
  const F = KART.frames, n = F.length, raw = F.map((_, i) => { const a = F[(i - 4 + n) % n]!.t, b = F[(i + 4) % n]!.t; return (a[0] * b[2] - a[2] * b[0]) / (8 * KART.step); });
  return Float32Array.from(raw, (_, i) => { let s = 0; for (let k = -6; k <= 6; k++) s += raw[(i + k + n) % n]!; return s / 13; });
})();
/** 赛道上的高低：远端一道奶油坡，中间一个小鼓包 */
const kartHill = (x: number, z: number): number => 3.2 * ss(26, 4, Math.hypot(x - 252, z - 124)) + 1.7 * ss(15, 2, Math.hypot(x - 206, z - 178));
export const kartGap = (x: number, z: number): number => (x < 158 || x > 268 || z < 92 || z > 192 ? 60 : toLine(x, z, KART_LINE).d - KART_HALF);

// ———— 蒲公英崖 ————
export const BLUFF = { x: -172, z: 152, y: 13 };
/** 靶心浮台：滑翔最后落在这儿 */
export const RAFT = { x: -240, z: 148 };

/** 新地块上的地形：给公式算出来的高度 h，返回改过的 */
export function islesHeight(h: number, x: number, z: number, c: number): number {
  if (c < 0) return h;
  // 火山：锥子，口上凹下去一个坑
  const v = Math.hypot(x - VOLCANO.x, z - VOLCANO.z);
  if (v < VOLCANO.r + 4 && x < -190) {
    const rim = 9.5, up = clamp((VOLCANO.r - v) / (VOLCANO.r - rim)), ang = Math.atan2(z - VOLCANO.z, x - VOLCANO.x), rib = 1 - Math.abs(noise(ang * 3.1 + 9, v / 16)), y = mix(0, VOLCANO.y - 2.4, up ** 1.18) + up * (1 - up) * 13 * (rib ** 2.4 - 0.25) + 1.1 * noise(x / 4, z / 4) * ss(0, 0.2, up) * ss(1.02, 0.8, up);
    h = Math.max(h, 2.4 + y); if (v < rim + 1) h = mix(h, 25.4, ss(rim + 0.6, rim - 3.6, v));
  }
  // 蒲公英崖：朝路的一面缓，朝海的几面陡
  const d = Math.hypot(x - BLUFF.x, z - BLUFF.z) - 11;
  if (d < 40 && x < -120 && z > 100) { const land = clamp(((x - BLUFF.x) * 0.72 - (z - BLUFF.z) * 0.69) / Math.max(1, d + 11)), run = mix(13, 38, ss(-0.1, 0.75, land)), t = clamp(d / run); if (t < 1) h = Math.max(h, mix(BLUFF.y, 2.4, mix(t, ss(0, 1, t), 0.6))); }
  // 赛道：压平，带自己的起伏
  if (x > 156 && z > 90) { const g = kartGap(x, z); if (g < 8) h = mix(h, 2.4 + kartHill(x, z), ss(7, 0.8, g)); }
  // 水槽贴着地走的地方把坡削开
  if (x < -190 && z > 30) { let cut = Infinity; for (let i = 0; i < FLUME.frames.length; i += 3) { const p = FLUME.frames[i]!.p, e = Math.hypot(p[0] - x, p[2] - z); if (e < 12) cut = Math.min(cut, p[1] - 0.95 + Math.max(0, e - 2.9) * 1.6); } h = Math.min(h, Math.max(cut, 2.1)); }
  return h;
}

/** 离新地块上占了地方的东西（赛道、水槽、火山、塔底）多远：草、树、路边的小件都躲开。负 = 在里面 */
export function isleGap(x: number, z: number): number {
  let d = kartGap(x, z);
  if (x < -190 && z > 0) { d = Math.min(d, Math.hypot(x - VOLCANO.x, z - VOLCANO.z) - VOLCANO.r - 1); if (z > 36 && z < 104) d = Math.min(d, toLine(x, z, FLUME_FLAT).d - FLUME_HALF - 0.7); }
  return Math.min(d, Math.hypot(x - BLUFF.x, z - BLUFF.z) - 5);
}
const FLUME_FLAT = FLUME.frames.filter((_, i) => i % 4 === 0).map((f) => [f.p[0], f.p[2]] as const);
