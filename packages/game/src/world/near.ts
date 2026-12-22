// 新区的小件多：离远了看不清的就不画（也不进影子）。看多大的东西定多远：一人高的一百来米，房子一样大的不管。
import type { Instance } from '@dream/engine';
import type { V3 } from '@qie/park';

export interface Near { add(inst: Instance, x: number, z: number, size: number): void; update(eye: V3): void }
export function createNear(): Near {
  const list: { inst: Instance; x: number; z: number; d: number; on: boolean }[] = []; let k = 0;
  return {
    add(inst, x, z, size) { const d = Math.min(300, 60 + size * 34); if (size < 9) list.push({ inst, x, z, d, on: true }); },
    // 一帧只看四分之一，进出各留一点余量，不在边上来回闪
    update(eye) { k = (k + 1) % 4; for (let i = k; i < list.length; i += 4) { const q = list[i]!, d = Math.hypot(q.x - eye[0], q.z - eye[2]) + Math.max(0, eye[1] - 30) * 0.4, on = d < q.d * (q.on ? 1.06 : 1); if (on !== q.on) { q.on = on; q.inst.visible = on; } } },
  };
}
/** 新区里归它管的件 */
export const SMALL = /^rides\/(candy_cane|floss_tree|gumdrop|chili_tree|banana_palm|fern_big|tomb|moonflower|puff|mushlamp)/;
