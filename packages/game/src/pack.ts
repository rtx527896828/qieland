// 发布用的紧凑模型：坐标、贴图坐标量化成 16 位，法线、遮蔽、权重 8 位，都存和前一个的差、高低字节分开放，下标存变长的差值，最后整个 gzip。
// 大约是 .wxm 的六分之一。tools/pack.ts 在构建时压，浏览器里 readModel 解。开发时直接读 .wxm。
import { decodeModel, type MeshData, type ModelData } from '@dream/format';

type Arr = Float32Array | Uint16Array | Uint32Array | Uint8Array;
interface Field { k: keyof MeshData; n: number; bits: 8 | 16; lo: number[]; step: number[] }
interface Head { model: Omit<ModelData, 'meshes'>; meshes: { rest: Partial<MeshData>; verts: number; count: number; fields: Field[] }[] }
const zig = (v: number): number => (v << 1) ^ (v >> 31), zag = (v: number): number => (v >>> 1) ^ -(v & 1);
const WIDTH: Partial<Record<keyof MeshData, [n: number, bits: 8 | 16]>> = { positions: [3, 16], normals: [3, 8], uvs: [2, 16], colors: [4, 8], ao: [1, 8], joints: [4, 8], weights: [4, 8] };

export function encodePack(m: ModelData): Uint8Array {
  const blobs: Uint8Array[] = [], keep = (b: Uint8Array): number => blobs.push(b) - 1;
  const head: Head = { model: { ...m, meshes: undefined } as never, meshes: m.meshes.map((g) => {
    const verts = g.positions.length / 3, fields: Field[] = [];
    for (const [k, [n, bits]] of Object.entries(WIDTH) as [keyof MeshData, [number, 8 | 16]][]) {
      const a = g[k] as Arr | undefined;
      if (!a) continue;
      const lo: number[] = [], step: number[] = [], top = bits === 16 ? 65535 : 255, out = new Uint8Array(verts * n * (bits / 8));
      for (let c = 0; c < n; c++) {
        let p = Infinity, q = -Infinity;
        for (let i = c; i < a.length; i += n) { p = Math.min(p, a[i]!); q = Math.max(q, a[i]!); }
        if (k === 'joints') { p = 0; q = 255; } else if (k === 'normals') { p = -1; q = 1.0079; } // 127/255 处正好是 0，平面的法线不歪
        const s = (q - p) / top || 1; lo.push(p); step.push(s);
        const at = c * verts * (bits / 8); let last = 0;
        for (let i = 0; i < verts; i++) {
          const v = Math.max(0, Math.min(top, Math.round((a[i * n + c]! - p) / s)));
          if (bits === 8) out[at + i] = (v - last) & 255; else { const z = zig(((v - last) << 16) >> 16) & 65535; out[at + i] = z & 255; out[at + verts + i] = z >> 8; }
          last = v;
        }
      }
      fields.push({ k, n, bits, lo, step }); keep(out);
    }
    const idx: number[] = []; let last = 0;
    for (const v of g.indices) { let z = zig(v - last) >>> 0; last = v; while (z > 127) { idx.push((z & 127) | 128); z >>>= 7; } idx.push(z); }
    keep(Uint8Array.from(idx));
    return { rest: { name: g.name, submeshes: g.submeshes, bounds: g.bounds }, verts, count: g.indices.length, fields };
  }) };
  const json = new TextEncoder().encode(JSON.stringify(head, (_, v: unknown) => (ArrayBuffer.isView(v) ? { $: v.constructor.name, b: keep(new Uint8Array(v.buffer, v.byteOffset, v.byteLength)) } : v)));
  const sizes = Uint32Array.of(json.length, blobs.length, ...blobs.map((b) => b.length)), total = sizes.byteLength + json.length + blobs.reduce((s, b) => s + b.length, 0), out = new Uint8Array(total);
  let at = sizes.byteLength; out.set(new Uint8Array(sizes.buffer)); out.set(json, at); at += json.length;
  for (const b of blobs) { out.set(b, at); at += b.length; }
  return out;
}
const TYPES: Record<string, new (b: ArrayBuffer) => ArrayBufferView> = { Float32Array, Uint16Array, Uint32Array, Uint8Array, Int16Array, Int8Array, Uint8ClampedArray };
export function decodePack(raw: Uint8Array): ModelData {
  const dv = new DataView(raw.buffer, raw.byteOffset), jl = dv.getUint32(0, true), n = dv.getUint32(4, true); let at = 8 + n * 4 + jl;
  const blobs = Array.from({ length: n }, (_, i) => { const l = dv.getUint32(8 + i * 4, true), b = raw.subarray(at, at + l); at += l; return b; });
  const head = JSON.parse(new TextDecoder().decode(raw.subarray(8 + n * 4, 8 + n * 4 + jl)), (_, v: { $?: string; b?: number } | null) => (v && typeof v === 'object' && v.$ && TYPES[v.$] ? new TYPES[v.$]!(blobs[v.b!]!.slice().buffer) : v)) as Head;
  let next = 0;
  const meshes = head.meshes.map((h): MeshData => {
    const g: Record<string, unknown> = { ...h.rest };
    for (const f of h.fields) {
      const src = blobs[next++]!, V = h.verts, out = f.k === 'joints' ? new Uint16Array(V * f.n) : new Float32Array(V * f.n);
      for (let c = 0; c < f.n; c++) {
        const lo = f.lo[c]!, s = f.step[c]!, o = c * V * (f.bits / 8); let last = 0;
        for (let i = 0; i < V; i++) { last = f.bits === 8 ? (last + src[o + i]!) & 255 : (last + zag(src[o + i]! | (src[o + V + i]! << 8))) & 65535; out[i * f.n + c] = lo + last * s; }
      }
      if (f.k === 'weights') for (let i = 0; i < V; i++) { const t = out[i * 4]! + out[i * 4 + 1]! + out[i * 4 + 2]! + out[i * 4 + 3]! || 1; for (let c = 0; c < 4; c++) out[i * 4 + c]! /= t; }
      if (f.k === 'normals') for (let i = 0; i < V; i++) { const l = Math.hypot(out[i * 3]!, out[i * 3 + 1]!, out[i * 3 + 2]!) || 1; for (let c = 0; c < 3; c++) out[i * 3 + c]! /= l; }
      g[f.k] = out;
    }
    const src = blobs[next++]!, indices = new Uint32Array(h.count); let p = 0, last = 0;
    for (let i = 0; i < h.count; i++) { let z = 0, sh = 0, b = 0; do { b = src[p++]!; z |= (b & 127) << sh; sh += 7; } while (b & 128); last += zag(z >>> 0); indices[i] = last; }
    return { ...g, indices } as unknown as MeshData;
  });
  return { ...head.model, meshes } as ModelData;
}
const PACKED = (import.meta as { env?: { PROD?: boolean } }).env?.PROD === true;
/** 读一个模型：地址写 .wxm，发布版自己换成 .qwz；lite = 手机用的省面版（开发时没有，照读原件） */
export async function readModel(url: string, lite = false): Promise<ModelData> {
  const res = await fetch(PACKED ? url.replace(/\.wxm$/, lite ? '.lo.qwz' : '.qwz') : url);
  if (!res.ok) throw new Error(`读不到模型 ${url}`);
  if (!PACKED) return decodeModel(new Uint8Array(await res.arrayBuffer()));
  return decodePack(new Uint8Array(await new Response(res.body!.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()));
}
