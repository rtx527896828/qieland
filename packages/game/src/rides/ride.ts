// 设施的共同约定：场上转着的部分 tick 每帧都跑；玩家坐上去之后 step 每帧给镜头，返回 null 就是结束。
import type { Instance, Renderer } from '@dream/engine';
import type { Item, V3, World } from '@qie/park';
import type { Camera, View } from '../camera';
import type { Crowd } from '../crowd';
import type { Hud } from '../hud';
import type { Loaded, Models } from '../models';
import type { Palette } from '../palette';
import type { Controls, Player } from '../player';
import { mul, pose, shift, type M4 } from '../puppet';
import type { Sound } from '../sound';
import type { Near } from '../world/near';

export interface Ctx { r: Renderer; pal: Palette; models: Models; world: World; player: Player; cam: Camera; hud: Hud; sound: Sound; crowd: Crowd; near: Near; now(): number; dark(): number }
export type Medal = 0 | 1 | 2 | 3;
export interface Ride {
  readonly id: string; readonly name: string;
  /** 走到哪儿能上：圆心、半径；按钮上的字 */
  readonly at: readonly { x: number; z: number; r: number }[]; readonly verb: string;
  /** 上去以后的操作说明 */
  readonly help: string;
  /** 下来站的地方 */
  readonly exit: { x: number; z: number; yaw: number };
  /** 布景要现读的项目：先读好（自动玩家用；人玩时进门那几秒自己等） */
  warm?(): Promise<unknown>;
  tick(dt: number): void;
  enter(gate: number): void;
  /** 半路下来（或结束后）：场上的部分回到没人玩的样子 */
  stop(): void;
  /** 自动玩家用：这一刻高手会看什么（各项目自己定） */
  aid?(): number[];
  /** 有第二个镜头，按 V 换 */
  readonly views?: boolean;
  step(dt: number, c: Controls): View | null;
}
/** 名次：分数过几条线 */
export const medal = (v: number, bronze: number, silver: number, gold: number): Medal => (v >= gold ? 3 : v >= silver ? 2 : v >= bronze ? 1 : 0);

/** 设施自己的坐标系：底座怎么摆的，动的件都乘在它后面 */
export function frameOf(x: Ctx, i: Item): M4 { return pose([i.x, i.y ?? x.world.ground.at(i.x, i.z), i.z], i.yaw); }
export const seat = (l: Loaded, name: string): M4 => { const s = l.meta.sockets?.[name]; return s ? shift(s.p[0], s.p[1], s.p[2], s.yaw) : shift(0, 1, 0); };
export const spin = (axis: 'x' | 'y' | 'z', a: number): M4 => (axis === 'y' ? shift(0, 0, 0, a) : axis === 'x' ? shift(0, 0, 0, 0, a) : shift(0, 0, 0, 0, 0, a));
export const chain = (...m: ArrayLike<number>[]): M4 => m.reduce<M4>((a, b) => mul(a, b), shift(0, 0, 0));
export const put = (x: Ctx, l: Loaded): Instance => x.r.addStatic(l.mesh);
export const posOf = (m: ArrayLike<number>): V3 => [m[12]!, m[13]!, m[14]!];
/** 平滑收敛 */
export const ease = (v: number, to: number, dt: number, k: number): number => v + (to - v) * (1 - Math.exp(-dt * k));
