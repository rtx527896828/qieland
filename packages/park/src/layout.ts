// 园子的布局：海岛、湖、山、路、每件东西摆在哪儿。x 往东、z 往南、y 往上（米），水面 y = 0，平地 y = 2.4。
// 从南边的码头广场进大门，沿主街往北，尽头是湖对岸山坡上的城堡；广场上每个方向都看得见一个地标。
import { VOLCANO, isleGap, shore } from './isles';
import { rng, smooth2, toLine } from './math';

export type Pt = readonly [number, number];
export const FLAT = 2.4;
export const HUB = { x: 0, z: 52, r: 26 };
export const LAKE = { x: 0, z: 5, a: 74, b: 17.5 };
export const RIVER: Pt[] = smooth2([[-62, 4], [-88, -6], [-116, -22], [-146, -20], [-176, -34], [-214, -44], [-250, -50]]);
export const CASTLE = { x: 0, z: -80, y: 12 };
export const MOUNT = { x: 120, z: -86 };
export const SPAWN = { x: 0, z: 175, yaw: Math.PI };

/** 路：折线、多宽、铺什么。0 = 奶油铺石，1 = 紫灰铺石，2 = 碎石 */
export interface Path { line: Pt[]; w: number; pave: 0 | 1 | 2 }
const path = (w: number, pave: 0 | 1 | 2, ...p: Pt[]): Path => ({ line: smooth2(p, 8), w, pave });
export const PATHS: readonly Path[] = [
  path(14, 0, [0, 172], [0, 150], [0, 110], [0, 74]),
  path(9, 0, [0, 30], [0, 22]),
  path(9, 0, [0, -13], [0, -30], [0, -50], [0, -62], [0, -100]),
  path(7, 0, [22, 52], [48, 47], [84, 50], [128, 52], [170, 52], [200, 52]),                 // 东：海港大街
  path(6, 0, [18, 68], [36, 84], [62, 92], [84, 104], [112, 106], [138, 96], [150, 76], [150, 56]), // 东南：甜品园
  path(6, 2, [-22, 52], [-46, 48], [-74, 46], [-100, 48], [-128, 44], [-158, 34], [-182, 26]), // 西：收成林
  path(5, 2, [-18, 70], [-34, 86], [-58, 92], [-86, 92], [-108, 78], [-116, 60], [-114, 48]),   // 西南
  path(5, 1, [6, -50], [30, -46], [44, -30], [60, -26], [78, -27], [104, -24], [128, -10], [134, 14], [130, 36], [128, 50]), // 城堡 → 水晶矿山 → 海港
  path(5, 2, [-6, -50], [-30, -48], [-56, -52], [-80, -58], [-102, -58]),                       // 城堡 → 豆藤
  path(5, 2, [-104, -52], [-112.5, -42], [-116.4, -33], [-116.4, -22], [-116.4, -11], [-116, 2], [-112, 24], [-108, 46]),       // 豆藤 → 收成林（过小桥）
  path(5, 0, [0, -100], [0, -122], [0, -138]),                                                   // 城堡后门 → 北站
  // —— 岛往外长的四块（isles.ts）——
  path(5, 1, [0, -124], [-12, -131], [-24, -139], [-27.5, -149], [-21, -163], [-9, -174], [2, -180]),                        // 北站 → 月光湾
  path(5, 1, [2, -180], [-14, -183], [-29, -188], [-37, -191]), path(5, 1, [2, -180], [20, -184], [36, -193], [49, -200]),   // 月光湾 → 洋葱公馆、天文台
  path(6, 2, [-158, 34], [-172, 46], [-184, 50], [-191.5, 58], [-193, 70], [-194.5, 84], [-201, 97], [-213, 103.5], [-230, 104]), // 收成林 → 椒火岛
  path(5, 2, [-80, 92], [-100, 99], [-118, 102], [-132, 110], [-144, 123], [-152, 134], [-160, 143], [-167, 149]),            // 海盗湾 → 蒲公英崖
  path(6, 0, [138, 96], [144, 100], [150, 104.6], [155, 112], [158, 122], [158.5, 134]),                                       // 甜品园 → 糖霜赛道
];
export const RAIL: Pt[] = Array.from({ length: 73 }, (_, i) => { const a = (i / 72) * Math.PI * 2; return [188 * Math.sin(a), 10 + 157 * Math.cos(a)] as const; });
/** 环线上的站：名字、角度（0 = 正南，往东转） */
export const STATIONS = [
  { name: '大门站', a: 0.17 }, { name: '海港站', a: 1.42 }, { name: '城堡站', a: Math.PI }, { name: '收成站', a: -1.47 },
] as const;

