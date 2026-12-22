// 城堡上空的烟花：一段段编排好的，不是随机乱放。菊花、垂柳、圆环、爱心、茄子；从左右对称的单发，到一排齐射，最后满天金柳。
import type { Renderer } from '@dream/engine';
import { type V3 } from '@qie/park';

type Kind = 'mum' | 'willow' | 'ring' | 'heart' | 'eggplant' | 'crackle' | 'double';
interface Cue { t: number; x: number; y: number; z: number; kind: Kind; c: number; s: number }
interface Shell { cue: Cue; from: V3; t: number; rise: number; trail: number }
const COL: readonly V3[] = [[1, 0.09, 0.12], [1, 0.42, 0.06], [0.12, 0.85, 0.28], [0.12, 0.32, 1], [0.5, 0.12, 1], [1, 0.2, 0.5], [1, 0.62, 0.22]];
const Z = -104; // 城堡后面：从广场看正好开在塔顶上
/** 一套约 62 秒，放完从头来 */
const SHOW: readonly Cue[] = (() => {
  const q: Cue[] = [], add = (t: number, x: number, y: number, kind: Kind, c: number, s = 1, z = Z): void => void q.push({ t, x, y, z, kind, c, s });
  for (let i = 0; i < 4; i++) { const x = 26 + i * 17; add(i * 1.9, -x, 82 + i * 7, 'mum', i); add(i * 1.9 + 0.25, x, 82 + i * 7, 'mum', i); }
  add(8.5, 0, 112, 'double', 4, 1.4);
  for (let i = 0; i < 7; i++) add(11.5 + i * 0.28, -72 + i * 24, 74 + Math.sin((i / 6) * Math.PI) * 30, 'ring', i % 7, 0.9);
  add(15.5, -44, 98, 'willow', 6, 1.2); add(15.8, 44, 98, 'willow', 6, 1.2); add(18.6, 0, 108, 'heart', 5, 1.2);
  add(22.5, 0, 112, 'eggplant', 4, 1.5); add(25.2, -58, 92, 'eggplant', 4); add(25.5, 58, 92, 'eggplant', 4);
  for (let i = 0; i < 10; i++) add(29.5 + i * 0.5, (i % 2 ? 1 : -1) * (14 + i * 7), 78 + (i % 4) * 11, i % 3 === 2 ? 'crackle' : 'mum', (i * 3) % 7, 0.95);
  add(36.5, -34, 100, 'double', 2, 1.2); add(36.8, 34, 100, 'double', 0, 1.2); add(39, 0, 120, 'willow', 6, 1.7);
  for (let i = 0; i < 9; i++) add(43 + i * 0.14, -84 + i * 21, 80 + Math.abs(i - 4) * 7, 'crackle', 6, 0.9);
  for (let i = 0; i < 12; i++) add(47 + i * 0.36, Math.sin(i * 2.4) * 78, 76 + ((i * 17) % 44), (['mum', 'ring', 'double'] as const)[i % 3]!, i % 7, 1.05);
  for (let i = 0; i < 5; i++) add(52.6 + i * 0.12, -72 + i * 36, 104 + (2 - Math.abs(i - 2)) * 9, 'willow', 6, 1.6);
  add(54.6, 0, 116, 'eggplant', 4, 1.9);
  return q.sort((a, b) => a.t - b.t);
})();
const LEN = 63;

