// 地面和水：读烘好的 ground.bin（tools/bake-ground.ts），建成一块块网格，用八种料混着铺。
import type { Renderer, WaterField } from '@dream/engine';
import { NX, NZ, X0, Z0, buildGround, coast, type Ground } from '@qie/park';
import table from '../../../../assets/palette.json';
import { hex } from '../palette';

const S = 2; // 控制图每米几格
/** 八种料：贴图、颜色、几米铺一遍、粗糙度 */
const LAYERS: readonly [tex: string, color: string, metres: number, rough: number][] = [
  ['grass', '#5f8a34', 2.6, 0.96], ['soil', '#80603f', 2.4, 1], ['sand', '#ecd6a6', 3.2, 0.95], ['rock', table.rock_violet.color, 6, 0.9],
  ['cobble', '#dccaa8', 2.8, 0.9], ['cobble', '#b9a6c4', 2.8, 0.9], ['gravel', '#d8c4a0', 2.2, 0.96], ['cobble', '#c98f7f', 2.8, 0.88],
];
const lin = (v: number): number => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4), srgb = (v: number): number => (v <= 0.0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - 0.055);

async function pixels(url: string, size: number): Promise<Uint8ClampedArray> {
  const bmp = await createImageBitmap(await (await fetch(url)).blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none', resizeWidth: size, resizeHeight: size });
  const c = new OffscreenCanvas(size, size).getContext('2d', { willReadFrequently: true })!;
  c.drawImage(bmp, 0, 0);
  return c.getImageData(0, 0, size, size).data;
}

export async function loadGround(base: string): Promise<{ ground: Ground; control: [Uint8Array, Uint8Array] }> {
  const res = await fetch(`${base}ground.bin`);
  const head = new Uint8Array(await res.clone().arrayBuffer()).subarray(0, 2);
  // 有的服务器会替我们解开 gzip：看开头两个字节
  const raw = head[0] === 0x1f && head[1] === 0x8b ? await new Response(res.body!.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : await res.arrayBuffer();
  const n = (NX + 1) * (NZ + 1), cm = new Int16Array(raw, 0, n), at = (n + (n & 1)) * 2, m = NX * S * NZ * S * 4;
  return { ground: buildGround(Float32Array.from(cm, (v) => v / 100)), control: [new Uint8Array(raw, at, m), new Uint8Array(raw, at + m, m)] };
}

/** 手机用的省面地面：三米见方、起伏不到两厘米的地方并成一块。四邻都并了的画两个三角形；挨着细格子或这一片的边的，沿着边上的点画一圈，不留缝。返回用了几个下标 */
function flatten(I: Uint32Array, P: Float32Array, w: number, bx: number, bz: number): number {
  const y = (v: number): number => P[v * 3 + 1]!, at = (i: number, j: number): number => j * 3 * w + i * 3, flat = new Uint8Array(bx * bz); let k = 0;
  for (let j = 0; j < bz; j++) for (let i = 0; i < bx; i++) {
    const a = at(i, j), c = [y(a), y(a + 3), y(a + 3 * w), y(a + 3 * w + 3)] as const; let off = 0;
    // 两个三角形的面：a、下、右 一块，右、下、对角 一块
    for (let q = 0; q < 4; q++) for (let p = 0; p < 4; p++) { const u = p / 3, v = q / 3, h = u + v <= 1 ? c[0] + (c[1] - c[0]) * u + (c[2] - c[0]) * v : c[3] + (c[2] - c[3]) * (1 - u) + (c[1] - c[3]) * (1 - v); off = Math.max(off, Math.abs(h - y(a + q * w + p))); }
    flat[j * bx + i] = off < 0.02 ? 1 : 0;
  }
  const put = (a: number, b: number, c: number): void => { I[k++] = a; I[k++] = b; I[k++] = c; };
  for (let j = 0; j < bz; j++) for (let i = 0; i < bx; i++) {
    const a = at(i, j), n = j * bx + i;
    if (!flat[n]) { for (let q = 0; q < 3; q++) for (let p = 0; p < 3; p++) { const s = a + q * w + p; put(s, s + w, s + 1); put(s + 1, s + w, s + w + 1); } }
    else if (i && j && i < bx - 1 && j < bz - 1 && flat[n - 1] && flat[n + 1] && flat[n - bx] && flat[n + bx]) { put(a, a + 3 * w, a + 3); put(a + 3, a + 3 * w, a + 3 * w + 3); }
    else { const m = a + w + 1, ring = [a, a + w, a + 2 * w, a + 3 * w, a + 3 * w + 1, a + 3 * w + 2, a + 3 * w + 3, a + 2 * w + 3, a + w + 3, a + 3, a + 2, a + 1]; ring.forEach((v, q) => put(m, v, ring[(q + 1) % 12]!)); }
  }
  return k;
}

export async function createTerrain(r: Renderer, base: string, ground: Ground, control: [Uint8Array, Uint8Array], size = 1024, lite = false): Promise<void> {
  const names = [...new Set(LAYERS.map((l) => l[0]))];
  const src = Object.fromEntries(await Promise.all(names.map(async (n) => [n, await Promise.all((['c', 'n', 'o'] as const).map((k) => pixels(`${base}tex/${n}_${k}.webp`, size)))] as const)));
  const albedo: Uint8Array[] = [], surface: Uint8Array[] = [];
  for (const [tex, color, , rough] of LAYERS) {
    const [c, n, o] = src[tex]! as [Uint8ClampedArray, Uint8ClampedArray, Uint8ClampedArray], a = new Uint8Array(size * size * 4), b = new Uint8Array(size * size * 4);
    const q = hex(color).map((v) => Uint8Array.from({ length: 256 }, (_, i) => Math.min(255, Math.round(srgb(Math.min(1, lin(i / 255) * v * 1.12)) * 255))));
    for (let i = 0; i < a.length; i += 4) {
      a[i] = q[0]![c[i]!]!; a[i + 1] = q[1]![c[i + 1]!]!; a[i + 2] = q[2]![c[i + 2]!]!; a[i + 3] = c[i + 1]!;
      b[i] = n[i]!; b[i + 1] = n[i + 1]!; b[i + 2] = Math.round(o[i + 1]! * rough); b[i + 3] = o[i]!;
    }
    albedo.push(a); surface.push(b);
  }
  const W = NX * S, H = NZ * S, c = new Uint8Array(W * H * 4);
  for (let i = 0; i < c.length; i += 4) c[i + 2] = 128;
  const mat = r.createSplatMaterial({
    name: 'ground', albedo: r.createTextureArray(albedo, size, true).view, surface: r.createTextureArray(surface, size, false).view,
    controlA: r.createTextureFromPixels(control[0], W, H, false), controlB: r.createTextureFromPixels(control[1], W, H, false), controlC: r.createTextureFromPixels(c, W, H, false),
    rect: [X0, Z0, NX, NZ], metres: LAYERS.map((l) => l[2]), blend: 0.16, macro: 0.55, bite: 2.2,
  });
  const C = 45;
  for (let cz = 0; cz < Math.ceil(NZ / C); cz++) for (let cx = 0; cx < Math.ceil(NX / C); cx++) {
    const nx = Math.min(C, NX - cx * C), nz = Math.min(C, NZ - cz * C), w = nx + 1, n = w * (nz + 1), P = new Float32Array(n * 3), N = new Float32Array(n * 3), U = new Float32Array(n * 2), I = new Uint32Array(nx * nz * 6);
    let lo = 1e9, hi = -1e9;
    for (let j = 0, k = 0; j <= nz; j++) for (let i = 0; i <= nx; i++, k++) {
      const x = X0 + cx * C + i, z = Z0 + cz * C + j, y = ground.at(x, z);
      P.set([x, y, z], k * 3); N.set(ground.normal(x, z), k * 3); U.set([x, z], k * 2);
      lo = Math.min(lo, y); hi = Math.max(hi, y);
    }
    if (hi < -5) continue;
    let used = I.length;
    if (lite && nx % 3 === 0 && nz % 3 === 0) used = flatten(I, P, w, nx / 3, nz / 3);
    else for (let j = 0, k = 0; j < nz; j++) for (let i = 0; i < nx; i++, k += 6) { const a = j * w + i; I.set([a, a + w, a + 1, a + 1, a + w, a + w + 1], k); }
    const mesh = r.createMesh({ name: `ground-${cx}-${cz}`, positions: P, normals: N, uvs: U, indices: I.subarray(0, used), submeshes: [{ material: 0, start: 0, count: used }], bounds: { min: [X0 + cx * C, lo, Z0 + cz * C], max: [X0 + cx * C + nx, hi, Z0 + cz * C + nz] } }, [mat]);
    r.addStatic(mesh, { castShadow: hi > 6, terrain: true } as never);
  }
  // 远处的海底：水面后面要有东西垫着（引擎最后才画天，没有底的地方会被天盖掉）
  const F = 3400, floor = r.createMaterial({ name: 'seabed', kind: 'pbr', baseColor: [0.05, 0.12, 0.13, 1], roughness: 1, outline: false });
  r.addStatic(r.createMesh({ name: 'seabed', positions: new Float32Array([-F, -7.4, -F, -F, -7.4, F, F, -7.4, F, F, -7.4, -F]), normals: new Float32Array([0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0]), uvs: new Float32Array(8), indices: new Uint32Array([0, 1, 2, 0, 2, 3]), submeshes: [{ material: 0, start: 0, count: 6 }], bounds: { min: [-F, -7.4, -F], max: [F, -7.4, F] } }, [floor]), { castShadow: false });
  r.setTerrain({ x0: X0, z0: Z0, step: 1, cols: NX + 1, rows: NZ + 1, heights: ground.h });
}

export function createWater(r: Renderer, ground: Ground): void {
  const step = 2, cols = NX / step + 1, rows = NZ / step + 1, data = new Float32Array(cols * rows * 4);
  for (let j = 0, k = 0; j < rows; j++) for (let i = 0; i < cols; i++, k += 4) {
    const x = X0 + i * step, z = Z0 + j * step, y = ground.at(x, z), out = coast(x, z) < -4 ? 1 : 0;
    data[k] = out ? Math.max(-y * 2.6, -coast(x, z) - 14) : -y * 2.6;
    data[k + 1] = Math.min(1, Math.max(0, -y / (out ? 6.2 : 3.4)));
    data[k + 2] = out;
  }
  const field: WaterField = { x0: X0, z0: Z0, step, cols, rows, data };
  r.setWater({ field, level: 0, meshStep: 2, far: 2600 });
  Object.assign(r.water.look, {
    shallow: [0.2, 0.55, 0.5], mid: [0.035, 0.27, 0.32], deep: [0.012, 0.12, 0.2], sky: [0.5, 0.68, 0.85], shallowAlpha: 0.3, shoalAlpha: 0.8, dropAt: 0.42, fresnel: 0.75, reflect: 0.85, lamps: 0.8,
    waveHeight: 0.07, waveLength: 9, waveSpeed: 0.8, waveNormal: 1.6, detailScale: 0.7, detailStrength: 0.2, highlightStrength: 0.12, glintDensity: 0.3, glintStrength: 1.1, foamLines: 2, foamSpacing: 2.2, foamWidth: 0.5, foamOpacity: 0.75, causticStrength: 0.22, edgeFade: 0.35,
  });
}
