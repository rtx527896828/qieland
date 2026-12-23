// 树、草、花丛：按离路多远、在哪个区来种。同样的布局永远长一个样。
import type { Instance, InstanceOptions, Material, Mesh, Renderer, Texture } from '@dream/engine';
import { MEADOW, createGrass, createTrees, spotHash, type FarBake, type GrassKind, type TreeSpecies, type TreeSpot } from '@dream/nature';
import { readModel } from '../pack';
import { isleTrees } from './isletrees';
import { BOOTHS, CASTLE, COASTER, HUB, ITEMS, MOUNT, RIDES, coast, fbm, inland, isleGap, pathGap, railGap, rng, ss, yards, type Ground } from '@qie/park';

type Kind = 'broadleaf' | 'elm' | 'pine' | 'peach' | 'maple' | 'willow';
export interface Trunk { x: number; z: number; r: number }
const FAR: Record<Kind, { views: number; span: number; top: number }> = { broadleaf: { views: 4, span: 11.413, top: 9.184 }, elm: { views: 4, span: 11.087, top: 10.66 }, pine: { views: 4, span: 9.87, top: 7.441 }, peach: { views: 4, span: 5.58, top: 4.228 }, maple: { views: 4, span: 10.332, top: 8.05 }, willow: { views: 4, span: 9.31, top: 8.952 } };

