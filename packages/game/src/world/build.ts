// 把清单里的东西摆出来：建筑、设施的底座、摆件，夜灯，走路要躲的障碍，桥和栈桥的台面。
import type { Instance, Mesh, PointLight, Renderer } from '@dream/engine';
import { BOOTHS, DECKS, FLAT, ITEMS, RIDES, STATIONS, World, coast, mix, pathGap, railGap, yards, type Item } from '@qie/park';
import type { Meta, Models } from '../models';
import type { Palette } from '../palette';
import { SMALL, outland, type Near } from './near';
import solids from './solids.json';

export const place = (x: number, y: number, z: number, yaw = 0, s = 1): number[] => { const c = Math.cos(yaw) * s, n = Math.sin(yaw) * s; return [c, 0, -n, 0, 0, s, 0, 0, n, 0, c, 0, x, y, z, 1]; };
/** 件自己的坐标 → 世界坐标 */
export const local = (i: Item, y: number, p: readonly number[]): [number, number, number] => { const c = Math.cos(i.yaw), n = Math.sin(i.yaw), s = i.s ?? 1; return [i.x + (p[0]! * c + p[2]! * n) * s, y + p[1]! * s, i.z + (-p[0]! * n + p[2]! * c) * s]; };

type Part = readonly [x: number, z: number, hw: number, hd: number, y0?: number, y1?: number] | readonly [x: number, z: number, r: number];
/**
 * 镜头要躲的大块（不写 = 一整个包围盒）。走路用的障碍是照着模型算出来的（solids.json，pnpm solids），
 * 只有 WALL 里的几样两边都算：设施里头有东西在动，不让人走进去；桥的栏杆
 */
const PARTS: Record<string, readonly Part[]> = {
  'arch/castle': [[-15.6, 0, 12.4, 16], [15.6, 0, 12.4, 16]], 'arch/castle_bridge': [[-5.1, 0, 0.72, 19.4, -6, 1.6], [5.1, 0, 0.72, 19.4, -6, 1.6]], 'arch/bridge_small': [[-2, 0, 0.2, 8, -4, 1.6], [2, 0, 0.2, 8, -4, 1.6]],
  'arch/gate': [[-4.7, 0, 1.1, 2], [4.7, 0, 1.1, 2], [-12.6, 0, 4, 3], [12.6, 0, 4, 3]], 'arch/pier_gate': [[-4.5, 0, 0.6], [4.5, 0, 0.6]], 'arch/fountain': [[0, 0, 5.6]], 'rides/flume_station': [[0, 0, 8, 6]], 'rides/dandelion_tower': [[0, 0, 1.7]], 'rides/observatory': [[-10.6, -0.6, 3.4], [10.6, -0.6, 3.4], [-15, -2, 2.3], [15, -2, 2.3], [0, -2.5, 7.4, 4.8], [-5.2, 4, 2.2, 3], [5.2, 4, 2.2, 3]], 'rides/manor': [[0, 0, 8, 5.6], [-7.8, 3.8, 2.8], [7.9, 3.6, 2.8]], 'rides/kart_gate': [[-5.9, 0, 1.2], [5.9, 0, 1.2]], 'rides/kart_stand': [[0, 0, 5.6, 2.4]], 'rides/sugar_castle': [[0, 0, 5.7]], 'arch/barn': [[0, -1, 7, 5]], 'arch/windmill': [[0, 0, 4]], 'arch/bandstand': [[0, 0, 4.6]],
  'rides/carousel_base': [[0, 0, 9.6]], 'rides/teacups_base': [[0, 0, 12.1]], 'rides/beanstalk': [[0, 0, 5.4]], 'rides/bumper_hall': [[-7.5, 9.3, 6, 0.3, 0, 1], [7.5, 9.3, 6, 0.3, 0, 1], [0, -9.3, 13.3, 0.3], [-13.3, 0, 0.3, 9.3], [13.3, 0, 0.3, 9.3], [0, 0, 13, 9]],
  'rides/coaster_station': [[0, 0, 13, 7]], 'rides/ship_frame': [[0, 0, 7.5, 3.4]], 'rides/ferris_frame': [[0, 0, 9, 6]], 'rides/crystal_gate': [[-4.2, 0, 1.2, 4], [4.2, 0, 1.2, 4]],
  'street/lamp': [[0, 0, 0.24]], 'street/signpost': [[0, 0, 0.2]], 'street/clock': [[0, 0, 0.6]], 'props/tulips': [[0, 0, 0.9]], 'props/mushroom_red': [[0, 0, 0.8]], 'props/lollipops': [[0, 0, 1.3]], 'props/picnic': [], 'props/lifebuoy': [[0, 0, 0.3]], 'props/scarecrow': [[0, 0, 0.4]],
};
const WALL = /^rides\/(?!crystal)|bridge|fountain|pier_rail/;
export interface Built { world: World; lamps: { light: PointLight; power: number }[]; missing: string[]; items: { item: Item; y: number; meta: Meta }[]; /** 手机上：离得远的小摆件先不画。每帧叫 */ cull(eye: readonly number[]): void }

