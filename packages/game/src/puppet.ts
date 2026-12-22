// 玩偶怎么动：没有动画文件，每帧按"在干什么"现算九根骨头的角度。绒布玩偶的动法——走起来左右摇摆、弹一弹，叶子和把慢半拍。
import type { Renderer, SkinnedInstance } from '@dream/engine';
import { clamp, mix, type V3 } from '@qie/park';
import type { Loaded } from './models';

export type Act = 'idle' | 'walk' | 'run' | 'jump' | 'sit' | 'cheer' | 'wave' | 'dizzy' | 'dance';
export type M4 = Float32Array;
const NAMES = ['root', 'hips', 'spine', 'head', 'stem', 'legL', 'footL', 'legR', 'footR'] as const;
type Name = (typeof NAMES)[number];

/** 位置、朝向（弧度）、大小 → 矩阵；up 给了就按它立着（过山车） */
export function pose(p: V3, yaw: number, s = 1, out: M4 = new Float32Array(16)): M4 { const c = Math.cos(yaw) * s, n = Math.sin(yaw) * s; out.set([c, 0, -n, 0, 0, s, 0, 0, n, 0, c, 0, p[0], p[1], p[2], 1]); return out; }
/** 右、上、前三个方向 → 矩阵（件的正面 +z 朝前） */
export function basis(p: V3, r: V3, u: V3, f: V3, s = 1): M4 { return Float32Array.of(-r[0] * s, -r[1] * s, -r[2] * s, 0, u[0] * s, u[1] * s, u[2] * s, 0, f[0] * s, f[1] * s, f[2] * s, 0, p[0], p[1], p[2], 1); }
export function mul(a: ArrayLike<number>, b: ArrayLike<number>, o: M4 = new Float32Array(16)): M4 {
  for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r]! * b[c * 4]! + a[4 + r]! * b[c * 4 + 1]! + a[8 + r]! * b[c * 4 + 2]! + a[12 + r]! * b[c * 4 + 3]!;
  return o;
}
export const shift = (x: number, y: number, z: number, yaw = 0, pitch = 0, roll = 0): M4 => {
  const [cy, sy, cx, sx, cz, sz] = [Math.cos(yaw), Math.sin(yaw), Math.cos(pitch), Math.sin(pitch), Math.cos(roll), Math.sin(roll)];
  return Float32Array.of(cy * cz + sy * sx * sz, cx * sz, -sy * cz + cy * sx * sz, 0, -cy * sz + sy * sx * cz, cx * cz, sy * sz + cy * sx * cz, 0, sy * cx, -sx, cy * cx, 0, x, y, z, 1);
};
export const apply = (m: ArrayLike<number>, p: readonly number[]): V3 => [0, 1, 2].map((i) => m[i]! * p[0]! + m[4 + i]! * p[1]! + m[8 + i]! * p[2]! + m[12 + i]!) as V3;

/** 大中小三只茄子：走路时多大、坐进设施时多大、帽子放大几倍 */
export const TRIO = {
  eggplant: { name: '小茄子', note: '挂件款，有两条灯芯绒小短腿', walk: 0.92, sit: 1, hat: 0.86 },
  eggplant_m: { name: '中茄子', note: '经典款，没有腿，一蹦一蹦地走', walk: 1.15, sit: 0.95, hat: 0.95 },
  eggplant_l: { name: '大茄子', note: '大号，圆滚滚的，像不倒翁一样摇着走', walk: 1.6, sit: 0.88, hat: 1.08 },
} as const;
export type Kin = keyof typeof TRIO;
export const isKin = (s: unknown): s is Kin => typeof s === 'string' && Object.hasOwn(TRIO, s);

