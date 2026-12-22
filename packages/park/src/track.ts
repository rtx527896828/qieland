// 轨道：一圈控制点 → 按弧长等分的样条，每一点有位置、前进方向、朝上方向。过山车和环岛火车都用它。
import { add, clamp, cross, dot, len, lerp3, sub, unit, type V3 } from './math';

export interface Knot { p: V3; /** 朝上的方向；不给就按 bank 倾斜 */ up?: V3; /** 往弯里倾多少度（正 = 往右倒） */ bank?: number }
export interface Frame { p: V3; t: V3; u: V3; r: V3 }
export interface Track { readonly length: number; readonly step: number; readonly frames: readonly Frame[]; at(s: number): Frame }

export function buildTrack(knots: readonly Knot[], step = 0.5): Track {
  const n = knots.length, up = (k: Knot, t: V3): V3 => {
    if (k.up) return unit(k.up);
    const r = unit(cross(t, [0, 1, 0])), u = cross(r, t), b = ((k.bank ?? 0) * Math.PI) / 180;
    return unit(add([u[0] * Math.cos(b), u[1] * Math.cos(b), u[2] * Math.cos(b)], r, Math.sin(b)));
  };
  const P = (i: number): V3 => knots[((i % n) + n) % n]!.p;
  // 向心参数化的 Catmull–Rom：控制点疏密不匀也不打结
  const raw: { p: V3; k: number }[] = [];
  for (let i = 0; i < n; i++) {
    const [a, b, c, d] = [P(i - 1), P(i), P(i + 1), P(i + 2)];
    const t1 = Math.sqrt(len(sub(b, a))) || 1e-3, t2 = t1 + (Math.sqrt(len(sub(c, b))) || 1e-3), t3 = t2 + (Math.sqrt(len(sub(d, c))) || 1e-3);
    const m = 40;
    for (let j = 0; j < m; j++) {
      const t = t1 + ((t2 - t1) * j) / m, w = (p: V3, q: V3, ta: number, tb: number): V3 => lerp3(p, q, (t - ta) / (tb - ta));
      const A1 = w(a, b, 0, t1), A2 = w(b, c, t1, t2), A3 = w(c, d, t2, t3), B1 = w(A1, A2, 0, t2), B2 = w(A2, A3, t1, t3);
      raw.push({ p: w(B1, B2, t1, t2), k: i + j / m });
    }
  }
  const L = [0];
  for (let i = 0; i < raw.length; i++) L.push(L[i]! + len(sub(raw[(i + 1) % raw.length]!.p, raw[i]!.p)));
  const length = L.at(-1)!, count = Math.round(length / step), st = length / count;
  const pts: { p: V3; k: number }[] = [];
  for (let i = 0, j = 0; i < count; i++) {
    while (L[j + 1]! < i * st) j++;
    const u = (i * st - L[j]!) / (L[j + 1]! - L[j]! || 1), a = raw[j]!, b = raw[(j + 1) % raw.length]!;
    pts.push({ p: lerp3(a.p, b.p, u), k: a.k + u * ((b.k - a.k + n) % n) });
  }
  const tan = (i: number): V3 => unit(sub(pts[(i + 1) % count]!.p, pts[(i - 1 + count) % count]!.p));
  const tk = knots.map((_, i) => { let best = 0, bd = Infinity; pts.forEach((q, j) => { const d = len(sub(q.p, P(i))); if (d < bd) { bd = d; best = j; } }); return tan(best); });
  const ups = knots.map((k, i) => up(k, tk[i]!));
  const frames = pts.map((q, i): Frame => {
    const t = tan(i), a = Math.floor(q.k) % n, f = q.k - Math.floor(q.k), e = f * f * (3 - 2 * f);
    const w = lerp3(ups[a]!, ups[(a + 1) % n]!, e), u = unit(add(w, t, -dot(w, t)));
    return { p: q.p, t, u, r: cross(t, u) };
  });
  return {
    length, step: st, frames,
    at(s) {
      const x = (((s % length) + length) % length) / st, i = Math.floor(x) % count, k = clamp(x - Math.floor(x)), a = frames[i]!, b = frames[(i + 1) % count]!;
      const t = unit(lerp3(a.t, b.t, k)), w = lerp3(a.u, b.u, k), u = unit(add(w, t, -dot(w, t)));
      return { p: lerp3(a.p, b.p, k), t, u, r: cross(t, u) };
    },
  };
}
