// 室内的光：黑暗骑乘、星空隧道这些布景不在岛上，摆在很远的地方，人坐进去才画。进去以后太阳、天光、雾、阴影都换成屋里的，
// 出来把天空重新摆一遍。白天坐进去也是夜里的灯。
import type { Renderer } from '@dream/engine';
import type { V3 } from '@qie/park';
import type { Palette } from '../palette';

/** 布景都摆在这附近：离岛一公里多，互相也看不见 */
export const AWAY: V3 = [1500, 100, 1500];
export interface Mood { /** 天光、地光 */ sky: V3; ground: V3; /** 斜着打的一束主光，不要就是 0 */ sun?: V3; dir?: V3; fog: V3; near: number; far: number; dense: number; exposure: number; /** 环境反射几成 */ env: number; bloom: number }

export class Indoor {
  private mood: Mood | null = null; private kept: { env: number; diffuse: number; shadow: boolean; sky: number; dir: V3; bottom: number; top: number; amount: number } | null = null;
  /** 换成屋里的光；null = 出来 */
  set(m: Mood | null): void { this.mood = m; }
  get on(): boolean { return this.mood !== null; }
  /** 每帧画之前叫一次；back = 出来以后把天空重新摆一遍 */
  frame(r: Renderer, pal: Palette, back: () => void): void {
    const { mood: m, kept: k } = this;
    if (!m) {
      if (!k) return;
      this.kept = null; Object.assign(r.env, { intensity: k.env, diffuse: k.diffuse }); Object.assign(r.fog, { heightBottom: k.bottom, heightTop: k.top, heightAmount: k.amount }); r.shadow.enabled = k.shadow; r.post.sky = k.sky; r.light.direction = k.dir; back(); return;
    }
    if (!k) { this.kept = { env: r.env.intensity, diffuse: r.env.diffuse, shadow: r.shadow.enabled, sky: r.post.sky, dir: [...r.light.direction] as V3, bottom: r.fog.heightBottom, top: r.fog.heightTop, amount: r.fog.heightAmount }; pal.night(1); }
    r.shadow.enabled = false; r.light.color = m.sun ?? [0, 0, 0]; if (m.dir) r.light.direction = m.dir; r.light.ambientSky = m.sky; r.light.ambientGround = m.ground;
    Object.assign(r.env, { intensity: m.env }); Object.assign(r.fog, { color: m.fog, start: m.near, end: m.far, opacity: m.dense, heightAmount: 0 });
    Object.assign(r.post, { exposure: m.exposure, stars: 0, volumetric: 0, sky: 0 }); r.bloom.strength = m.bloom;
  }
}
export const indoor = new Indoor();