export class Puppet {
  readonly inst: SkinnedInstance;
  hat: { inst: ReturnType<Renderer['addStatic']>; } | null = null;
  act: Act = 'idle';
  /** 走路的步子（弧度，按走过的路算，脚不打滑） */
  phase = Math.random() * 6;
  time = Math.random() * 20;
  scale = 1;
  private readonly palette = new Float32Array(16 * 9);
  private readonly rest: V3[];
  private readonly parent: number[];
  private readonly order: number[];
  /** 现在的角度，往目标值靠：换动作不跳 */
  private readonly cur = new Float32Array(9 * 3 + 4);
  private readonly want = new Float32Array(9 * 3 + 4);
  private sway = 0; private swayV = 0; private lastTilt = 0;
  private readonly world: M4[] = NAMES.map(() => new Float32Array(16));
  readonly root: M4 = new Float32Array(16);
  /** 占多宽、多高（米） */
  get radius(): number { const { min, max } = this.model.meta; return ((max[0] - min[0] + max[2] - min[2]) / 4) * 0.94 * this.scale; }
  get tall(): number { return this.model.meta.max[1] * this.scale; }
  private readonly legs: number;
  /** 没有腿：蹦着走，坐下时底就贴着座位 */
  readonly legless: boolean;
  private readonly hatK: number;
  /** 戴着把茄子把整个罩住的高帽子：把收短，不从帽子里戳出来 */
  private tuck = 1;
  constructor(private readonly r: Renderer, readonly model: Loaded, o: { shadow?: boolean } = {}) {
    this.inst = r.addSkinned(model.mesh, { castShadow: o.shadow ?? true, rim: false });
    const j = model.data.skeleton!.joints;
    this.order = NAMES.map((n) => j.findIndex((q) => q.name === n));
    this.parent = this.order.map((k) => (j[k]!.parent < 0 ? -1 : this.order.indexOf(j[k]!.parent)));
    this.rest = this.order.map((k) => [...j[k]!.rest.t] as V3);
    const id = model.id.split('/')[1]!;
    this.legless = /^eggplant_/.test(id); this.hatK = isKin(id) ? TRIO[id].hat : 1;
    this.legs = Math.max(0.12, this.rest[1]![1] + (this.rest[5]![1] ?? 0));
  }
  private set(n: Name, pitch: number, yaw = 0, roll = 0): void { const i = NAMES.indexOf(n) * 3; this.want[i] = pitch; this.want[i + 1] = yaw; this.want[i + 2] = roll; }
  /** m = 站的地方（坐着时 = 屁股坐的点）；speed 米/秒；look = 头往哪边转 */
  update(dt: number, m: ArrayLike<number>, o: { speed?: number; look?: number; lean?: number; tilt?: number } = {}): void {
    this.time += dt;
    const { act, time: t, want: w } = this, v = o.speed ?? 0, legs = this.legs * this.scale;
    w.fill(0);
    let lift = 0, squash = 1, quick = 12;
    const breath = Math.sin(t * 2.1);
    this.set('head', 0, (o.look ?? 0) * 0.8, 0); this.set('spine', (o.lean ?? 0) * 0.3, (o.look ?? 0) * 0.2, 0);
    if (this.legless && (act === 'walk' || act === 'run')) {
      // 一步一蹦：腾空时拉长，落地压扁，左一下右一下地歪；越大越稳
      const run = act === 'run', big = Math.max(1, (this.scale * this.model.meta.max[1]!) / 1.5); this.phase += (v * dt * Math.PI) / ((run ? 1.25 : 0.72) * Math.sqrt(big));
      const s = Math.abs(Math.sin(this.phase)), side = Math.cos(this.phase), k = 1 / Math.sqrt(big);
      lift = (s * (run ? 0.2 : 0.085)) / k / this.scale; squash = 0.93 + s * (run ? 0.15 : 0.1);
      this.set('hips', run ? 0.16 : 0.05, side * 0.1, side * (run ? 0.09 : 0.13)); this.set('spine', 0, 0, -side * 0.05); this.set('head', run ? -0.08 : 0, (o.look ?? 0) * 0.6, -side * 0.07); quick = 26;
    } else if (act === 'walk' || act === 'run') {
      const run = act === 'run', stride = run ? 1.15 : 0.95;
      this.phase += (v * dt) / (Math.max(0.2, legs) * stride * 0.62);
      const s = Math.sin(this.phase), c = Math.cos(this.phase), a = run ? 0.95 : 0.68;
      this.set('legL', -s * a); this.set('legR', s * a);
      this.set('footL', Math.max(0, -c) * 0.5 * (run ? 1.2 : 1)); this.set('footR', Math.max(0, c) * 0.5 * (run ? 1.2 : 1));
      this.set('hips', run ? 0.13 : 0.04, s * 0.1, c * (run ? 0.075 : 0.105));
      this.set('head', run ? -0.05 : 0, -s * 0.06 + (o.look ?? 0) * 0.6, -c * 0.05);
      lift = Math.abs(c) * (run ? 0.09 : 0.035); squash = 1 + (Math.abs(c) - 0.5) * (run ? 0.05 : 0.025); quick = 24;
    } else if (act === 'jump') { this.set('legL', -0.6); this.set('legR', 0.35); this.set('hips', -0.06); squash = 1.05; quick = 20; }
    else if (act === 'sit') { this.set('legL', -1.45); this.set('legR', -1.45); this.set('hips', (o.lean ?? 0) * 0.5, 0, (o.tilt ?? 0)); this.set('head', 0, o.look ?? 0, (o.tilt ?? 0) * 0.5); squash = 1 + breath * 0.006; }
    else if (act === 'cheer') { const b = Math.abs(Math.sin(t * 7)); lift = b * 0.22; squash = 0.96 + b * 0.09; this.set('hips', 0, 0, Math.sin(t * 7) * 0.12); this.set('legL', -0.2 * b); this.set('legR', 0.2 * b); this.set('head', -0.15 * b); quick = 24; }
    else if (act === 'wave') { this.set('hips', 0, 0, Math.sin(t * 5) * 0.14); this.set('head', 0, 0, Math.sin(t * 5 + 0.6) * 0.16); squash = 1 + Math.sin(t * 10) * 0.015; }
    else if (act === 'dizzy') { this.set('hips', Math.cos(t * 3) * 0.16, 0, Math.sin(t * 3) * 0.2); this.set('head', Math.cos(t * 3 + 1) * 0.2, 0, Math.sin(t * 3 + 1) * 0.24); this.phase += v * dt * 2; this.set('legL', Math.sin(this.phase) * 0.5); this.set('legR', -Math.sin(this.phase) * 0.5); }
    else if (act === 'dance') { const b = Math.sin(t * 6.2); this.set('hips', 0, b * 0.35, Math.sin(t * 3.1) * 0.13); this.set('head', 0, -b * 0.3, -Math.sin(t * 3.1) * 0.13); this.set('legL', -Math.max(0, b) * 0.5); this.set('legR', -Math.max(0, -b) * 0.5); lift = Math.abs(b) * 0.05; squash = 1 + Math.abs(b) * 0.03; quick = 20; }
    else { squash = 1 + breath * 0.008; const g = Math.sin(t * 0.37) * Math.sin(t * 0.91); this.set('hips', 0, 0, Math.sin(t * 0.8) * 0.018); if (!o.look) this.set('head', Math.max(0, Math.sin(t * 0.23)) * 0.05, g * 0.35, Math.sin(t * 0.6) * 0.04); }
    w[27] = lift; w[28] = squash;
    const k = 1 - Math.exp(-dt * quick), { cur } = this;
    for (let i = 0; i < 29; i++) cur[i] = mix(cur[i]!, w[i]!, cur[28] ? k : 1);
    // 把和叶子：跟着身子的摆动甩，弹簧
    const tilt = cur[5]! + cur[11]! + (act === 'jump' ? 0.2 : 0);
    this.swayV += (-(this.sway) * 90 - this.swayV * 7 - (tilt - this.lastTilt) / Math.max(dt, 1e-3) * 5) * Math.min(dt, 0.03);
    this.sway = clamp(this.sway + this.swayV * Math.min(dt, 0.03), -0.5, 0.5); this.lastTilt = tilt;
    cur[14] = this.sway; cur[12] = Math.sin(t * 1.7) * 0.03 + (v > 4 ? -0.16 : 0);
    const s = this.scale, sq = cur[28]!, seat = act === 'sit' && !this.legless ? this.legs * 0.86 : 0; // 坐下：屁股落在挂点上
    const root = mul(m, Float32Array.of(s / Math.sqrt(sq), 0, 0, 0, 0, s * sq, 0, 0, 0, 0, s / Math.sqrt(sq), 0, 0, (cur[27]! - seat) * s, 0, 1), this.root);
    this.inst.setMatrix(root);
    for (let i = 0; i < 9; i++) {
      const q = this.rest[i]!, l = shift(q[0], q[1], q[2], cur[i * 3 + 1]!, cur[i * 3]!, cur[i * 3 + 2]!), p = this.parent[i]!;
      if (i === 4 && this.tuck < 1) for (let q = 0; q < 12; q++) l[q]! *= this.tuck;
      this.world[i]!.set(p < 0 ? l : mul(this.world[p]!, l));
      let a: V3 = [0, 0, 0];
      for (let n = i; n >= 0; n = this.parent[n]!) { const b = this.rest[n]!; a = [a[0] + b[0], a[1] + b[1], a[2] + b[2]]; }
      this.palette.set(mul(this.world[i]!, Float32Array.of(1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, -a[0], -a[1], -a[2], 1)), this.order[i]! * 16);
    }
    this.inst.setPalette(this.palette);
    if (this.hat) this.hat.inst.setMatrix(this.hatK === 1 ? this.socket('hat') : mul(this.socket('hat'), Float32Array.of(this.hatK, 0, 0, 0, 0, this.hatK, 0, 0, 0, 0, this.hatK, 0, 0, 0, 0, 1)));
  }
  /** 挂点跟着头走 */
  socket(name: string, bone: Name = 'head'): M4 {
    const p = this.model.meta.sockets?.[name]?.p ?? [0, 1.2, 0];
    let i = NAMES.indexOf(bone), a: V3 = [0, 0, 0];
    const w = this.world[i]!;
    for (; i >= 0; i = this.parent[i]!) { const b = this.rest[i]!; a = [a[0] + b[0], a[1] + b[1], a[2] + b[2]]; }
    return mul(this.root, mul(w, shift(p[0] - a[0], p[1] - a[1], p[2] - a[2])));
  }
  wear(hat: Loaded | null): void {
    if (this.hat) this.r.removeInstance(this.hat.inst);
    this.hat = hat ? { inst: this.r.addStatic(hat.mesh) } : null; this.tuck = this.legless && hat && /party|chef|wizard/.test(hat.id) ? 0.45 : 1;
  }
  dispose(): void { this.wear(null); this.r.removeInstance(this.inst); }
}
