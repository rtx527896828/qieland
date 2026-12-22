// 手机用的省面版：和原件同一套材质、顶点色、骨骼，只是三角形少。构建时由 pack.ts 顺手做（<id>.lo.qwz），不进仓库。
// 硬面和玩偶用 meshoptimizer 合并边，误差有上限，该留的轮廓留着；镂空的叶子一片片是散的，合并不了，改成隔几片留一片、留下的放大补上。
import type { MeshData, ModelData, SubMesh } from '@dream/format';
import { compactMesh, simplifyIndices } from '@dream/assets-tool/simplify';

export interface LiteOptions { /** 三角形留几成 */ keep: number; /** 误差上限（占整件尺寸的比例；大件另外不超过四厘米） */ error: number; /** 叶片几片留一片 */ leaf: number }
export const PHONE: LiteOptions = { keep: 0.25, error: 0.008, leaf: 3 };

/** 叶子：连在一起的三角形算一片，每 n 片留一片，绕自己的中心放大 √n（盖住的面积不变） */
function thinLeaves(g: MeshData, tris: Uint32Array, n: number): Uint32Array {
  const up = new Int32Array(g.positions.length / 3).map((_, i) => i), root = (i: number): number => { while (up[i] !== i) i = up[i] = up[up[i]!]!; return i; };
  for (let i = 0; i < tris.length; i += 3) { const a = root(tris[i]!); up[root(tris[i + 1]!)] = a; up[root(tris[i + 2]!)] = root(a); }
  const order = new Map<number, number>(), kept = new Map<number, Set<number>>(), out: number[] = [];
  for (let i = 0; i < tris.length; i += 3) {
    const a = root(tris[i]!), k = order.get(a) ?? order.set(a, order.size).get(a)!;
    if (k % n) continue;
    const s = kept.get(a) ?? kept.set(a, new Set()).get(a)!;
    for (let c = 0; c < 3; c++) { s.add(tris[i + c]!); out.push(tris[i + c]!); }
  }
  const grow = Math.sqrt(n), P = g.positions;
  for (const s of kept.values()) for (let c = 0; c < 3; c++) {
    let m = 0; for (const v of s) m += P[v * 3 + c]!;
    m /= s.size; for (const v of s) P[v * 3 + c] = m + (P[v * 3 + c]! - m) * grow;
  }
  return Uint32Array.from(out);
}

export async function liteModel(m: ModelData, o: LiteOptions): Promise<ModelData> {
  const meshes: MeshData[] = [];
  for (const src of m.meshes) {
    const g = { ...src, positions: src.positions.slice() }, parts: Uint32Array[] = [], subs: SubMesh[] = [], size = Math.max(...[0, 1, 2].map((c) => g.bounds.max[c]! - g.bounds.min[c]!)); let at = 0;
    for (const s of g.submeshes) {
      const tris = g.indices.slice(s.start, s.start + s.count), leafy = m.materials[s.material]?.alphaMode === 'mask';
      const out = leafy ? thinLeaves(g, tris, o.leaf) : (await simplifyIndices(g, tris, { targetTriangles: Math.max(12, (tris.length / 3) * o.keep), targetError: Math.min(o.error, 0.04 / size), normalWeight: 0.3, uvWeight: 0, colorWeight: 0.4 })).indices;
      parts.push(out); subs.push({ start: at, count: out.length, material: s.material }); at += out.length;
    }
    const idx = new Uint32Array(at); let q = 0; for (const p of parts) { idx.set(p, q); q += p.length; }
    meshes.push({ ...compactMesh(g, idx, subs), bounds: src.bounds });
  }
  return { ...m, meshes };
}