export async function buildPark(r: Renderer, pal: Palette, models: Models, world: World, near: Near, phone = false): Promise<Built> {
  const all: Item[] = [...ITEMS.filter((i) => !/hydrangea|tulips/.test(i.id) || (pathGap(i.x, i.z) > 0.9 && yards(i.x, i.z) > 1.2 && railGap(i.x, i.z) > 3)), ...Object.values(RIDES), ...Object.values(BOOTHS), { id: 'rides/crystal_gate', x: 117, z: -53.2, yaw: Math.PI / 2 - 0.05, y: 2.9 }];
  // 栈桥：一节节拼；边上一圈栏杆（两块台面相接的地方不立）
  for (const d of DECKS) for (let x = d.x0 + 5; x < d.x1; x += 10) for (let z = d.z0 + 5; z < d.z1; z += 10) if (!all.some((i) => i.id === 'arch/pier' && i.x === x && i.z === z)) all.push({ id: 'arch/pier', x, z, yaw: 0, y: FLAT });
  const deckAt = (x: number, z: number): boolean => DECKS.some((d) => x > d.x0 && x < d.x1 && z > d.z0 && z < d.z1);
  for (const i of all.filter((q) => q.id === 'arch/pier')) for (const [nx, nz] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) if (!deckAt(i.x + nx * 6, i.z + nz * 6) && coast(i.x + nx * 6, i.z + nz * 6) < 14 && pathGap(i.x + nx * 5, i.z + nz * 5) > 0) for (const k of [-2.5, 2.5]) all.push({ id: 'arch/pier_rail', x: i.x + nx * 4.8 + (nz ? k : 0), z: i.z + nz * 4.8 + (nx ? k : 0), yaw: nx ? Math.PI / 2 : 0, y: FLAT });
  for (const s of STATIONS) all.push({ id: 'arch/railway_station', x: 188 * Math.sin(s.a) - 4.2 * Math.sin(s.a), z: 10 + 157 * Math.cos(s.a) - 4.2 * Math.cos(s.a), yaw: Math.atan2(157 * Math.sin(s.a), 188 * Math.cos(s.a)) });
  const missing = new Set<string>(), lamps: Built['lamps'] = [], items: Built['items'] = [];
  const ids = [...new Set(all.map((i) => i.id))].filter((id) => models.has(id) || (missing.add(id), false));
  const got = new Map((await Promise.all(ids.map((id) => models.load(id)))).map((l) => [l.id, l]));
  const { ground } = world, small: { inst: Instance; x: number; z: number; far: number }[] = [], plains = new Map<string, [shade: Mesh, far: Mesh]>(), grey = phone ? r.createMaterial({ name: 'shade', kind: 'pbr', baseColor: [1, 1, 1, 1], roughness: 1 }) : null, pairs: { inst: Instance; plain: Instance; x: number; z: number; r: number; far: boolean }[] = [];
  for (const i of all) {
    const l = got.get(i.id);
    if (!l) continue;
    const y = i.y ?? ground.at(i.x, i.z), s = i.s ?? 1, c = Math.cos(i.yaw), n = Math.sin(i.yaw), m = l.meta;
    const g = l.data.meshes[0]!, whole = grey && g.submeshes.length > 3 && !l.data.textures.length, inst = r.addStatic(l.mesh, { matrix: place(i.x, y, i.z, i.yaw, s), castShadow: !whole }), both = [inst];
    // 手机：一栋楼十几到三四十种料，一种画一次。另备两份合并的：一份只投影（一次画完），一份带颜色，离远了画面换成它（贴图、凹凸本来就看不清了）
    if (whole) { let q = plains.get(i.id); if (!q) plains.set(i.id, q = [r.createMesh({ ...g, name: `shade-${i.id}`, submeshes: [{ material: 0, start: 0, count: g.indices.length }] }, [grey]), pal.far(l.data, `far-${i.id}`)]); const matrix = place(i.x, y, i.z, i.yaw, s), plain = r.addStatic(q[1], { matrix, castShadow: false }), shade = r.addStatic(q[0], { matrix }); plain.views = 0; shade.views = 0xfe; both.push(plain, shade); pairs.push({ inst, plain, x: i.x, z: i.z, r: Math.hypot(m.max[0] - m.min[0], m.max[2] - m.min[2]) * 0.5 * s, far: false }); }
    const big = Math.hypot(m.max[0] - m.min[0], m.max[1] - m.min[1], m.max[2] - m.min[2]) * s, tall = m.max[1] * s, few = SMALL.test(i.id), size = few ? tall : Math.max(tall, m.tris > 6000 ? 9 : 0);
    // 外圈的归 near 管，其余的手机上归 small 管，不两边一起管。大件只收影子：有合成影子的收合成的那件，别把原件的影子又打开
    if (few || outland(i.x, i.z)) { for (const q of size >= 9 ? [both.at(-1)!] : both) near.add(q, i.x, i.z, size); }
    else if (phone && big < 7) for (const q of both) small.push({ inst: q, x: i.x, z: i.z, far: big < 3.5 ? 65 : 110 });
    items.push({ item: i, y, meta: m });
    for (const t of m.lights ?? []) lamps.push({ light: r.lights.add({ position: local(i, y, t.p), color: [1, 0.66, 0.36], intensity: 0, radius: t.radius * 1.15, shadow: false }), power: t.power });
    const h = (m.max[1] - 0) * s;
    if (i.id === 'arch/pier') continue;
    const parts: readonly Part[] = i.id === 'arch/railway_station' ? [] : PARTS[i.id] ?? (/pier_rail/.test(i.id) ? [[0, 0, 2.5, 0.12]] : [[(m.min[0] + m.max[0]) / 2, (m.min[2] + m.max[2]) / 2, ((m.max[0] - m.min[0]) / 2) * 0.92, ((m.max[2] - m.min[2]) / 2) * 0.92]]);
    for (const p of parts) {
      const w = { x: i.x + (p[0] * c + p[1] * n) * s, z: i.z + (-p[0] * n + p[1] * c) * s };
      const walk = WALL.test(i.id) || !(i.id in solids);
      if (p.length === 3) world.add({ ...w, r: p[2] * s, y0: y - 1, y1: y + h, cam: p[2] * s > 0.8, walk });
      else world.add({ ...w, hw: p[2] * s, hd: p[3] * s, yaw: i.yaw, y0: y + (p[4] ?? -1), y1: y + (p[5] ?? h), cam: h > 1.8 && !/bridge|rail/.test(i.id), walk });
    }
    const own = (solids as Record<string, { low: number[][]; high: number[][] }>)[i.id];
    for (const [list, y0, y1] of own ? [[own.low, -1.5, h], [own.high, 1.3, h]] as const : []) for (const q of list) {
      const w = { x: i.x + (q[0]! * c + q[1]! * n) * s, z: i.z + (-q[0]! * n + q[1]! * c) * s, y0: y + y0 * s, y1: y + y1, cam: false };
      world.add(q.length === 3 ? { ...w, r: q[2]! * s } : { ...w, hw: q[2]! * s, hd: q[3]! * s, yaw: i.yaw });
    }
  }
  const { decks } = world, rect = (x0: number, x1: number, z0: number, z1: number, y: (x: number, z: number) => number | null): void => void decks.push({ x0, x1, z0, z1, y });
  rect(-4.7, 4.7, -14.2, 24.2, (_, z) => FLAT + 0.02 + 1.2 * Math.max(0, 1 - ((z - 5) / 19) ** 2));
  rect(-118.4, -114.4, -30.2, -13.8, (_, z) => FLAT + 0.02 + 1.1 * Math.max(0, 1 - ((z + 22) / 8) ** 2));
  for (const d of DECKS) rect(d.x0 - 1, d.x1, d.z0, d.z1, (x) => mix(ground.at(x, d.z0 + 5), FLAT, Math.min(1, x - d.x0 + 1)));
  for (const q of STATIONS) {
    const sx = 188 * Math.sin(q.a), sz = 10 + 157 * Math.cos(q.a), yaw = Math.atan2(157 * Math.sin(q.a), 188 * Math.cos(q.a)), px = sx - 4.2 * Math.sin(q.a), pz = sz - 4.2 * Math.cos(q.a), y = ground.at(px, pz) + 0.55;
    rect(px - 13, px + 13, pz - 13, pz + 13, (x, z) => { const u = (x - px) * Math.cos(yaw) - (z - pz) * Math.sin(yaw), v = (x - px) * Math.sin(yaw) + (z - pz) * Math.cos(yaw); const d = Math.max(Math.abs(u) - 12.08, Math.abs(v) - 3.06); return d < 0.5 ? y - 0.55 * Math.max(0, d / 0.5) : null; }); // 边上半米当缓坡：脚先抬起来，身子不插进台沿
  }
  let turn = 0;
  return { world, lamps, missing: [...missing], items, cull(eye) {
    for (let k = turn % 6; k < pairs.length; k += 6) { const q = pairs[k]!, far = Math.hypot(q.x - eye[0]!, q.z - eye[2]!, eye[1]!) - q.r > (q.far ? 74 : 80); if (far !== q.far) { q.far = far; q.inst.views = far ? 0 : 0xff; q.plain.views = far ? 0xff : 0; } }
    if (small.length && turn++ % 10 === 0) for (const q of small) { const on = Math.hypot(q.x - eye[0]!, q.z - eye[2]!) < q.far; if (q.inst.visible !== on) q.inst.visible = on; } } };
}