const texture = async (r: Renderer, url: string, fill = false): Promise<Texture> => {
  const bmp = await createImageBitmap(await (await fetch(url)).blob(), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
  const c = new OffscreenCanvas(bmp.width, bmp.height).getContext('2d')!;
  c.drawImage(bmp, 0, 0);
  // 树冠底下垫一层缩小过的自己：远处取小图时叶子之间的空隙不会把整棵树平均没了
  if (fill) { const k = 7, s = new OffscreenCanvas(Math.ceil(bmp.width / k), Math.ceil(bmp.height / k)), q = s.getContext('2d')!; q.imageSmoothingQuality = 'high'; q.drawImage(bmp, 0, 0, s.width, s.height); c.globalCompositeOperation = 'destination-over'; c.globalAlpha = 0.8; c.drawImage(s, 0, 0, bmp.width, bmp.height); }
  const d = c.getImageData(0, 0, bmp.width, bmp.height).data;
  // 透明的地方垫上附近的颜色（整张的平均色），缩小以后边上不发白
  let s = [0, 0, 0], n = 0;
  for (let i = 0; i < d.length; i += 64) if (d[i + 3]! > 200) { s = [s[0]! + d[i]!, s[1]! + d[i + 1]!, s[2]! + d[i + 2]!]; n++; }
  for (let i = 0; i < d.length; i += 4) if (d[i + 3]! < 8) { d[i] = s[0]! / n; d[i + 1] = s[1]! / n; d[i + 2] = s[2]! / n; }
  return r.createTextureFromPixels(new Uint8Array(d.buffer), bmp.width, bmp.height, true);
};

/** 占地的圆：里面不种树 */
const keep: readonly [number, number, number][] = [
  [HUB.x, HUB.z, HUB.r + 4], [CASTLE.x - 16, CASTLE.z, 25], [CASTLE.x + 16, CASTLE.z, 25], [0, -46, 20],
  ...Object.values(RIDES).map((q): [number, number, number] => [q.x, q.z, 19]), ...Object.values(BOOTHS).map((q): [number, number, number] => [q.x, q.z, 7]),
  ...ITEMS.filter((i) => !/lamp|bench|bin|planter|castle|gate$/.test(i.id)).map((i): [number, number, number] => [i.x, i.z, /shop/.test(i.id) ? 12 : /barn|windmill|bandstand/.test(i.id) ? 12 : /crystal_[345]/.test(i.id) ? 7 : 3.4]),
  [-17, 154, 9], [17, 154, 9], [-18, 118, 12], [18, 118, 12], [-18, 96, 11], [18, 96, 11], [-18, 136, 11], [18, 136, 11],
];
/** 从广场望出去的几条视线：里头只留矮的，地标露得出来 */
const VIEWS: readonly [number, number, number][] = [[118, -80, 15], [226, 44, 12], [58, 110, 9], [-128, 66, 10], [-112, -72, 12], [-74, 108, 9]];

export function plantSpots(ground: Ground): TreeSpot<Kind>[] {
  const out: TreeSpot<Kind>[] = [], rnd = rng(77), STEP = 5.4;
  for (let gz = -160; gz < 200; gz += STEP) for (let gx = -210; gx < 215; gx += STEP) {
    const x = gx + (rnd() - 0.5) * 4.4, z = gz + (rnd() - 0.5) * 4.4, roll = rnd(), k = rnd(), pick = rnd();
    const c = coast(x, z);
    if (c < 17 || inland(x, z) > -3.5) continue;
    const gap = Math.min(pathGap(x, z), isleGap(x, z));
    if (gap < 3 || railGap(x, z) < 5.4 || keep.some(([a, b, q]) => Math.hypot(x - a, z - b) < q)) continue;
    const y = ground.at(x, z);
    if (y < 1.7 || ground.normal(x, z)[1] < 0.86 || Math.hypot((x - MOUNT.x) / 45, (z - MOUNT.z) / 39) < 1) continue;
    if (COASTER.frames.some((f, i) => i % 6 === 0 && Math.hypot(f.p[0] - x, f.p[2] - z) < 8.5)) continue;
    // 每个区自己的疏密：西边是林子，中间是疏林草地，靠海一圈密一点挡住边界
    const west = ss(-50, -95, x), wood = ss(0.02, 0.34, fbm(x / 38 + 5, z / 38)), rim = ss(46, 24, c);
    let dense = Math.max(0.2 + 0.5 * wood, west * 0.72, rim * 0.62) * ss(1.5, 9, gap);
    if (VIEWS.some(([tx, tz, w]) => { const dx = tx - HUB.x, dz = tz - HUB.z, l = Math.hypot(dx, dz), t = ((x - HUB.x) * dx + (z - HUB.z) * dz) / l; return t > 0 && t < l && Math.abs((x - HUB.x) * dz - (z - HUB.z) * dx) / l < w * (0.35 + 0.65 * (t / l)); })) dense *= 0.12;
    if (Math.abs(x) < 34 && z < -14 && z > -60) dense *= 0.15; // 城堡前的坡敞开
    if (roll > dense) continue;
    let kind: Kind = pick < 0.55 ? 'broadleaf' : 'elm';
    if (x > 26 && z > 62) kind = pick < 0.62 ? 'peach' : pick < 0.85 ? 'broadleaf' : 'elm';        // 甜品园：花树
    else if (x < -52 && z > 0) kind = pick < 0.58 ? 'maple' : pick < 0.86 ? 'broadleaf' : 'pine'; // 收成林：红叶
    else if (z < -96 || x > 60) kind = pick < 0.5 ? 'pine' : pick < 0.8 ? 'elm' : 'broadleaf';
    if (inland(x, z) > -9 && gap > 11 && pick < 0.5) kind = 'willow';
    if (Math.abs(x) < 30 && z > 80 && pick < 0.3) kind = 'peach';
    out.push({ x, y: y - 0.05, z, k: (kind === 'peach' ? 0.1 : 0.05) + k * 0.55, kind });
  }
  out.push(...isleTrees(ground, [-212, 217, -162, 202], keep));
  // 行道树：桥头两边、大街后排
  for (const s of [-1, 1]) for (let i = 0; i < 5; i++) out.push({ x: s * (9.5 + (i % 2) * 0.6), y: ground.at(s * 9.5, -20 - i * 7) - 0.05, z: -20 - i * 7, k: 0.2, kind: 'peach' });
  return out;
}
export const trunks = (spots: readonly TreeSpot<Kind>[]): Trunk[] => spots.map((t) => ({ x: t.x, z: t.z, r: t.kind === 'peach' ? 0.28 : 0.42 }));

export async function createNature(r: Renderer, base: string, ground: Ground, bark: Material, phone = false): Promise<{ spots: TreeSpot<Kind>[]; update(eye: [number, number, number]): void }> {
  const kinds = Object.keys(FAR) as Kind[];
  const bakes = Object.fromEntries(await Promise.all(kinds.map(async (k) => [k, { ...FAR[k], texture: await texture(r, `${base}nature/far_${k}.webp`, k !== 'willow') } satisfies FarBake] as const))) as Record<Kind, FarBake>;
  const DEEP = { floor: 0.2, vary: 0.26 }, model = (k: Kind): string => `${base}nature/${k}.wxm`;
  const warm = (t: { x: number; z: number }): [number, number, number] => { const h = spotHash(t.x, t.z), k = 0.88 + h * 0.26, w = ((h * 7.31) % 1) - 0.4; return [k * (1 + w * 0.22), k, k * (1 - w * 0.16)]; };
  const species: Record<Kind, TreeSpecies> = {
    broadleaf: { model: model('broadleaf'), bake: bakes.broadleaf, max: 160, within: 95, tint: [0.86, 0.94, 0.7], farTint: [0.72, 0.78, 0.55], leaf: { baseColor: [0.94, 0.9, 0.7] }, shade: DEEP, tone: warm },
    elm: { model: model('elm'), bake: bakes.elm, max: 120, within: 62, tint: [0.8, 0.9, 0.7], tall: 9, farTint: [0.68, 0.74, 0.52], leaf: { baseColor: [0.9, 0.9, 0.7] }, shade: DEEP, tone: warm },
    pine: { model: model('pine'), bake: bakes.pine, max: 90, tint: [0.98, 0.95, 0.75], farTint: [1.1, 0.78, 0.55], leaf: { baseColor: [1.4, 0.95, 0.78] } },
    willow: { model: model('willow'), bake: bakes.willow, max: 40, within: 80, tint: [0.9, 1, 0.75], near: [1, 1, 1], farTint: [0.6, 0.66, 0.46], leaf: { sway: 0.03, flutter: 0.006, baseColor: [0.74, 0.78, 0.55] }, shade: { floor: 0.3, vary: 0.18, hue: 0 } },
    peach: { model: model('peach'), bake: bakes.peach, max: 80, within: 120, tall: 4.6, tint: [0.98, 0.76, 0.8], shade: { floor: 0.58, vary: 0.1, hue: 0 }, tone: (t) => { const h = spotHash(t.x, t.z); return [1, 0.8 + h * 0.24, 0.88 + h * 0.16]; } },
    maple: { model: model('maple'), bake: bakes.maple, max: 90, tint: [0.95, 0.86, 0.72], leaf: { specular: 0, subsurface: 0.05 }, shade: { floor: 0.4, vary: 0.2, hue: 0.6 }, leavesOnly: true, tone: (t) => { const h = spotHash(t.x, t.z), c = Math.min(1, Math.max(0, 0.5 + 0.4 * Math.sin(t.x / 17) + (h - 0.5))); return [0.72 + 0.26 * c, 0.42 + 1.05 * c * c, 0.34]; } },
  };
  const cards: Instance[] = [], spots = plantSpots(ground), [trees, tuft, flower] = await Promise.all([createTrees(phone ? cardShadows(r, cards) : r, spots, species, phone ? { bark, radius: 42, max: 12, load: (u) => readModel(u, true) } : { bark, radius: 170, load: (u) => readModel(u) }), texture(r, `${base}nature/grass_tuft.webp`), texture(r, `${base}nature/grass_flower.webp`)]);
  // 草坪矮、修过；离路远、靠林子的地方才长高，夹着野花
  const lawn = MEADOW[0]!;
  // 手机上不画一根根的草叶（走动时现做最费主线程，小屏上也看不出），脚边也用草片
  const grass = createGrass(r, {
    kinds: ([
      { ...lawn, name: 'lawn', texture: tuft, top: 0.27, h: [0.12, 0.2], w: [0.4, 0.7], tint: [0.3, 0.37, 0.14], blade: { root: [0.04, 0.068, 0.013], tip: [0.145, 0.215, 0.042], h: [0.07, 0.16], dead: 0.02 } },
      { ...lawn, name: 'wild', texture: tuft, top: 0.27, h: [0.26, 0.46], w: [0.6, 1], tint: [0.3, 0.36, 0.14], blade: { root: [0.036, 0.06, 0.013], tip: [0.15, 0.21, 0.045], h: [0.14, 0.38], dead: 0.05 } },
      { name: 'flower', texture: flower, top: 0.3, h: [0.34, 0.55], w: [0, 0], tint: [0.72, 0.74, 0.58], full: true, aspect: 2.37, turf: 0, under: 0 },
    ] as GrassKind[]).map(({ blade, under, ...k }): GrassKind => (phone ? { ...k, tint: k.name === 'flower' ? k.tint : [k.tint[0] * 1.3, k.tint[1] * 1.3, k.tint[2] * 1.3] } : { ...k, ...(blade && { blade }), ...(under !== undefined && { under }) })),
    height: ground.at,
    at: remember((x, z) => {
      const y = ground.at(x, z), gap = Math.min(pathGap(x, z), isleGap(x, z), yards(x, z) + 0.2);
      if (gap < 0.5 || y < 1.9 || coast(x, z) < 15 || inland(x, z) > -2.4 || railGap(x, z) < 2.1 || ground.normal(x, z)[1] < 0.8) return { kind: -1, dense: 0 };
      if (Math.hypot((x - MOUNT.x) / 42, (z - MOUNT.z) / 36) < 1.08 || bare.some(([a, b, q]) => Math.hypot(x - a, z - b) < q)) return { kind: -1, dense: 0 };
      const wild = ss(5, 14, gap), f = fbm(x / 9 + 31, z / 9);
      // 路边一丛丛的花带
      if (gap > 0.9 && gap < 3.4 && fbm(x / 13 + 70, z / 13) > 0.12) return { kind: 2, dense: 1 };
      return { kind: wild > 0.5 && f > 0.16 ? 2 : wild > 0.6 && f < 0.05 ? 1 : 0, dense: 0.85 };
    }),
    ...(phone ? { near: 14, radius: 48, far: 110, density: 0.55 } : { radius: 90, far: 200, density: 0.85 }),
  });
  return { spots, update(eye) { trees.update(eye); for (const c of cards) if (c.views !== 0xff && c.views !== SHADOWS) c.views = SHADOWS; grass.update(eye); } };
}
/** 草一米一问，几圈草、来回走都问同样的地方：问过的记下来（一格一个字节） */
const remember = (at: (x: number, z: number) => { kind: number; dense: number }): typeof at => {
  const X0 = -360, Z0 = -320, N = 700, seen = new Uint8Array(N * N), known: { kind: number; dense: number }[] = [];
  return (x, z) => {
    const i = x - X0, j = z - Z0;
    if (!Number.isInteger(i) || !Number.isInteger(j) || i < 0 || j < 0 || i >= N || j >= N) return at(x, z);
    const k = j * N + i, had = seen[k]!;
    if (had) return known[had - 1]!;
    const g = at(x, z); let q = known.findIndex((e) => e.kind === g.kind && e.dense === g.dense);
    if (q < 0) q = known.push(g) - 1;
    seen[k] = q + 1;
    return known[q]!;
  };
};
/** 只进影子、不进画面 */
const SHADOWS = 0xfe;
/** 手机上近处的细树自己不投影子（镂空的叶子画进影子最费），一直由那几张卡片替它投：把卡片记下来，细模的影子关掉 */
const cardShadows = (r: Renderer, cards: Instance[]): Renderer => new Proxy(r, { get(t, k) {
  if (k === 'addStatic') return (mesh: Mesh, o?: InstanceOptions): Instance => { const card = mesh.name.startsWith('far-'), i = t.addStatic(mesh, card ? o : { ...o, castShadow: false }); if (card) cards.push(i); return i; };
  const v = Reflect.get(t, k, t) as unknown; return typeof v === 'function' ? (v.bind(t) as unknown) : v;
} });
/** 地上铺了东西、或立着房子的地方：不长草 */
const bare: readonly [number, number, number][] = [
  [58, 110, 14.4], [104, 121.5, 14.4], [-74, 104, 12.4], [-112, -72, 13.4], [-128, 62, 8.4], [150, 20, 15], [150, 34, 15], [140, 28, 14], [160, 28, 14], [98, 52, 16], [84, 44, 8], [112, 44, 8], [84, 60, 8], [112, 60, 8], [78, -34, 15], [-100, 30, 12], [-100, 40, 11], [0, 170, 24], [-18, 172, 12], [18, 172, 12],
  [-17, -78, 22], [17, -78, 22], [0, -58, 20], [-15, -57, 9], [15, -57, 9], ...[-14, 14].flatMap((x): [number, number, number][] => [92, 100, 108, 116, 124, 132, 140, 146].map((z) => [x, z, 8])), [-17, 154, 7], [17, 154, 7], [52, 66, 5.4],
];
