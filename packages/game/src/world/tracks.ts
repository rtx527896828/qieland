// 过山车和小火车的轨道：两根管轨、脊梁、横撑、落地的柱子，沿样条现算。
import type { Instance, Material, Renderer } from '@dream/engine';
import { COASTER, RAIL, add, buildTrack, cross, len, sub, unit, type Frame, type Ground, type Track, type V3, railGap } from '@qie/park';
import type { Palette } from '../palette';

export class Build {
  /** 手机上：管子只要一半的边 */
  constructor(private readonly lite = false) {}
  P: number[] = []; N: number[] = []; U: number[] = []; I: number[] = [];
  /** 沿一串截面拉一根管子：at(i) = 圆心和两个横向的方向 */
  sweep(rings: readonly { c: V3; a: V3; b: V3 }[], ra: number, rb: number, sides: number): void {
    if (this.lite) sides = Math.max(3, sides >> 1);
    const s0 = this.P.length / 3;
    let run = 0;
    rings.forEach((q, i) => {
      if (i) run += len(sub(q.c, rings[i - 1]!.c));
      for (let k = 0; k <= sides; k++) { const t = (k / sides) * Math.PI * 2, x = Math.cos(t), y = Math.sin(t), n = unit(add([q.a[0] * x / ra, q.a[1] * x / ra, q.a[2] * x / ra], q.b, y / rb)); this.P.push(q.c[0] + q.a[0] * x * ra + q.b[0] * y * rb, q.c[1] + q.a[1] * x * ra + q.b[1] * y * rb, q.c[2] + q.a[2] * x * ra + q.b[2] * y * rb); this.N.push(...n); this.U.push(k / sides, run); }
    });
    for (let i = 0; i + 1 < rings.length; i++) for (let k = 0; k < sides; k++) { const a = s0 + i * (sides + 1) + k, b = a + sides + 1; this.I.push(a, b, a + 1, a + 1, b, b + 1); }
  }
  rod(a: V3, b: V3, r: number, sides = 8, r2 = r): void { const t = unit(sub(b, a)), x = unit(cross(t, Math.abs(t[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0])), y = cross(x, t); void r2; this.sweep([{ c: a, a: x, b: y }, { c: b, a: x, b: y }], r, r, sides); }
  /** 长方块：中心、三个方向、半长 */
  box(c: V3, x: V3, y: V3, z: V3, hx: number, hy: number, hz: number): void {
    for (const [n, u, v, hn, hu, hv] of [[x, y, z, hx, hy, hz], [y, z, x, hy, hz, hx], [z, x, y, hz, hx, hy]] as const) for (const s of [-1, 1]) {
      const b = this.P.length / 3;
      for (const [p, q] of [[-1, -1], [1, -1], [1, 1], [-1, 1]] as const) { this.P.push(...([0, 1, 2].map((i) => c[i]! + n[i]! * hn * s + u[i]! * hu * p + v[i]! * hv * q) as V3)); this.N.push(n[0] * s, n[1] * s, n[2] * s); this.U.push(p, q); }
      if (s > 0) this.I.push(b, b + 1, b + 2, b, b + 2, b + 3); else this.I.push(b, b + 2, b + 1, b, b + 3, b + 2);
    }
  }
  add(r: Renderer, pal: Palette, name: string, mat: string, shadow = true): Instance | null { return this.put(r, pal.get(mat), name, shadow); }
  put(r: Renderer, mat: Material, name: string, shadow = true): Instance | null {
    if (!this.I.length) return null;
    const P = new Float32Array(this.P), lo: V3 = [1e9, 1e9, 1e9], hi: V3 = [-1e9, -1e9, -1e9];
    for (let i = 0; i < P.length; i++) { lo[i % 3] = Math.min(lo[i % 3]!, P[i]!); hi[i % 3] = Math.max(hi[i % 3]!, P[i]!); }
    return r.addStatic(r.createMesh({ name, positions: P, normals: new Float32Array(this.N), uvs: new Float32Array(this.U), indices: new Uint32Array(this.I), submeshes: [{ material: 0, start: 0, count: this.I.length }], bounds: { min: lo, max: hi } }, [mat]), { castShadow: shadow });
  }
}
const at = (f: Frame, side: number, up: number): V3 => add(add(f.p, f.r, side), f.u, up);

export function createCoasterTrack(r: Renderer, pal: Palette, ground: Ground, lite = false): { posts: { x: number; z: number; y: number }[] } {
  const F = COASTER.frames, n = F.length, SEG = 60, posts: { x: number; z: number; y: number }[] = [];
  for (let s = 0; s < n; s += SEG) {
    const rail = new Build(lite), spine = new Build(lite), tie = new Build(lite), list = Array.from({ length: Math.min(SEG, n - s) + 1 }, (_, i) => F[(s + i) % n]!);
    for (const q of [-0.5, 0.5]) rail.sweep(list.map((f) => ({ c: at(f, q, -0.07), a: f.r, b: f.u })), 0.075, 0.075, 8);
    spine.sweep(list.map((f) => ({ c: at(f, 0, -0.62), a: f.r, b: f.u })), 0.2, 0.2, 10);
    list.forEach((f, i) => { if (i % 2 || i === list.length - 1) return; for (const q of [-1, 1]) tie.rod(at(f, 0.5 * q, -0.1), at(f, 0.1 * q, -0.6), 0.038, 6); tie.rod(at(f, -0.5, -0.12), at(f, 0.5, -0.12), 0.034, 6); });
    rail.add(r, pal, `coaster-rail-${s}`, 'paint_cream'); spine.add(r, pal, `coaster-spine-${s}`, 'paint_aubergine'); tie.add(r, pal, `coaster-tie-${s}`, 'paint_lilac');
  }
  // 柱子：站在脊梁底下，直着下去；底下还有别的轨道的地方不立，左右错开找空当
  const post = new Build(lite), foot = new Build(lite);
  const free = (x: number, z: number, top: number, from: number): boolean => F.every((f, i) => { const d = Math.min(Math.abs(i - from), n - Math.abs(i - from)); return d < 6 || f.p[1] > top + 1.5 || Math.hypot(f.p[0] - x, f.p[2] - z) > 1.9; });
  for (let i = 8; i < n; i += 13) {
    const f = F[i]!, c = at(f, 0, -0.7);
    if (f.u[1] < 0.35 || Math.abs(f.p[2] + 40) < 1.5 && f.p[0] > 62 && f.p[0] < 94) continue;
    const g = ground.at(c[0], c[2]), h = c[1] - g;
    if (h < 1.2 || railGap(c[0], c[2]) < 3 || !free(c[0], c[2], c[1], i)) continue;
    const rr = 0.16 + Math.min(0.2, h * 0.006);
    post.rod([c[0], g - 0.4, c[2]], c, rr, 12); foot.rod([c[0], g - 0.4, c[2]], [c[0], g + 0.35, c[2]], rr + 0.26, 12); foot.box([c[0], g + 0.36, c[2]], [1, 0, 0], [0, 1, 0], [0, 0, 1], rr + 0.2, 0.03, rr + 0.2);
    posts.push({ x: c[0], z: c[2], y: c[1] });
    if (h > 11) for (const q of [-1, 1]) { // 高的地方加一对斜撑
      const y = c[1] - h * 0.18, w = 1.8 + h * 0.16, e: V3 = [c[0] + f.r[0] * w * q, 0, c[2] + f.r[2] * w * q], eg = ground.at(e[0], e[2]);
      if (railGap(e[0], e[2]) < 3 || !free(e[0], e[2], y, i) || !free((e[0] + c[0]) / 2, (e[2] + c[2]) / 2, y, i)) continue;
      post.rod([e[0], eg - 0.4, e[2]], [c[0], y, c[2]], rr * 0.72, 10); foot.rod([e[0], eg - 0.4, e[2]], [e[0], eg + 0.3, e[2]], rr + 0.12, 12); posts.push({ x: e[0], z: e[2], y });
    }
  }
  // 竖圈：两边各立一根，顶上一道横梁吊着
  const top = F.reduce((m, f, i) => (f.u[1] < F[m]!.u[1] ? i : m), 0), t = F[top]!, tp = at(t, 0, -0.7);
  for (const q of [-1, 1]) { const x = tp[0] + 4.6 * q, g = ground.at(x, tp[2]); post.rod([x, g - 0.4, tp[2]], [x, tp[1] + 0.2, tp[2]], 0.3, 12); foot.rod([x, g - 0.4, tp[2]], [x, g + 0.35, tp[2]], 0.56, 12); posts.push({ x, z: tp[2], y: tp[1] }); }
  post.rod([tp[0] - 4.8, tp[1], tp[2]], [tp[0] + 4.8, tp[1], tp[2]], 0.22, 12);
  post.add(r, pal, 'coaster-posts', 'paint_lilac'); foot.add(r, pal, 'coaster-feet', 'trim_cream');
  // 轨道贴着地的地方，人从旁边走不能穿过去
  F.forEach((f, i) => { if (i % 2 === 0 && f.p[1] - ground.at(f.p[0], f.p[2]) < 2.6) posts.push({ x: f.p[0], z: f.p[2], y: f.p[1] + 0.2 }); });
  return { posts };
}

/** 环岛火车的轨道：跟着地走，过河的地方架木桥 */
export function createRailway(r: Renderer, pal: Palette, ground: Ground, lite = false): Track {
  const lv = RAIL.slice(0, -1).map(([x, z]) => Math.max(2.35, ground.at(x, z)));
  const soft = lv.map((_, i) => { let s = 0; for (let k = -3; k <= 3; k++) s += lv[(i + k + lv.length) % lv.length]!; return s / 7; });
  const track = buildTrack(RAIL.slice(0, -1).map(([x, z], i) => ({ p: [x, soft[i]! + 0.22, z] as V3 })), 0.8), F = track.frames, n = F.length, SEG = 80;
  for (let s = 0; s < n; s += SEG) {
    const rail = new Build(lite), tie = new Build(lite), bed = new Build(lite), wood = new Build(lite), list = Array.from({ length: Math.min(SEG, n - s) + 1 }, (_, i) => F[(s + i) % n]!);
    for (const q of [-0.45, 0.45]) rail.sweep(list.map((f) => ({ c: at(f, q, -0.06), a: f.r, b: f.u })), 0.04, 0.065, 6);
    list.forEach((f, i) => {
      if (i === list.length - 1) return;
      const g = ground.at(f.p[0], f.p[2]), h = f.p[1] - g;
      const street = Math.abs(f.p[0]) < 13 && f.p[2] > 0 || Math.abs(f.p[2] - 52) < 4.5 && f.p[0] > 0; // 过街的地方轨枕埋在石头里
      if (!street) tie.box(at(f, 0, -0.19), f.r, f.u, f.t, 0.82, 0.07, 0.13);
      if (h > 1 && i % 5 === 0) { for (const q of [-0.8, 0.8]) wood.rod(add(at(f, q * 1.35, 0), [0, 1, 0], -(f.p[1] - ground.at(f.p[0] + f.r[0] * q * 1.35, f.p[2] + f.r[2] * q * 1.35)) - 0.5), at(f, q, -0.45), 0.13, 8); wood.box(at(f, 0, -0.42), f.r, f.u, f.t, 1.05, 0.1, 0.12); }
      if (h > 1) wood.box(at(f, 0, -0.3), f.r, f.u, f.t, 0.95, 0.04, 0.42);
    });
    void bed;
    rail.add(r, pal, `rail-${s}`, 'metal_steel', false); tie.add(r, pal, `tie-${s}`, 'timber_dark', false); wood.add(r, pal, `trestle-${s}`, 'timber_raw');
  }
  return track;
}
