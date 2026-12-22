// 岛往外长的四块地上的树：每块一种长相。只管主岛那张网格以外的地方。
import type { TreeSpot } from '@dream/nature';
import { BLUFF, fbm, isleGap, pathGap, coast, railGap, rng, ss, RIDES, ITEMS, type Ground } from '@qie/park';

type Kind = 'broadleaf' | 'elm' | 'pine' | 'peach' | 'maple' | 'willow';
const HOLD = ITEMS.filter((i) => shoreOnly(i.x, i.z) && !/lamp|bench|signpost|tulips|hydrangea|puff|gumdrop|fern/.test(i.id)).map((i) => [i.x, i.z] as const);
function shoreOnly(x: number, z: number): boolean { return x < -190 || z < -150 || z > 105 && (x < -120 || x > 145); }
/** x0…x1、z0…z1 是主岛种树的范围，里头的不重复种 */
export function isleTrees(ground: Ground, main: readonly [number, number, number, number], big: readonly (readonly [number, number, number])[]): TreeSpot<Kind>[] {
  const out: TreeSpot<Kind>[] = [], rnd = rng(311), STEP = 5.8;
  for (let gz = -262; gz < 205; gz += STEP) for (let gx = -330; gx < 285; gx += STEP) {
    const x = gx + (rnd() - 0.5) * 4.6, z = gz + (rnd() - 0.5) * 4.6, roll = rnd(), size = rnd(), pick = rnd();
    if (x > main[0] && x < main[1] && z > main[2] && z < main[3]) continue;
    const c = coast(x, z); if (c < 15) continue;
    const gap = Math.min(pathGap(x, z), isleGap(x, z)); if (gap < 3.2 || railGap(x, z) < 5.4) continue;
    if (Object.values(RIDES).some((r) => Math.hypot(r.x - x, r.z - z) < 19) || HOLD.some(([a, b]) => Math.hypot(a - x, b - z) < 4) || big.some(([a, b, q]) => Math.hypot(a - x, b - z) < q)) continue;
    if (ground.normal(x, z)[1] < 0.84 || Math.hypot(x - BLUFF.x, z - BLUFF.z) < 16) continue;
    const wood = ss(0, 0.3, fbm(x / 30 + 5, z / 30)), rim = ss(40, 20, c), north = z < -150, west = x < -190 && z < 125, east = x > 140;
    const dense = (north ? 0.34 + 0.4 * wood : west ? 0.16 + 0.16 * wood : east ? 0.05 + 0.12 * rim : 0.2 + 0.25 * rim) * ss(2, 9, gap);
    if (roll > dense) continue;
    const kind: Kind = north ? (pick < 0.62 ? 'pine' : pick < 0.86 ? 'willow' : 'elm') : west ? (pick < 0.7 ? 'broadleaf' : 'elm') : east ? (pick < 0.82 ? 'peach' : 'broadleaf') : pick < 0.6 ? 'pine' : 'maple';
    out.push({ x, y: ground.at(x, z) - 0.05, z, k: 0.05 + size * 0.5, kind });
  }
  return out;
}
