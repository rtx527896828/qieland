// 漂流的水槽：木板拼的 U 形槽、水面、底下的木架；火山坡上淌下来的岩浆。都沿样条现算，一段一段分开建，看不见的整段不画。
import type { Material, Renderer } from '@dream/engine';
import { FLUME, FLUME_HALF, VOLCANO, add, type Frame, type Ground, type V3 } from '@qie/park';
import type { Palette } from '../palette';
import type { Near } from './near';
import { Build } from './tracks';

/** 水面往下多深是槽底、槽帮比水面高多少 */
const DEEP = 0.62, RIM = 0.42, SEG = 48;
export function createFlume(r: Renderer, pal: Palette, ground: Ground, near: Near): { posts: { x: number; z: number; y: number }[] } {
  const F = FLUME.frames, n = F.length, posts: { x: number; z: number; y: number }[] = [];
  // 槽不跟着坡往两边歪：横向永远是平的
  const side = (f: Frame): V3 => { const l = Math.hypot(f.t[0], f.t[2]) || 1; return [-f.t[2] / l, 0, f.t[0] / l]; };
  const water = r.createMaterial({ name: 'flume-water', kind: 'pbr', baseColor: [0.08, 0.36, 0.4, 1], roughness: 0.08, specular: 0.07, outline: false });
  const at = (f: Frame, s: number, y: number): V3 => { const q = side(f); return [f.p[0] + q[0] * s, f.p[1] + y, f.p[2] + q[2] * s]; };
  for (let s = 0; s < n; s += SEG) {
    const list = Array.from({ length: Math.min(SEG, n - s) / 2 + 1 }, (_, i) => F[(s + i * 2) % n]!), wood = new Build(), rim = new Build(), wet = new Build(), prop = new Build(), H = FLUME_HALF;
    // 槽身：里外两层，底和两帮
    const strip = (b: Build, a: readonly [number, number], c: readonly [number, number], up: (f: Frame) => V3): void => { const o = b.P.length / 3; list.forEach((f, i) => { b.P.push(...at(f, a[0], a[1]), ...at(f, c[0], c[1])); const m = up(f); b.N.push(...m, ...m); b.U.push(0, i, 1, i); if (i) { const k = o + i * 2 - 2; b.I.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); } }); };
    const out = (k: number) => (f: Frame): V3 => { const q = side(f); return [q[0] * k, 0, q[2] * k]; };
    strip(wood, [-H, -DEEP], [H, -DEEP], () => [0, 1, 0]);
    strip(wood, [-H, RIM], [-H, -DEEP], out(1)); strip(wood, [H, -DEEP], [H, RIM], out(-1));
    strip(wood, [-H - 0.12, -DEEP - 0.12], [-H - 0.12, RIM], out(-1)); strip(wood, [H + 0.12, RIM], [H + 0.12, -DEEP - 0.12], out(1));
    strip(wood, [H + 0.12, -DEEP - 0.12], [-H - 0.12, -DEEP - 0.12], () => [0, -1, 0]);
    strip(wet, [-H, 0], [H, 0], () => [0, 1, 0]);
    for (const q of [-1, 1]) rim.sweep(list.map((f) => ({ c: at(f, q * (H + 0.06), RIM), a: side(f), b: [0, 1, 0] as V3 })), 0.13, 0.09, 6);
    list.forEach((f, i) => {
      if (i === list.length - 1) return;
      const g = ground.at(f.p[0], f.p[2]), h = f.p[1] - DEEP - g, q = side(f), t: V3 = [q[2], 0, -q[0]];
      if (i % 2 === 0) for (const k of [-1, 1]) rim.box(at(f, k * (H + 0.19), -0.12), q, [0, 1, 0], t, 0.07, 0.6, 0.09); // 外面的立筋
      if (i % 4 === 0 && h > 0.35) {
        prop.box(at(f, 0, -DEEP - 0.22), q, [0, 1, 0], t, H + 0.45, 0.1, 0.13);
        for (const k of [-1, 1]) { const top = at(f, k * (H + 0.1), -DEEP - 0.3), w = 0.25 + h * 0.09, foot = at(f, k * (H + 0.1 + w), 0), y = ground.at(foot[0], foot[2]); if (top[1] - y < 0.2) continue; prop.rod([foot[0], y - 0.4, foot[2]], top, 0.15, 7); if (h > 1) posts.push({ x: foot[0], z: foot[2], y: top[1] }); }
        if (h > 2.4) for (let y = 1.8; y < h - 0.4; y += 2.6) { const a = at(f, H + 0.1 + (h - y) * 0.09, -DEEP - h + y), b = at(f, -H - 0.1 - (h - y) * 0.09, -DEEP - h + y); prop.rod(a, b, 0.09, 6); if (y + 2.6 < h) prop.rod(a, at(f, -H - 0.1 - (h - y - 2.4) * 0.09, -DEEP - h + y + 2.4), 0.07, 5); }
      }
      if (h < 2) posts.push({ x: f.p[0], z: f.p[2], y: f.p[1] + RIM });
    });
    const mid = list[list.length >> 1]!.p;
    for (const i of [wood.add(r, pal, `flume-${s}`, 'wood_raw'), prop.add(r, pal, `flume-prop-${s}`, 'timber_raw')]) if (i) near.add(i, mid[0], mid[2], 9); // 离远了不投影
    rim.add(r, pal, `flume-rim-${s}`, 'timber_dark', false); wet.put(r, water, `flume-water-${s}`, false);
  }
  createLava(r, pal.get('lava'), ground);
  return { posts };
}
/** 几条岩浆从火山口往下淌，贴着坡走，越往下越细 */
function createLava(r: Renderer, mat: Material, ground: Ground): void {
  const b = new Build();
  for (const [a0, from, to] of [[0.62, 9.4, 33], [1.15, 10, 26], [2.35, 9.6, 34], [3.75, 9.6, 30], [4.5, 9.4, 35], [5.45, 9.8, 28]] as const) {
    let a = a0; const o = b.P.length / 3, m = Math.round((to - from) / 0.9);
    for (let i = 0; i <= m; i++) {
      const v = from + ((to - from) * i) / m, w = (1.15 - 0.75 * (i / m)) * (1 + 0.3 * Math.sin(i * 1.3 + a0)) * (i === m ? 0.2 : 1); a = a0 + Math.sin(v * 0.35 + a0 * 5) * 0.075;
      for (const k of [-1, 0, 1]) { const x = VOLCANO.x + Math.cos(a) * v - Math.sin(a) * w * k, z = VOLCANO.z + Math.sin(a) * v + Math.cos(a) * w * k, y = ground.at(x, z) + (k ? 0.02 : 0.2); b.P.push(x, y, z); b.N.push(...ground.normal(x, z)); b.U.push(k, i); }
      if (i) for (const k of [0, 1]) { const p = o + (i - 1) * 3 + k; b.I.push(p, p + 1, p + 3, p + 1, p + 4, p + 3); }
    }
  }
  b.put(r, mat, 'lava', false);
}
void add;