const boxes = PATHS.map((p) => [Math.min(...p.line.map((q) => q[0])), Math.max(...p.line.map((q) => q[0])), Math.min(...p.line.map((q) => q[1])), Math.max(...p.line.map((q) => q[1]))] as const);
/** 离某种路（不给 = 所有路和广场）的边多远，负 = 在路上；远过 60 米的不细算 */
export function pathGap(x: number, z: number, pave?: 0 | 1 | 2): number {
  let d = pave === undefined ? Math.min(60, Math.hypot(x - HUB.x, z - HUB.z) - HUB.r) : 60;
  PATHS.forEach((p, i) => {
    if (pave !== undefined && p.pave !== pave) return;
    const b = boxes[i]!, far = Math.max(b[0] - x, x - b[1], b[2] - z, z - b[3]) - p.w / 2;
    if (far < d) d = Math.min(d, toLine(x, z, p.line).d - p.w / 2);
  });
  return d;
}
/** 离铁路中线多远 */
export const railGap = (x: number, z: number): number => { const e = Math.hypot(x / 188, (z - 10) / 157); return Math.abs(e - 1) > 0.25 ? 40 : toLine(x, z, RAIL).d; };

export type Solid = readonly [x: number, z: number, hw: number, hd: number, h?: number] | readonly [x: number, z: number, r: number];
export interface Item { id: string; x: number; z: number; yaw: number; /** 高度；不给 = 落在地上 */ y?: number; s?: number }
const it = (id: string, x: number, z: number, deg = 0, y?: number, s?: number): Item => ({ id, x, z, yaw: (deg * Math.PI) / 180, ...(y === undefined ? {} : { y }), ...(s === undefined ? {} : { s }) });

/** 设施（会动的那几件由各自的代码摆，这里只有底座） */
export const RIDES = {
  carousel: it('rides/carousel_base', 58, 110, -150), ferris: it('rides/ferris_frame', 232, 40, -90, FLAT), teacups: it('rides/teacups_base', 104, 121.5, 180),
  beanstalk: it('rides/beanstalk', -112, -72, 30), bumper: it('rides/bumper_hall', 150, 26, 0), coaster: it('rides/coaster_station', 78, -40, 0), ship: it('rides/ship_frame', -74, 108, 180),
  flume: it('rides/flume_station', -230, 94, 0, FLAT), manor: it('rides/manor', -50, -196, 70), comet: it('rides/observatory', 62, -206, -68), glide: it('rides/dandelion_tower', -172, 152, 134), kart: it('rides/kart_gate', 169, 134, 180),
} as const;
export const BOOTHS = { ring: it('street/booth_ring', 96, 40, 0), whack: it('street/booth_whack', 108, 62, 180), claw: it('street/booth_claw', 88, 62, 180) } as const;

