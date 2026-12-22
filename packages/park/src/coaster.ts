// 水晶矿山飞车：绕着紫水晶山的一圈轨道，和车在上面怎么跑（重力加摩擦，提升段由链条拖着，进站刹车）。
import { clamp, type V3 } from './math';
import { buildTrack, type Knot, type Track } from './track';

/** 车站：轨道沿 x 穿过，车头朝 +x */
export const STATION = { x: 78, z: -40, y: 4.0, half: 13 };
const k = (x: number, y: number, z: number, bank = 0): Knot => ({ p: [x, y, z], bank });
/** 竖着的一圈：从 (x, y, z) 朝 +z 进去，往上翻一整圈，出来时往 +x 挪开 shift */
function loop(x: number, y: number, z: number, r: number, shift: number): Knot[] {
  const out: Knot[] = [];
  for (let i = 0; i <= 10; i++) {
    const a = (i / 10) * Math.PI * 2, rr = r * (1 + 0.16 * Math.cos(a)); // 底下大、顶上小，头不会被压得太狠
    out.push({ p: [x + (shift * i) / 10, y + r * 1.16 - rr * Math.cos(a), z + rr * Math.sin(a) * 0.92], up: [0, Math.cos(a), -Math.sin(a)] });
  }
  return out;
}
export const KNOTS: readonly Knot[] = [
  k(65, 4, -40), k(78, 4, -40), k(91, 4, -40),
  k(112, 4.2, -37, 8), k(136, 4.6, -40, -18), k(153, 5.4, -54, -22),
  k(160, 11, -74), k(160, 24, -94), k(154, 36, -112, -10),                                  // 提升
  k(138, 41, -124, -26), k(122, 41.5, -127, -8),                                              // 山顶，看得见整座园子
  k(104, 24, -125), k(88, 7.5, -122), k(70, 6.6, -114, -42),                                  // 第一个大落差，压着弯出来
  ...loop(61, 5, -92, 8.4, 5.6),
  k(67.5, 6.4, -80, -20), k(74, 13.5, -69, -24), k(88, 18.5, -60), k(102, 10, -56),              // 浮空坡
  k(116, 6.2, -53), k(132, 7.5, -56, -30), k(143, 13, -68, -48),                               // 穿过晶洞
  k(140, 18, -84, -52), k(127, 21, -91, -46), k(113, 21.5, -88, -34), k(102, 18, -79, -20),     // 盘着山腰转
  k(92, 9.5, -73, 14), k(78, 4.9, -74, 0), k(62, 5.2, -67, -26), k(50, 5.6, -57, -40), k(47, 5, -46, -40), k(54, 4.1, -40.4, -8),
];
export const COASTER: Track = buildTrack(KNOTS);
const nearest = (p: V3): number => { let b = 0, d = Infinity; COASTER.frames.forEach((f, i) => { const e = Math.hypot(f.p[0] - p[0], f.p[1] - p[1], f.p[2] - p[2]); if (e < d) { d = e; b = i; } }); return b * COASTER.step; };
/** 停车点（车头在站台中间偏前）、提升段的头尾、晶洞 */
export const MARKS = { stop: nearest([STATION.x + 6, STATION.y, STATION.z]), liftFrom: nearest([153, 5.4, -54]), liftTo: nearest([122, 41.5, -127]), gate: nearest([116, 6.2, -53]), loop: nearest([63, 23, -92]) };
export const CARS = 5, SPACING = 2.9, G = 9.81;

export interface CoasterState { s: number; v: number; /** 座位上的人感到的竖直方向的力（g，1 = 平常，< 0.3 = 浮起来） */ g: number; lift: boolean; done: boolean; t: number }
export const startCoaster = (): CoasterState => ({ s: MARKS.stop, v: 0, g: 1, lift: false, done: false, t: 0 });
/** 往前推 dt 秒。跑完一圈回到停车点 done = true */
export function stepCoaster(c: CoasterState, dt: number): void {
  if (c.done) return;
  const n = Math.max(1, Math.ceil(dt / (1 / 120))), h = dt / n;
  for (let i = 0; i < n; i++) {
    c.t += h;
    // 整列车的重量摊在几节上：取每节处的坡度平均，翻坡才像一列车
    let slope = 0;
    for (let j = 0; j < CARS; j++) slope += COASTER.at(c.s - j * SPACING).t[1];
    slope /= CARS;
    c.lift = c.s % COASTER.length > MARKS.liftFrom && c.s % COASTER.length < MARKS.liftTo - 6;
    const left = COASTER.length + MARKS.stop - c.s;
    if (c.lift) c.v += (7 - c.v) * Math.min(1, h * 1.6);
    else if (c.s < MARKS.liftFrom) c.v += ((c.s < MARKS.stop + 14 ? 5 : 9.5) - c.v) * Math.min(1, h * 0.9);
    else c.v += (-G * slope - 0.012 * G - 0.0016 * c.v * c.v) * h;
    if (left < 30) c.v = Math.min(c.v, Math.sqrt(2 * 2.4 * Math.max(0, left)) + 0.12);
    c.v = Math.max(c.v, left < 30 ? 0.12 : 3.5);
    c.s += c.v * h;
    if (left <= 0.02) { c.done = true; c.v = 0; c.s = MARKS.stop; }
  }
  // 向心加速度（弯曲程度 × 速度²）加上重力，投到座位的上方
  const mid = c.s - ((CARS - 1) / 2) * SPACING, a = COASTER.at(mid - 1.5), b = COASTER.at(mid + 1.5), m = COASTER.at(mid);
  const acc = [0, 1, 2].map((j) => ((b.t[j]! - a.t[j]!) / 3) * c.v * c.v) as V3;
  const g = (acc[0] * m.u[0] + (acc[1] + G) * m.u[1] + acc[2] * m.u[2]) / G;
  c.g += (clamp(g, -2, 6) - c.g) * Math.min(1, dt * 8);
}
