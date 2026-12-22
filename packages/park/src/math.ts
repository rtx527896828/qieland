export type V3 = [number, number, number];
export const clamp = (x: number, a = 0, b = 1): number => Math.min(b, Math.max(a, x));
export const mix = (a: number, b: number, k: number): number => a + (b - a) * k;
export const ss = (a: number, b: number, x: number): number => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const add = (a: V3, b: V3, k = 1): V3 => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k];
export const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
export const dot = (a: V3, b: V3): number => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
export const cross = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const len = (a: V3): number => Math.hypot(a[0], a[1], a[2]);
export const unit = (a: V3): V3 => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
export const lerp3 = (a: V3, b: V3, k: number): V3 => [mix(a[0], b[0], k), mix(a[1], b[1], k), mix(a[2], b[2], k)];
/** 角度收进 −π…π */
export const wrap = (a: number): number => ((((a + Math.PI) % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2)) - Math.PI;

/** 按种子的随机数 0..1 */
export function rng(seed: number): () => number {
  let s = seed | 0;
  return () => {
    s = (s + 0x6d2b79f5) | 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const hash = (i: number, j: number): number => {
  let h = (i * 374761393 + j * 668265263) | 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
};
/** 平滑的噪声 −1..1 */
export function noise(x: number, z: number): number {
  const i = Math.floor(x), j = Math.floor(z), u = x - i, v = z - j;
  const a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v);
  return mix(mix(hash(i, j), hash(i + 1, j), a), mix(hash(i, j + 1), hash(i + 1, j + 1), a), b) * 2 - 1;
}
export const fbm = (x: number, z: number, n = 4): number => { let s = 0, a = 0.5; for (let i = 0; i < n; i++) { s += a * noise(x + i * 17.3, z - i * 9.1); x *= 2.03; z *= 2.03; a *= 0.5; } return s; };

/** 折线八段一组，各组先记下外接圆：离得远的整组跳过，结果和一段段算一样。种草、撒树一秒要问几万次 */
interface Seg { ax: number; az: number; dx: number; dz: number; l: number; run: number }
interface Bunch { x: number; z: number; r: number; segs: Seg[] }
const bunches = new WeakMap<object, Bunch[]>();
function bunchUp(line: readonly (readonly [number, number])[]): Bunch[] {
  const segs: Seg[] = [], out: Bunch[] = []; let run = 0;
  for (let i = 0; i + 1 < line.length; i++) { const [ax, az] = line[i]!, dx = line[i + 1]![0] - ax, dz = line[i + 1]![1] - az, l = Math.hypot(dx, dz) || 1e-9; segs.push({ ax, az, dx, dz, l, run }); run += l; }
  for (let i = 0; i < segs.length; i += 8) {
    const g = segs.slice(i, i + 8), p = g.flatMap((q) => [[q.ax, q.az], [q.ax + q.dx, q.az + q.dz]] as const), xs = p.map((q) => q[0]), zs = p.map((q) => q[1]);
    const x = (Math.min(...xs) + Math.max(...xs)) / 2, z = (Math.min(...zs) + Math.max(...zs)) / 2;
    out.push({ x, z, r: Math.max(...p.map((q) => Math.hypot(q[0] - x, q[1] - z))), segs: g });
  }
  bunches.set(line, out);
  return out;
}
/** 点到折线的距离（平面上）、最近点在哪一段的多远处。line 传进来以后不要再改 */
export function toLine(x: number, z: number, line: readonly (readonly [number, number])[]): { d: number; s: number } {
  let best = Infinity, at = 0;
  for (const b of bunches.get(line) ?? bunchUp(line)) {
    const ex = x - b.x, ez = z - b.z, far = best + b.r;
    if (ex * ex + ez * ez > far * far) continue;
    for (const { ax, az, dx, dz, l, run } of b.segs) {
      const t = clamp(((x - ax) * dx + (z - az) * dz) / (l * l)), px = x - ax - dx * t, pz = z - az - dz * t, d = Math.sqrt(px * px + pz * pz);
      if (d < best) { best = d; at = run + t * l; }
    }
  }
  return { d: best, s: at };
}
/** 过这些点的光滑折线 */
export function smooth2(p: readonly (readonly [number, number])[], per = 6): [number, number][] {
  const out: [number, number][] = [], g = (i: number): readonly [number, number] => p[clamp(i, 0, p.length - 1)]!;
  for (let i = 0; i + 1 < p.length; i++) for (let k = 0; k < per; k++) {
    const t = k / per, c = (n: 0 | 1): number => { const a = g(i - 1)[n], b = g(i)[n], d = g(i + 1)[n], e = g(i + 2)[n]; return 0.5 * (2 * b + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (3 * b - a - 3 * d + e) * t ** 3); };
    out.push([c(0), c(1)]);
  }
  out.push([...p.at(-1)!]);
  return out;
}
