// 十二只金茄子藏在园子各处：靠近了会叮叮响，碰到就收下。
import type { Instance } from '@dream/engine';
import { pose } from './puppet';
import type { Ctx } from './rides/ride';
import { store, type SaveData } from './save';

/** 位置（不给高度就在地上）；都在走得到的地方 */
export const GOLD: readonly [x: number, z: number, y?: number][] = [[-15.5, 163], [22, 90], [0, -100], [43, 101], [-146, 30], [-97, 28], [-120, -82], [246, 32], [110, -26], [-68, 28], [142, 118], [0, 5]];
export async function hideGold(x: Ctx, save: SaveData): Promise<{ update(dt: number): void }> {
  const l = await x.models.load('misc/gold_eggplant');
  const left: { i: number; inst: Instance; p: [number, number, number] }[] = GOLD.flatMap(([gx, gz], i) => (save.gold.includes(i) ? [] : [{ i, inst: x.r.addStatic(l.mesh), p: [gx, x.world.floor(gx, gz, 99), gz] as [number, number, number] }]));
  let ring = 0;
  return {
    update(dt) {
      ring -= dt; const q = x.player.p;
      for (const g of [...left]) {
        const d = Math.hypot(g.p[0] - q[0], g.p[2] - q[2]), t = x.now() * 1.6 + g.i;
        g.inst.visible = d < 90; g.inst.setMatrix(pose([g.p[0], g.p[1] + 0.35 + Math.sin(t) * 0.09, g.p[2]], t));
        if (d < 16 && ring < 0) { ring = 0.25 + d * 0.09; x.sound.chime(4 + (g.i % 3)); }
        if (d < 1 && Math.abs(g.p[1] - q[1]) < 1.6) {
          x.r.removeInstance(g.inst); left.splice(left.indexOf(g), 1); save.gold.push(g.i); const n = save.gold.length;
          save.medals.gold = n >= 12 ? 3 : n >= 7 ? 2 : n >= 3 ? 1 : 0; store(save); x.sound.fanfare(1); x.hud.pop(`金茄子 ${n} / ${GOLD.length}`); x.player.busy = 'cheer';
        }
      }
    },
  };
}
