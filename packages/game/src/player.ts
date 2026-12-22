// 主角：走、跑、跳，跟在背后的镜头（撞墙往回收，走久了自己慢慢转到背后）。
import { World, clamp, mix, wrap, type V3 } from '@qie/park';
import type { View } from './camera';
import { Puppet, pose } from './puppet';

export interface Controls {
  /** 走：右、前，−1..1 */
  mx: number; mz: number; run: boolean;
  /** 这一帧按下 / 正按着 / 这一帧松开 */
  jump: boolean; act: boolean; /** 换镜头 */ view: boolean; hold: boolean; up: boolean;
  /** 这一帧镜头转了多少（弧度）、滚轮 */
  lookX: number; lookY: number; zoom: number;
  /** 指着画面哪儿（−1..1，右、上为正），点了没有 */
  px: number; py: number; click: boolean; touch: boolean;
}
export const idle = (): Controls => ({ mx: 0, mz: 0, run: false, jump: false, act: false, view: false, hold: false, up: false, lookX: 0, lookY: 0, zoom: 0, px: 0, py: 0, click: false, touch: false });

/** 推杆的方向换成世界里的朝向：上 = 镜头看的方向（背对镜头走远），右 = 画面右边 */
export const heading = (camYaw: number, mx: number, mz: number): number => camYaw + Math.PI - Math.atan2(mx, mz);

export class Player {
  p: V3; yaw: number; v = 0; vy = 0; onGround = true;
  camYaw: number; camPitch = 0.16; dist = 5; private lookIdle = 9; private reach = 1; private lift = 0; dizzy = 0; busy: 'cheer' | 'wave' | 'dance' | null = null;
  /** 落地、迈步（给声音和尘土用） */
  onStep: ((kind: 'step' | 'land' | 'jump', p: V3, speed: number) => void) | null = null;
  private stepAt = 0;
  constructor(public puppet: Puppet, private readonly world: World, at: { x: number; z: number; yaw: number }) {
    this.p = [at.x, world.floor(at.x, at.z, 99), at.z]; this.yaw = at.yaw; this.camYaw = at.yaw + Math.PI;
  }
  teleport(x: number, z: number, yaw: number, y = 99): void { this.p = [x, this.world.floor(x, z, y), z]; this.yaw = yaw; this.camYaw = yaw + Math.PI; this.camPitch = 0.16; this.v = this.vy = 0; this.busy = null; }
  update(dt: number, c: Controls): void {
    const { p, world } = this;
    this.dizzy = Math.max(0, this.dizzy - dt);
    let mx = c.mx, mz = c.mz;
    const m = Math.min(1, Math.hypot(mx, mz)), t = performance.now() / 1000;
    if (m > 0.05) this.busy = null;
    let want = m * (c.run ? 7.4 : 3.6), dir = this.yaw;
    if (m > 0.05) {
      dir = heading(this.camYaw, mx, mz); // 屏幕的"前" = 镜头看的方向
      if (this.dizzy > 0) { dir += Math.sin(t * 2.2) * 0.9 * Math.min(1, this.dizzy / 3); want *= 0.6; }
      this.yaw += wrap(dir - this.yaw) * (1 - Math.exp(-dt * 11));
    }
    this.v += (want - this.v) * (1 - Math.exp(-dt * (want > this.v ? 8 : 12)));
    const [x, z] = world.move(p, Math.sin(this.yaw) * this.v * dt, Math.cos(this.yaw) * this.v * dt, this.puppet.radius, this.puppet.tall, world.people);
    const real = Math.hypot(x - p[0], z - p[2]) / Math.max(dt, 1e-3);
    p[0] = x; p[2] = z;
    const f = world.floor(x, z, p[1]);
    if (c.jump && this.onGround) { this.vy = 6.1; this.onGround = false; this.onStep?.('jump', p, 0); }
    if (!this.onGround || f < p[1] - 0.7) {
      this.onGround = false; this.vy -= 17 * dt; p[1] += this.vy * dt;
      if (p[1] <= f) { p[1] = f; this.onGround = true; if (this.vy < -4) this.onStep?.('land', p, -this.vy); this.vy = 0; }
    } else p[1] = mix(p[1], f, 1 - Math.exp(-dt * 18));
    const speed = Math.min(this.v, real);
    if (this.onGround && speed > 0.6) { this.stepAt += speed * dt; if (this.stepAt > (c.run ? 1.05 : 0.62)) { this.stepAt = 0; this.onStep?.('step', p, speed); } }
    this.puppet.act = !this.onGround ? 'jump' : this.dizzy > 0 ? 'dizzy' : speed > 4.6 ? 'run' : speed > 0.25 ? 'walk' : (this.busy ?? 'idle');
    const look = m > 0.05 ? 0 : clamp(wrap(this.camYaw + Math.PI - this.yaw), -0.8, 0.8) * 0.6;
    this.puppet.update(dt, pose(p, this.yaw), { speed, look });
  }
  view(dt: number, c: Controls): View {
    this.lookIdle = c.lookX || c.lookY ? 0 : this.lookIdle + dt;
    this.camYaw -= c.lookX; this.camPitch = clamp(this.camPitch + c.lookY, -0.32, 1.15); this.dist = clamp(this.dist * (1 + c.zoom * 0.12), 2.6, 11);
    // 往前走、手没在转镜头：镜头慢慢绕回背后；朝着镜头走时不绕
    if (this.lookIdle > 1 && this.v > 1) { const d = -Math.atan2(c.mx, c.mz); if (Math.abs(d) < 2.4 && (c.mx || c.mz)) this.camYaw += Math.sin(d) * 0.9 * dt; this.camPitch += (0.16 - this.camPitch) * dt * 0.25; }
    const s = this.puppet.scale, look: V3 = [this.p[0], this.p[1] + 1.12 * s + 0.14, this.p[2]], q = Math.cos(this.camPitch), d = this.dist * (0.55 + 0.45 * s);
    const eye: V3 = [look[0] + Math.sin(this.camYaw) * q * d, look[1] + Math.sin(this.camPitch) * d, look[2] + Math.cos(this.camYaw) * q * d];
    const k = this.world.reach(look, eye);
    this.reach = k < this.reach ? k : mix(this.reach, k, 1 - Math.exp(-dt * 3)); // 收得快、放得慢
    const e = this.reach;
    const ex = look[0] + (eye[0] - look[0]) * e, ez = look[2] + (eye[2] - look[2]) * e;
    // 不陷进坡里：镜头到人这一路上的地面都要在视线下面
    let ey = look[1] + (eye[1] - look[1]) * e + (1 - e) ** 2 * 0.9 * s; // 被墙顶到跟前时抬到头顶上往下看，不钻进身子里
    for (const t of [0.5, 0.75, 1]) { const g = this.world.floor(look[0] + (ex - look[0]) * t, look[2] + (ez - look[2]) * t, look[1] + 1) + 0.42; ey = Math.max(ey, look[1] + (g - look[1]) / t); }
    this.puppet.inst.visible = Math.hypot(ex - look[0], ey - look[1], ez - look[2]) > this.puppet.radius + 0.3;
    this.lift += (ey - this.lift) * (Math.abs(ey - this.lift) > 3 ? 1 : 1 - Math.exp(-dt * 12));
    return { eye: [ex, Math.max(this.lift, this.world.floor(ex, ez, look[1] + 1) + 0.25), ez], look, fov: 54 + clamp(this.v - 4, 0, 4) * 1.2, stiff: 16 };
  }
}
