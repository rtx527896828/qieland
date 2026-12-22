// .qmesh（tools/blender/kit.py 写的三角形汤）→ .wxm：切短太长的边、焊顶点、按米展开贴图坐标、烘顶点遮蔽、按材质分段。
//   tsx tools/convert.ts <id …>        读 .cache/qmesh/<id>.qmesh，写 apps/web/public/models/<组>/<id>.wxm，更新 models/index.json
// 材质只写名字，颜色和贴图由游戏按 assets/palette.json 配（packages/game/src/palette.ts）。
import { existsSync, mkdirSync, readFileSync, renameSync, rmdirSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { Bvh } from '../engine/packages/procgen/src/bvh';
import { bakeAo, computeBounds } from '../engine/packages/procgen/src/mesh';
import type { MeshData, ModelData } from '../engine/packages/format/src/index';
import { writeModel } from '../engine/tools/assets/src/paths';

const root = resolve(import.meta.dirname, '..');
const models = join(root, 'apps', 'web', 'public', 'models');
const palette = JSON.parse(readFileSync(join(root, 'assets', 'palette.json'), 'utf8')) as Record<string, { metres?: number; grain?: boolean }>;
interface Head {
  corners: number; materials: string[]; skinned: boolean; group: string; moving: boolean; ao: number; edge: number; ground: boolean;
  joints: { name: string; parent: string | null; p: [number, number, number] }[]; lights: unknown[]; sockets: Record<string, unknown>;
}
type Corner = number[]; // 位置 3、法线 3、（骨头 4、权重 4）
const mid = (a: Corner, b: Corner): Corner => {
  const c = a.map((v, i) => (i < 6 ? (v + b[i]!) / 2 : v));
  const l = Math.hypot(c[3]!, c[4]!, c[5]!) || 1;
  c[3]! /= l; c[4]! /= l; c[5]! /= l;
  return c;
};
const meta: Record<string, unknown> = {};
const report: string[] = [];
for (const id of process.argv.slice(2)) {
  const buf = readFileSync(join(root, '.cache', 'qmesh', `${id}.qmesh`));
  const hl = buf.readUInt32LE(0);
  const h = JSON.parse(buf.subarray(4, 4 + hl).toString('utf8')) as Head;
  let at = 4 + hl;
  const take = (n: number): ArrayBuffer => { const s = buf.buffer.slice(buf.byteOffset + at, buf.byteOffset + at + n * 4) as ArrayBuffer; at += n * 4; return s; };
  const pos = new Float32Array(take(h.corners * 3)), nor = new Float32Array(take(h.corners * 3)), tm = new Uint32Array(take(h.corners / 3));
  const wj = h.skinned ? new Uint32Array(take(h.corners * 4)) : null, ww = h.skinned ? new Float32Array(take(h.corners * 4)) : null;
  const corner = (i: number): Corner => [pos[i * 3]!, pos[i * 3 + 1]!, pos[i * 3 + 2]!, nor[i * 3]!, nor[i * 3 + 1]!, nor[i * 3 + 2]!, ...(wj ? [...wj.subarray(i * 4, i * 4 + 4), ...ww!.subarray(i * 4, i * 4 + 4)] : [])];
  // 太长的边从中点切开（只看边自己多长，两边的三角形切法一致，不裂缝）：遮蔽记在顶点上，大墙面要有足够的顶点
  const tris: { c: Corner[]; m: number }[] = [];
  const stack = Array.from(tm, (m, t) => ({ c: [corner(t * 3), corner(t * 3 + 1), corner(t * 3 + 2)], m }));
  while (stack.length) {
    const t = stack.pop()!;
    if (!h.skinned && h.edge > 0) {
      const len = [0, 1, 2].map((k) => Math.hypot(...[0, 1, 2].map((a) => t.c[k]![a]! - t.c[(k + 1) % 3]![a]!)));
      const k = len.indexOf(Math.max(...len));
      if (len[k]! > h.edge) {
        const [a, b, c] = [t.c[k]!, t.c[(k + 1) % 3]!, t.c[(k + 2) % 3]!], e = mid(a, b);
        stack.push({ c: [a, e, c], m: t.m }, { c: [e, b, c], m: t.m });
        continue;
      }
    }
    tris.push(t);
  }
  tris.sort((a, b) => a.m - b.m);
  // 有木纹的材质：连在一起的一块算一根木料，贴图的 u 对着它的长边
  const axis = new Map<(typeof tris)[number], { l: number[]; o: number[]; k: number }>();
  const wood = tris.filter((t) => palette[h.materials[t.m]!]?.grain);
  if (wood.length) {
    const up = new Map<string, string>(), key = (q: Corner): string => q.slice(0, 3).map((x) => Math.round(x * 2000)).join();
    const find = (a: string): string => { let r = a; while (up.get(r) !== r) { if (!up.has(r)) up.set(r, r); r = up.get(r)!; } while (up.get(a) !== r) { const n = up.get(a)!; up.set(a, r); a = n; } return r; };
    for (const t of wood) { const [a, b, c] = t.c.map((q) => find(key(q))); up.set(a!, b!); up.set(find(b!), find(c!)); }
    const parts = Map.groupBy(wood, (t) => find(key(t.c[0]!)));
    let k = 0;
    for (const list of parts.values()) {
      const pts = list.flatMap((t) => t.c), o = [0, 1, 2].map((i) => pts.reduce((s, q) => s + q[i]!, 0) / pts.length);
      const far = (from: number[]): Corner => pts.reduce((m, q) => (Math.hypot(...[0, 1, 2].map((i) => q[i]! - from[i]!)) > Math.hypot(...[0, 1, 2].map((i) => m[i]! - from[i]!)) ? q : m), pts[0]!);
      // 长边：协方差反复乘几遍就收到最长的方向
      let l = [0, 1, 2].map((i) => far(o)[i]! - o[i]!);
      for (let n = 0; n < 12; n++) {
        const v = [0, 0, 0];
        for (const q of pts) { const e = [0, 1, 2].map((i) => q[i]! - o[i]!), d = e[0]! * l[0]! + e[1]! * l[1]! + e[2]! * l[2]!; for (let i = 0; i < 3; i++) v[i]! += e[i]! * d; }
        const s = Math.hypot(...v) || 1;
        l = v.map((x) => x / s);
      }
      k++;
      for (const t of list) axis.set(t, { l, o, k });
    }
  }
  const P: number[] = [], N: number[] = [], U: number[] = [], J: number[] = [], W: number[] = [], idx: number[] = [], subs: { material: number; start: number; count: number }[] = [];
  const seen = new Map<string, number>();
  for (const t of tris) {
    // 贴图坐标：按这个三角形朝哪边，从那个方向平着投下来，一个单位 = 这种材质铺一遍的米数
    const [a, b, c] = t.c as [Corner, Corner, Corner];
    const u = [0, 1, 2].map((k) => b[k]! - a[k]!), v = [0, 1, 2].map((k) => c[k]! - a[k]!);
    const g = [u[1]! * v[2]! - u[2]! * v[1]!, u[2]! * v[0]! - u[0]! * v[2]!, u[0]! * v[1]! - u[1]! * v[0]!];
    if (Math.hypot(...g) < 1e-10) continue;
    const ax = Math.abs(g[1]!) > Math.max(Math.abs(g[0]!), Math.abs(g[2]!)) * 1.02 ? 1 : Math.abs(g[0]!) > Math.abs(g[2]!) * 1.02 ? 0 : 2, sg = Math.sign(g[ax]!) || 1;
    const m = 1 / (palette[h.materials[t.m]!]?.metres ?? 1);
    if (subs.at(-1)?.material !== t.m) subs.push({ material: t.m, start: idx.length, count: 0 });
    for (const q of t.c) {
      const ga = axis.get(t);
      const side = ga ? [g[1]! * ga.l[2]! - g[2]! * ga.l[1]!, g[2]! * ga.l[0]! - g[0]! * ga.l[2]!, g[0]! * ga.l[1]! - g[1]! * ga.l[0]!] : [];
      const sl = Math.hypot(...side) || 1;
      const dot = (d: number[]): number => [0, 1, 2].reduce((s, i) => s + (q[i]! - ga!.o[i]!) * d[i]!, 0);
      const uv = ga ? [dot(ga.l) * m + ga.k * 0.37, (dot(side) / sl) * m + ga.k * 0.23] : ax === 1 ? [q[0]! * m, q[2]! * m * sg] : ax === 0 ? [-q[2]! * m * sg, -q[1]! * m] : [q[0]! * m * sg, -q[1]! * m];
      const key = `${t.m}|${q.slice(0, 3).map((x) => Math.round(x * 5000)).join()}|${q.slice(3, 6).map((x) => Math.round(x * 90)).join()}|${ax * sg}${ax === 1 ? 'y' : ''}${ga ? side.map((x) => Math.round((x / sl) * 4)).join() : ''}`;
      let i = seen.get(key);
      if (i === undefined) {
        i = P.length / 3;
        seen.set(key, i);
        P.push(...q.slice(0, 3)); N.push(...q.slice(3, 6)); U.push(...uv);
        if (h.skinned) { J.push(...q.slice(6, 10)); W.push(...q.slice(10, 14)); }
      }
      idx.push(i);
    }
    subs.at(-1)!.count += 3;
  }
  const positions = new Float32Array(P), normals = new Float32Array(N), indices = new Uint32Array(idx);
  const bounds = computeBounds(positions);
  const ao = h.ao > 0 ? bakeAo(positions, normals, [new Bvh(positions, indices)], { distance: h.ao, rays: 32, ground: h.ground ? Math.min(0, bounds.min[1]) : null, bias: h.skinned ? 0.004 : 0.012 }) : undefined;
  const mesh: MeshData = { name: id, positions, normals, uvs: new Float32Array(U), indices, submeshes: subs, bounds, ...(ao ? { ao } : {}), ...(h.skinned ? { joints: new Uint16Array(J), weights: new Float32Array(W) } : {}) };
  const model: ModelData = {
    name: id, source: 'procedural', meshes: [mesh], textures: [], clips: [],
    materials: h.materials.map((name) => ({ name, baseColor: [1, 1, 1, 1], alphaMode: 'opaque', doubleSided: false, outline: false, roughness: 0.6, metallic: 0 })),
  };
  if (h.skinned) {
    const by = (n: string | null): number => h.joints.findIndex((j) => j.name === n);
    const inverseBind = new Float32Array(h.joints.length * 16);
    h.joints.forEach((j, i) => inverseBind.set([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, -j.p[0], -j.p[1], -j.p[2], 1], i * 16));
    model.skeleton = { name: 'plush', inverseBind, sockets: [], joints: h.joints.map((j) => { const q = j.parent ? h.joints[by(j.parent)]!.p : [0, 0, 0]; return { name: j.name, parent: by(j.parent), rest: { t: [j.p[0] - q[0]!, j.p[1] - q[1]!, j.p[2] - q[2]!], r: [0, 0, 0, 1], s: [1, 1, 1] } }; }) };
  }
  mkdirSync(join(models, h.group), { recursive: true });
  writeModel(join(models, h.group, `${id}.wxm`), model);
  const r = (v: readonly number[]): number[] => v.map((x) => Math.round(x * 1000) / 1000);
  meta[`${h.group}/${id}`] = { tris: idx.length / 3, min: r(bounds.min), max: r(bounds.max), ...(h.moving ? { moving: true } : {}), ...(h.lights.length ? { lights: h.lights } : {}), ...(Object.keys(h.sockets).length ? { sockets: h.sockets } : {}) };
  report.push(`  ${h.group}/${id}: ${idx.length / 3} 三角 ${P.length / 3} 顶点 ${subs.length} 种材质`);
}
// 几个脚本可能同时在写 index.json：拿一把目录锁
const lock = join(root, '.cache', 'index.lock'), file = join(models, 'index.json');
for (let i = 0; ; i++) { try { mkdirSync(lock); break; } catch { if (i > 200) throw new Error(`锁没放：${lock}`); Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 50); } }
try {
  const all = { ...(existsSync(file) ? (JSON.parse(readFileSync(file, 'utf8')) as Record<string, unknown>) : {}), ...meta };
  writeFileSync(`${file}.tmp`, `{\n${Object.keys(all).sort().map((k) => ` ${JSON.stringify(k)}: ${JSON.stringify(all[k])}`).join(',\n')}\n}\n`);
  renameSync(`${file}.tmp`, file);
} finally { rmdirSync(lock); }
console.log(report.join('\n'));