/** 路两边、广场四周按间隔摆：沿折线每 step 米一对，离路边 off 米，脸朝路 */
function along(id: string, p: Path, from: number, to: number, step: number, off: number, side: 0 | 1 | -1 = 0, turn = 0): Item[] {
  const out: Item[] = [];
  let run = 0, next = from, flip = 1;
  for (let i = 0; i + 1 < p.line.length; i++) {
    const [ax, az] = p.line[i]!, [bx, bz] = p.line[i + 1]!, l = Math.hypot(bx - ax, bz - az);
    while (next <= run + l && next <= to) {
      const t = (next - run) / l, dx = (bx - ax) / l, dz = (bz - az) / l;
      for (const s of side === 0 ? [flip] : [side]) out.push({ id, x: ax + (bx - ax) * t - dz * s * (p.w / 2 + off), z: az + (bz - az) * t + dx * s * (p.w / 2 + off), yaw: Math.atan2(dz * s, -dx * s) + turn });
      flip = -flip as 1 | -1;
      next += step;
    }
    run += l;
  }
  return out;
}
const ring = (id: string, cx: number, cz: number, r: number, n: number, start = 0, inward = true): Item[] => Array.from({ length: n }, (_, i) => { const a = ((start + (360 * i) / n) * Math.PI) / 180; return { id, x: cx + r * Math.sin(a), z: cz + r * Math.cos(a), yaw: inward ? a + Math.PI : a }; });
const [MAIN, , UP, EAST, SOUTH, WEST, SW, NE, NW, FAR, , MOON, MOON1, MOON2, FIRE, CLIFF, SUGAR] = PATHS as unknown as Path[];
/** 撒东西时让开的大件：位置、半径 */
const HOLD = [[231, 123, 9], [159, 143, 9], [192, 114, 3], [217, 124, 3], [213, 160, 3], [178, 136, 3], [238, 154, 3], [193, 135, 3], [178, 122, 3], [-50, -196, 14], [62, -206, 17], [2, -182, 14]] as const;
/** 在一块地里随手撒 n 件：离路、赛道、水槽 off 米以上，彼此隔开 apart 米 */
function scatter(id: string, n: number, seed: number, x0: number, x1: number, z0: number, z1: number, off = 2, apart = 4, s: readonly [number, number] = [0.85, 1.2]): Item[] {
  const rnd = rng(seed), out: Item[] = [];
  for (let k = 0; k < n * 30 && out.length < n; k++) {
    const x = x0 + (x1 - x0) * rnd(), z = z0 + (z1 - z0) * rnd(), a = rnd() * 6.28, q = s[0] + (s[1] - s[0]) * rnd();
    if (shore(-60, x, z) < 13 || isleGap(x, z) < off || pathGap(x, z) < off || railGap(x, z) < 6 || Object.values(RIDES).some((r) => Math.hypot(r.x - x, r.z - z) < 11) || HOLD.some(([a, b, r]) => Math.hypot(a - x, b - z) < r) || out.some((o) => Math.hypot(o.x - x, o.z - z) < apart)) continue;
    out.push({ id, x, z, yaw: a, s: Math.round(q * 100) / 100 });
  }
  return out;
}