export function createFireworks(r: Renderer, rnd: () => number, onBang: (d: number) => void): { update(dt: number, eye: V3): void; reset(): void } {
  let t = 0, next = 0; const shells: Shell[] = [], emit = r.particles.emit.bind(r.particles);
  const star = (p: V3, v: V3, a: V3, b: V3, life: number, size: number, k = 1.7, gravity = 4, drag = 1.25, stretch = 0.1): void => void emit({ position: p, velocity: v, life, size, sizeEnd: size * 0.4, color: [a[0] * k, a[1] * k, a[2] * k, 1], colorEnd: [b[0] * k * 0.35, b[1] * k * 0.35, b[2] * k * 0.35, 0], gravity, drag, additive: 1, stretch, shape: 'spark' });
  const ball = (i: number, n: number): V3 => { const u = 1 - (2 * (i + rnd())) / n, a = i * 2.39996 + rnd() * 0.2, s = Math.sqrt(Math.max(0, 1 - u * u)); return [Math.cos(a) * s, u, Math.sin(a) * s]; };
  const globe = (p: V3, n: number, v: number, a: V3, b: V3, life: number, size: number, k?: number, g?: number, drag?: number, stretch?: number): void => { for (let i = 0; i < n; i++) { const d = ball(i, n), q = v * (0.93 + rnd() * 0.1); star(p, [d[0] * q, d[1] * q, d[2] * q], a, b, life * (0.8 + rnd() * 0.35), size, k, g, drag, stretch); } };
  /** 平面上的图案，正面朝大街 */
  const shape = (p: V3, pts: readonly (readonly [number, number, V3])[], s: number): void => { for (const [x, y, c] of pts) star(p, [x * s, y * s, (rnd() - 0.5) * 3], c, c, 3.2 + rnd() * 0.3, 2.3, 2.3, 1.6, 1.7, 0.02); };
  const heart = Array.from({ length: 110 }, (_, i) => { const a = (i / 110) * Math.PI * 2; return [(16 * Math.sin(a) ** 3) / 16, (13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a)) / 16, COL[5]!] as const; });
  // 茄子：胖身子一圈、中间填一些，顶上绿萼和弯把
  const plump = Array.from({ length: 200 }, (_, i) => {
    if (i < 104) { const a = (i / 104) * Math.PI * 2, y = Math.sin(a), w = 0.52 + 0.2 * (0.5 - y / 2); return [Math.cos(a) * w, y * 0.86 - 0.12, COL[4]!] as const; }
    if (i < 150) { const a = i * 2.4, q = Math.sqrt((i - 103) / 47) * 0.42; return [Math.cos(a) * q, Math.sin(a) * q * 1.5 - 0.22, COL[5]!] as const; }
    if (i < 188) { const k = ((i - 150) / 38) * 2 - 1; return [k * 0.52, 0.72 - Math.abs(Math.sin(k * 7)) * 0.2 - k * k * 0.16, COL[2]!] as const; }
    const k = (i - 188) / 11; return [k * k * 0.18, 0.76 + k * 0.34, COL[2]!] as const;
  });
  const burst = ({ kind, c, s }: Cue, p: V3): void => {
    const a = COL[c % 7]!, b = COL[(c + 2) % 7]!, gold: V3 = [1, 0.68, 0.28];
    if (kind === 'mum') { globe(p, 250, 92 * s, a, b, 2.5, 1.05, 1.7, 4, 1.25, 0.12); globe(p, 60, 36 * s, b, b, 2, 0.9); }
    else if (kind === 'double') { globe(p, 260, 98 * s, a, a, 2.6, 1.1); globe(p, 150, 58 * s, b, b, 2.4, 1); globe(p, 50, 24 * s, [1, 1, 0.9], gold, 1.8, 0.9); }
    else if (kind === 'willow') globe(p, 300, 62 * s, gold, [1, 0.35, 0.06], 4.6, 0.8, 1.6, 6.5, 0.95, 0.34);
    else if (kind === 'crackle') { globe(p, 130, 66 * s, gold, [1, 1, 0.9], 1.7, 0.85); for (let i = 0; i < 90; i++) { const d = ball(i, 90), q = 42 * s * (0.4 + rnd() * 0.7); emit({ position: [p[0] + d[0] * q, p[1] + d[1] * q, p[2] + d[2] * q], velocity: [0, -3, 0], life: 1.2 + rnd() * 1.4, size: 0.02, sizeEnd: 1.6, color: [0.2, 0.2, 0.2, 0.2], colorEnd: [3, 2.7, 2, 1], additive: 1, shape: 'dot' }); } }
    else if (kind === 'ring') { const e = rnd() * 0.9 - 0.45; for (let i = 0; i < 100; i++) { const q = (i / 100) * Math.PI * 2, v = 80 * s; star(p, [Math.cos(q) * v, Math.sin(q) * v * Math.cos(e), Math.sin(q) * v * Math.sin(e)], a, b, 2.4, 1.1); } globe(p, 40, 26 * s, b, b, 1.9, 0.9); }
    else shape(p, kind === 'heart' ? heart : plump, 84 * s);
    emit({ position: p, life: 0.25, size: 6 * s, sizeEnd: 16 * s, color: [1.6, 1.4, 1.1, 0.3], colorEnd: [a[0], a[1], a[2], 0], additive: 1, shape: 'dot' });
    r.lights.flash({ position: p, color: [0.45 + 0.55 * a[0], 0.4 + 0.6 * a[1], 0.4 + 0.6 * a[2]], intensity: 0.7, radius: 300, life: 0.7 });
  };
  return {
    reset() { t = next = 0; shells.length = 0; },
    update(dt, eye) {
      t += dt; if (t > LEN) { t = 0; next = 0; }
      for (; next < SHOW.length && SHOW[next]!.t <= t; next++) { const cue = SHOW[next]!; shells.push({ cue, from: [cue.x * 0.72, 12, cue.z], t: 0, rise: 1.35, trail: 0 }); }
      for (let i = shells.length - 1; i >= 0; i--) {
        const q = shells[i]!; q.t += dt; const k = Math.min(1, q.t / q.rise), e = 1 - (1 - k) ** 2, p: V3 = [q.from[0] + (q.cue.x - q.from[0]) * e, q.from[1] + (q.cue.y - q.from[1]) * e, q.cue.z];
        for (q.trail += dt * 60; q.trail > 1; q.trail--) star(p, [(rnd() - 0.5) * 2, -4, (rnd() - 0.5) * 2], [1, 0.75, 0.4], [1, 0.4, 0.1], 0.5, 0.35, 1.8, 3, 1, 0.1);
        if (k >= 1) { shells.splice(i, 1); burst(q.cue, p); onBang(Math.hypot(p[0] - eye[0], p[1] - eye[1], p[2] - eye[2])); }
      }
    },
  };
}
