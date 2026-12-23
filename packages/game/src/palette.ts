// 全园共用的材质：assets/palette.json 里的名字 → 引擎材质。同名材质整个园子只有一份，所以合批多、换色只改一处。
//   const pal = await createPalette(r, './');
//   const mesh = pal.mesh(data, moving);      // 网格的材质只有名字，这里按名字配上；moving = 会动的（贴图跟着模型走），不动的用世界坐标铺（大墙面不重复）
//   pal.night(k);                             // 0 白天 … 1 夜里：窗子、灯泡亮起来
import { srgbToLinear, type Material, type Mesh, type Renderer, type Texture } from '@dream/engine';
import type { MeshData, ModelData, SubMesh, Vec3 } from '@dream/format';
import table from '../../../assets/palette.json';

export interface Entry {
  tex: string | null;
  metres?: number;
  color: string;
  rough: number;
  metal?: number;
  sheen?: number;
  /** 木纹对着零件的长边（转换时算好贴图坐标），不用世界坐标铺 */
  grain?: boolean;
  /** 非金属正着看的反射率（漆、玻璃、水晶） */
  clear?: number;
  /** 夜里自发光几倍；day = 白天也有几成 */
  emit?: number;
  emitColor?: string;
  day?: number;
}
export type MaterialName = keyof typeof table;
const TABLE = table as unknown as Record<string, Entry>;
/** 太阳底下曝光的余量：表里的颜色是眼睛看到的样子，反照率要低一些，不然晒着的一面全冲成粉的 */
const GAIN = 0.56;
export const hex = (s: string): Vec3 => {
  const n = Number.parseInt(s.slice(1), 16);
  return [srgbToLinear(((n >> 16) & 255) / 255), srgbToLinear(((n >> 8) & 255) / 255), srgbToLinear((n & 255) / 255)];
};

export interface TileSet { c: Texture; n: Texture; o: Texture }
export interface Palette {
  get(name: string, moving?: boolean): Material;
  mesh(model: ModelData, moving?: boolean, index?: number): Mesh;
  /** 远看的那份：不发光、不是金属的料合成一次画，颜色写进顶点；发光的窗、灯和金属照旧各画各的。只给不带贴图的件用 */
  far(model: ModelData, name: string): Mesh;
  tile(name: string): TileSet;
  night(k: number): void;
}

export async function createPalette(r: Renderer, base: string): Promise<Palette> {
  const names = [...new Set(Object.values(TABLE).flatMap((e) => (e.tex ? [e.tex] : [])))];
  const tiles: Record<string, TileSet> = {};
  await Promise.all(names.map(async (n) => {
    const load = async (k: 'c' | 'n' | 'o'): Promise<Texture> => {
      const res = await fetch(`${base}tex/${n}_${k}.webp`);
      if (!res.ok) throw new Error(`没有贴图 ${n}_${k}`);
      return r.createTexture({ name: `${n}_${k}`, mimeType: 'image/webp', bytes: new Uint8Array(await res.arrayBuffer()), srgb: k === 'c', width: 1024, height: 1024 } as Parameters<Renderer['createTexture']>[0]);
    };
    const [c, nn, o] = await Promise.all([load('c'), load('n'), load('o')]);
    tiles[n] = { c, n: nn, o };
  }));
  const made = new Map<string, Material>();
  let dark = 0, dull: Material | null = null;
  const glow = (e: Entry): Vec3 => {
    const k = (e.emit ?? 0) * Math.max(dark, e.day ?? 0);
    const c = hex(e.emitColor ?? e.color);
    return [c[0] * k, c[1] * k, c[2] * k];
  };
  const get = (name: string, moving = false): Material => {
    const e = TABLE[name];
    if (!e) throw new Error(`材质表里没有 ${name}`);
    const key = moving ? `${name}*` : name;
    let m = made.get(key);
    if (m) return m;
    const t = e.tex ? tiles[e.tex]! : null;
    const c = hex(e.color), k = GAIN / (e.tex ? 0.5 : 1), uv = moving || !t || e.grain === true; // 贴图都配平成平均 0.5 的灰
    m = r.createMaterial({
      name: key,
      kind: uv ? 'pbr' : 'pbr3',
      baseColor: [c[0] * k, c[1] * k, c[2] * k, 1],      texture: t?.c ?? null, normalTexture: t?.n ?? null, ormTexture: t?.o ?? null,
      roughness: e.rough, metallic: e.metal ?? 0, specular: e.clear ?? 0.04,
      ...(!uv ? { worldScale: 1 / (e.metres ?? 1), detailScale: 0.09, detailStrength: e.metal || e.tex === 'crystal' ? 0 : 0.35 } : {}),
      ...(e.sheen ? { sheen: e.sheen, sheenRoughness: 0.55 } : {}),
      emissive: glow(e),
      outline: false,
    });
    made.set(key, m);
    return m;
  };
  return {
    get,
    tile: (n) => tiles[n]!,
    mesh: (model, moving = false, index = 0) => r.createMesh(model.meshes[index]!, model.materials.map((m) => get(m.name, moving || model.skeleton !== undefined))),
    far(model, name) {
      const g = model.meshes[0]!, plain: SubMesh[] = [], own: SubMesh[] = [];
      for (const s of g.submeshes) { const e = TABLE[model.materials[s.material]!.name]; (!e || e.emit || e.metal ? own : plain).push(s); }
      // 两种料共用的顶点要拆开，各带各的颜色
      const src: number[] = [], tint: Vec3[] = [], idx = new Uint32Array(g.indices.length), subs: SubMesh[] = [], mats: Material[] = [];
      let at = 0;
      const take = (s: SubMesh, c: Vec3): void => { const seen = new Map<number, number>(); for (let i = s.start; i < s.start + s.count; i++) { const v = g.indices[i]!; let q = seen.get(v); if (q === undefined) { seen.set(v, q = src.length); src.push(v); tint.push(c); } idx[at++] = q; } };
      for (const s of plain) { const c = hex(TABLE[model.materials[s.material]!.name]!.color); take(s, [c[0] * GAIN, c[1] * GAIN, c[2] * GAIN]); }
      if (at) { subs.push({ start: 0, count: at, material: 0 }); mats.push(dull ??= r.createMaterial({ name: 'far', kind: 'pbr', baseColor: [1, 1, 1, 1], roughness: 0.8, outline: false })); }
      for (const s of own) { const start = at; take(s, [1, 1, 1]); subs.push({ start, count: s.count, material: mats.length }); mats.push(get(model.materials[s.material]!.name)); }
      const pick = (a: Float32Array, n: number): Float32Array => { const o = new Float32Array(src.length * n); src.forEach((v, i) => { for (let k = 0; k < n; k++) o[i * n + k] = a[v * n + k]!; }); return o; };
      const colors = g.colors ? pick(g.colors, 4) : new Float32Array(src.length * 4).fill(1); tint.forEach((c, i) => { for (let k = 0; k < 3; k++) colors[i * 4 + k] = colors[i * 4 + k]! * c[k]!; });
      const out: MeshData = { name, positions: pick(g.positions, 3), normals: pick(g.normals, 3), colors, indices: idx, submeshes: subs, bounds: g.bounds, ...(g.uvs && { uvs: pick(g.uvs, 2) }), ...(g.ao && { ao: pick(g.ao, 1) }) };
      return r.createMesh(out, mats);
    },
    night(k) {
      dark = k;
      for (const [key, m] of made) {
        const e = TABLE[key.replace('*', '')]!;
        if (e.emit) m.setPbr({ emissive: glow(e) });
      }
    },
  };
}