export const ITEMS: readonly Item[] = [
  it('arch/castle', CASTLE.x, CASTLE.z, 0, CASTLE.y), it('arch/castle_bridge', 0, 5, 0, FLAT), it('arch/fountain', HUB.x, HUB.z), it('arch/gate', 0, 154),
  // 主街：西边一排朝东，东边一排朝西
  ...[1, 3, 5, 7].map((n, i) => it(`street/shop_${n}`, -8.4, 139 - i * 14.1, 90)), ...[2, 4, 6, 8].map((n, i) => it(`street/shop_${n}`, 8.4, 139 - i * 14.1, -90)),
  it('street/clock', 0, 112), ...along('street/lamp', MAIN!, 44, 100, 14, -1.1, 1), ...along('street/lamp', MAIN!, 44, 100, 14, -1.1, -1),
  ...along('street/bench', MAIN!, 51, 96, 28, -1.3, 1), ...along('street/bench', MAIN!, 51, 96, 28, -1.3, -1), ...along('street/planter', MAIN!, 58, 96, 28, -1.4, 1), ...along('street/planter', MAIN!, 58, 96, 28, -1.4, -1),
  it('street/cart_popcorn', -4.6, 88, 70), it('street/cart_balloon', 4.8, 104, -80), it('street/cart_icecream', -19, 60, 110), it('street/bin', -6.2, 112, 90), it('street/bin', 6.2, 96, -90),
  // 大门外
  it('street/planter_long', -13, 170, 0), it('street/planter_long', 13, 170, 0), it('street/signpost', -8.5, 173, 20), it('cast/statue', 0, 80.5, 0), it('props/suitcases', 24.5, 163.2, -20), it('props/gifts', -9.6, 164.5, 30),
  // 广场
  ...ring('street/lamp', HUB.x, HUB.z, 22.5, 12, 15), ...ring('street/bench', HUB.x, HUB.z, 11.5, 8, 22.5, false), ...ring('street/planter_long', HUB.x, HUB.z, 24.6, 6, 30), it('street/signpost', 8, 72, 160), it('street/signpost', -8, 32, -20),
  it('props/topiary_snail', -17.5, 34, 20), it('props/topiary_swan', 17.5, 34, -20), it('props/topiary_teapot', 20, 74, -140), it('props/urn', -20, 74, 0), it('street/bin', 14, 62, -120), it('street/bin', -15, 42, 60),
  // 城堡坡道和前庭
  ...along('street/lamp', UP!, 4, 46, 10, 0.9, 1), ...along('street/lamp', UP!, 4, 46, 10, 0.9, -1), it('props/urn', -8, -57, 0), it('props/urn', 8, -57, 0), it('street/planter_long', -15, -57.5, 0), it('street/planter_long', 15, -57.5, 0), it('street/bench', -20, -52, 0), it('street/bench', 20, -52, 0),
  // 海港
  ...along('street/lamp', EAST!, 10, 176, 14, 0.8), it('arch/pier_gate', 196, 52, -90), it('props/barrels', 192, 45, 0), it('props/lifebuoy', 193, 59, -90), it('props/rowboat', 206, 74, 40), it('props/sandcastle', 196, 78, 0), it('street/parasol_table', 122, 62, 0), it('street/parasol_table', 128, 66, 40), it('street/parasol_table', 120, 68, 80), it('street/cart_popcorn', 116, 45, 0), it('street/cart_balloon', 172, 58, 180),
  ...along('street/bench', EAST!, 30, 170, 36, 0.9, 1), ...along('street/bin', EAST!, 48, 170, 44, 0.9, -1), it('arch/bandstand', 52, 66, 0),
  // 甜品园
  ...along('street/lamp', SOUTH!, 10, 150, 13, 0.8), it('props/macarons', 40, 96, 0), it('props/cupcake', 78, 92, 0), it('props/donut', 86, 112, -60), it('props/icecream', 122, 98, 0), it('props/lollipops', 74, 118, 0), it('props/cake', 128, 114, -40), it('props/lollipops', 134, 86, 90, undefined, 0.8), it('props/cupcake', 84, 130, 0, undefined, 0.8), it('street/cart_icecream', 80, 100, 150),
  it('street/parasol_table', 92, 98, 0), it('street/parasol_table', 97, 94, 50), it('street/parasol_table', 100, 100, 20), ...along('street/bench', SOUTH!, 30, 130, 30, 0.9, -1), it('props/tulips', 46, 90, 0), it('props/tulips', 70, 104, 0), it('props/tulips', 116, 112, 0), it('props/picnic', 58, 82, 20),
  // 收成林
  ...along('street/lamp', WEST!, 10, 150, 15, 0.8), it('arch/windmill', -128, 66, 120), it('arch/barn', -100, 24, 10), it('props/pumpkin_giant', -86, 36, 30), it('props/pumpkins', -92, 38, 0), it('props/pumpkins', -122, 34, 80), it('props/hay', -110, 33, 0), it('props/hay', -88, 26, 70), it('props/scarecrow', -138, 50, 20), it('props/veg_cart', -96, 41, -30), it('props/veg_crates', -91, 20, 100), it('props/milk_churn', -92.6, 29, 0),
  it('props/mushroom_red', -148, 24, 0), it('props/mushrooms', -154, 44, 40), it('props/mushroom_red', -62, 60, 90, undefined, 0.7), it('props/mushrooms', -52, 40, 0), it('props/mushroom_red', -166, 42, 200, undefined, 0.85), ...along('street/bench', WEST!, 36, 140, 40, 0.9, 1),
  // 西南
  ...along('street/lamp', SW!, 8, 110, 15, 0.8), it('props/barrels', -60, 98, 0), it('props/rowboat', -90, 104, 70), it('props/lifebuoy', -88, 98, 0), it('props/picnic', -40, 100, 0),
  // 矿山、豆藤
  ...along('street/lamp', NE!, 8, 190, 16, 0.7), ...along('street/lamp', NW!, 8, 100, 16, 0.7), ...along('street/lamp', FAR!, 6, 90, 18, 0.7), it('street/signpost', 60, -21, 0), it('street/bench', 92, -20, 180), it('street/bench', -92, -50, 0), it('arch/bridge_small', -116.4, -22, 0, FLAT),
  it('rides/crystal_5', 122, -88, 20), it('rides/crystal_4', 110, -98, 100), it('rides/crystal_4', 134, -76, 200), it('rides/crystal_3', 108, -74, 0), it('rides/crystal_3', 113, -108, 140), it('rides/crystal_2', 98, -88, 0), it('rides/crystal_2', 96, -66, 30), it('rides/crystal_1', 66, -30, 0), it('rides/crystal_1', 100, -30, 120), it('rides/crystal_2', 124, -30, 200), it('rides/crystal_1', 134, -2, 0), it('rides/crystal_1', 56, -34, 70), it('rides/crystal_2', 112, -34, 10),
  // 路边的绣球和郁金香
  ...along('props/hydrangea', SOUTH!, 16, 150, 17, 1.9), ...along('props/hydrangea', EAST!, 18, 170, 19, 1.9), ...along('props/hydrangea', WEST!, 20, 90, 21, 1.9), ...along('props/hydrangea', NW!, 16, 90, 19, 1.8), ...along('props/hydrangea', NE!, 14, 60, 15, 1.8), ...along('props/hydrangea', SW!, 14, 100, 23, 1.8), ...along('props/tulips', SOUTH!, 24, 150, 31, 2.1), ...along('props/tulips', EAST!, 27, 170, 37, 2.1),
  ...[-1, 1].flatMap((s) => [0, 1, 2, 3].map((i) => it('props/hydrangea', s * (7.4 + (i % 2)), -16 - i * 8.6, i * 70))),
  // 椒火岛：火山口的石冠、热带植物、路灯
  { id: 'rides/volcano_crown', x: VOLCANO.x, z: VOLCANO.z, yaw: 0, y: 25.2 }, ...along('street/lamp', FIRE!, 10, 130, 15, 0.8), it('street/signpost', -161, 40, 40), it('street/bench', -188, 67, -90), it('props/barrels', -243, 101, 0), it('props/veg_crates', -217, 108, 160),
  ...scatter('rides/banana_palm', 20, 3, -318, -198, -8, 118, 2.2, 6.5), ...scatter('rides/chili_tree', 16, 4, -318, -198, -8, 118, 2, 6.5), ...scatter('rides/fern_big', 34, 5, -318, -198, -8, 118, 1.6, 4),
  // 糖霜赛道：看台、赛道中间的大蛋糕、棉花糖树、糖果
  it('rides/kart_stand', 159.2, 143.4, 90), it('rides/sugar_castle', 231, 123, -70), ...along('rides/candy_cane', SUGAR!, 4, 42, 7, 0.7, 1), ...along('rides/candy_cane', SUGAR!, 4, 42, 7, 0.7, -1), it('street/cart_icecream', 155.6, 125, 90), it('street/bin', 154.6, 135, 90),
  it('props/donut', 192, 114, 160, undefined, 1.5), it('props/icecream', 217, 124, 200, undefined, 1.3), it('props/cupcake', 213, 160, 30, undefined, 1.4), it('props/macarons', 178, 136, 90, undefined, 1.5), it('props/lollipops', 238, 154, -60, undefined, 1.5), it('props/cake', 193, 135, 20, undefined, 1.2), it('props/lollipops', 178, 122, 120, undefined, 1.2),
  ...scatter('rides/floss_tree', 22, 21, 150, 272, 92, 194, 3.6, 6.5, [0.85, 1.35]), ...scatter('rides/floss_tree_b', 16, 22, 150, 272, 92, 194, 3.4, 6, [0.85, 1.3]), ...scatter('rides/gumdrop', 26, 23, 150, 272, 92, 194, 1.9, 5, [0.6, 1.1]),
  // 月光湾：广场中间的弯月亮，路边的月光花和蘑菇灯
  it('rides/moon_dial', 2, -182, 8), ...along('rides/mushlamp', MOON!, 6, 70, 11, 0.9), ...along('rides/mushlamp', MOON1!, 14, 30, 11, 0.9), ...along('rides/mushlamp', MOON2!, 14, 40, 11, 0.9), ...ring('street/bench', 2, -182, 11.6, 3, 80), it('street/signpost', -8, -170.4, 30), it('street/cart_popcorn', 13, -174, -130), it('street/bin', 15, -178, -90),
  ...scatter('rides/moonflower', 44, 41, -74, 88, -222, -150, 1.5, 3.2, [0.7, 1.25]), it('props/pumpkins', -30.6, -199, 60), it('props/pumpkins', -44, -183, 100), it('props/urn', 41, -205.6, 0), it('props/urn', 53.6, -193.4, 0),
  // 蒲公英崖：满坡的小蒲公英
  ...along('street/lamp', CLIFF!, 8, 100, 15, 0.8), it('street/signpost', -84, 98, 60), it('street/bench', -160.6, 151.6, 140), it('street/bench', -174, 142.4, 200), it('props/picnic', -152, 146, 30), it('props/veg_crates', -178.6, 147.6, 60),
  ...scatter('rides/puff_a', 46, 31, -214, -126, 104, 192, 1.4, 2.4, [0.7, 1.5]), ...scatter('rides/puff_b', 46, 32, -214, -126, 104, 192, 1.2, 2.2, [0.7, 1.3]),
  // 石头：河边湖边
  it('props/rock_c', -66, 22, 0), it('props/rock_a', -60, -14, 40), it('props/rock_b', 62, 21, 0), it('props/rock_c', 70, -12, 90), it('props/rock_a', -124, -12, 0), it('props/rock_b', -132, -30, 60), it('props/rock_a', -106, -30, 200), it('props/rock_b', 30, 23.5, 20), it('props/rock_b', -34, 24, 100), it('props/rock_a', 40, -13, 0), it('props/rock_c', -38, -14, 180),
];
/** 过水的两座桥（正南北）：中心、长的一半、桥面多宽的一半。桥头的地面垫到和桥面一样高 */
export const BRIDGES = [{ x: 0, z: 5, hd: 19, hw: 4.7 }, { x: -116.4, z: -22, hd: 8, hw: 2 }] as const;
/** 栈桥：平台（桥面高 FLAT）。x0..x1、z0..z1 */
export const DECKS = [{ x0: 196, x1: 256, z0: 47, z1: 57 }, { x0: 216, x1: 256, z0: 27, z1: 57 }] as const;

