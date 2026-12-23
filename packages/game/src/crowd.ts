// 园里的客人：沿着路逛，偶尔停下来看、挥手、跳舞；坐在设施上的也从这里要。远的隔几帧动一次，再远的不画。
import type { Renderer } from '@dream/engine';
import { HUB, PATHS, clamp, railGap, rng, wrap, type Pt, type Soft, type V3, type World } from '@qie/park';
import type { Models } from './models';
import { Puppet, pose } from './puppet';

export const CAST = ['tomato', 'corn', 'avocado', 'carrot', 'mushroom', 'pea', 'radish', 'pumpkin', 'croissant', 'onion', 'broccoli', 'chili'] as const;
export const HATS = ['hat_straw', 'hat_party', 'hat_crown', 'hat_captain', 'hat_chef', 'hat_flower', 'hat_wizard', 'hat_beret', 'hat_pilot', 'hat_cloud'] as const;
interface Walker { doll: Puppet; line: number; s: number; dir: 1 | -1; off: number; speed: number; p: V3; yaw: number; rest: number; mood: 'idle' | 'wave' | 'dance' | 'cheer'; skip: number; soft: Soft; /** 被挡住多久了 */ stuck: number; balloon: ReturnType<Renderer['addStatic']> | null }
interface Lane { pts: readonly Pt[]; L: number[]; len: number; w: number }

export class Crowd {
  readonly walkers: Walker[] = [];
  private readonly lanes: Lane[];
  private readonly rnd = rng(9);
  private n = 0;
  greet: ((p: V3) => void) | null = null;
  constructor(private readonly r: Renderer, private readonly models: Models, private readonly world: World, /** 客人画到多远（米） */ private readonly reach = 150) {
    const ringLane = (q: number): Pt[] => Array.from({ length: 49 }, (_, i) => [HUB.x + q * Math.sin((i / 48) * Math.PI * 2), HUB.z + q * Math.cos((i / 48) * Math.PI * 2)] as const);
    const lines: { pts: readonly Pt[]; w: number }[] = [...PATHS.map((p) => ({ pts: p.line, w: p.w })), { pts: ringLane(15), w: 6 }, { pts: ringLane(18.5), w: 5 }, { pts: [[0, 24], [0, -14]], w: 7 }];
    this.lanes = lines.map(({ pts, w }) => { const L = [0]; for (let i = 1; i < pts.length; i++) L.push(L[i - 1]! + Math.hypot(pts[i]![0] - pts[i - 1]![0], pts[i]![1] - pts[i - 1]![1])); return { pts, L, len: L.at(-1)!, w }; });
  }
  private on(l: Lane, s: number, off: number): { x: number; z: number; yaw: number } {
    let i = 1;
    while (i < l.L.length - 1 && l.L[i]! < s) i++;
    const a = l.pts[i - 1]!, b = l.pts[i]!, d = l.L[i]! - l.L[i - 1]! || 1, t = clamp((s - l.L[i - 1]!) / d), dx = (b[0] - a[0]) / d, dz = (b[1] - a[1]) / d;
    return { x: a[0] + (b[0] - a[0]) * t - dz * off, z: a[1] + (b[1] - a[1]) * t + dx * off, yaw: Math.atan2(dx, dz) };
  }
  /** 离这一点最近的路（不算 not） */
  private hop(x: number, z: number, not: number): { line: number; s: number } | null {
    const got: { line: number; s: number }[] = [];
    this.lanes.forEach((l, k) => { if (k === not) return; let best = 1e9, s = 0; l.pts.forEach((q, i) => { const d = Math.hypot(q[0] - x, q[1] - z); if (d < best) { best = d; s = l.L[i]!; } }); if (best < 9 + l.w / 2) got.push({ line: k, s }); });
    return got.length ? got[Math.floor(this.rnd() * got.length)]! : null;
  }
  async doll(kind?: string, shadow = true): Promise<Puppet> {
    const d = new Puppet(this.r, await this.models.load(`cast/${kind ?? CAST[Math.floor(this.rnd() * CAST.length)]!}`), { shadow });
    d.scale = 0.9 + this.rnd() * 0.24;
    return d;
  }
  async dress(d: Puppet, odds = 0.3): Promise<void> { if (this.rnd() < odds) { const tall = /corn|radish/.test(d.model.id), h = `hats/${HATS.filter((n) => !tall || !/party|chef|wizard/.test(n))[Math.floor(this.rnd() * (tall ? 7 : 10))]!}`; // 玉米须、萝卜叶会从高帽子里戳出来
    if (this.models.has(h)) d.wear(await this.models.load(h)); } }
  async fill(count: number): Promise<void> {
    const weight = this.lanes.map((l, i) => l.len * (i === 0 ? 2.6 : i >= PATHS.length ? 2.4 : i > 10 ? 0.7 : 1)), sum = weight.reduce((a, b) => a + b, 0);
    const balloon = this.models.has('street/balloon') ? await this.models.load('street/balloon') : null;
    for (let i = 0; i < count; i++) {
      let k = this.rnd() * sum, line = 0;
      while (k > weight[line]! && line < weight.length - 1) k -= weight[line++]!;
      const l = this.lanes[line]!, doll = await this.doll(CAST[i % CAST.length]);
      await this.dress(doll);
      this.walkers.push({ doll, line, s: this.rnd() * l.len, dir: this.rnd() < 0.5 ? 1 : -1, off: (this.rnd() - 0.5) * Math.max(1, l.w - 3.6), speed: 0.85 + this.rnd() * 0.7, p: [0, 0, 0], yaw: 0, rest: this.rnd() < 0.3 ? this.rnd() * 9 : 0, mood: 'idle', skip: i, stuck: 0, soft: { x: 0, y: -99, z: 0, r: doll.radius }, balloon: balloon && this.rnd() < 0.16 ? this.r.addStatic(balloon.mesh) : null });
    }
  }
  get softs(): Soft[] { return this.walkers.map((w) => w.soft); }
  /** wide = 主角多宽 */
  update(dt: number, eye: V3, player: V3, wide = 0.3): void {
    this.n++;
    const { world } = this;
    for (const w of this.walkers) {
      const l = this.lanes[w.line]!, first = w.p[1] === 0;
      const far = Math.hypot(w.p[0] - eye[0], w.p[2] - eye[2]), every = first ? 1 : far < 28 ? 1 : far < 60 ? 2 : far < 110 ? 4 : 12;
      if ((this.n + w.skip) % every) continue;
      const h = dt * every, near = Math.hypot(w.p[0] - player[0], w.p[2] - player[2]);
      let speed = w.speed;
      if (w.rest > 0) { w.rest -= h; speed = 0; }
      else if (this.rnd() < h * 0.03) { w.rest = 2.5 + this.rnd() * 7; w.mood = (['idle', 'idle', 'wave', 'dance', 'cheer'] as const)[Math.floor(this.rnd() * 5)]!; }
      if (near < 0.9 + wide) speed = 0; // 别往主角身上撞
      // 小火车来了：在道口外面等，已经站在轨道上的快走两步
      if (far < 60 && world.movers.some((b) => Math.hypot(b.x - w.p[0], b.z - w.p[2]) < 9)) { const g = railGap(w.p[0], w.p[2]); if (g < 1.7) speed = 2.2; else if (g < 3.4) speed = 0; }
      if (w.stuck > 1.2) { w.stuck = 0; w.off = (this.rnd() - 0.5) * Math.max(1, l.w - 3.6); if (this.rnd() < 0.4) w.dir = -w.dir as 1 | -1; }
      if (w.stuck < 0.3) w.s += w.dir * speed * h;
      if (w.s < 0 || w.s > l.len) { const at = this.on(l, clamp(w.s, 0, l.len), 0), to = this.hop(at.x, at.z, w.line); if (to) { w.line = to.line; w.s = clamp(to.s, 0.1, this.lanes[to.line]!.len - 0.1); w.dir = w.s < 1 ? 1 : w.s > this.lanes[to.line]!.len - 1 ? -1 : this.rnd() < 0.5 ? 1 : -1; w.off = (this.rnd() - 0.5) * Math.max(1, this.lanes[to.line]!.w - 3.6); } else { w.dir = -w.dir as 1 | -1; w.s = clamp(w.s, 0, l.len); } }
      const q = this.on(this.lanes[w.line]!, w.s, w.off), step = first ? 1 : 1 - Math.exp(-h * 3);
      // 换路时不跳：人朝着路上的目标点走过去
      const dx = q.x - w.p[0], dz = q.z - w.p[2], d = Math.hypot(dx, dz), go = first ? d : Math.min(d, Math.max(speed, d > 1 ? w.speed : 0) * 1.25 * h);
      let mx = d > 1e-3 ? (dx / d) * go : 0, mz = d > 1e-3 ? (dz / d) * go : 0; const ox = w.p[0], oz = w.p[2], r = w.soft.r;
      if (first) { w.p[0] += mx; w.p[2] += mz; mx = mz = 0; }
      if (far < 60 || first) {
        // 挨着别人了就让开一点；主角挤过来也让
        for (const q of world.people) { if (q === w.soft) continue; const ax = w.p[0] - q.x, az = w.p[2] - q.z, a = Math.hypot(ax, az), k = r + q.r + 0.05 - a; if (k > 0 && Math.abs(q.y - w.p[1]) < 1.2) { const e = Math.min(k * 0.5, 1.4 * h) / (a || 1); mx += (a ? ax : 1) * e; mz += az * e; } }
        { const ax = w.p[0] - player[0], az = w.p[2] - player[2], k = r + wide + 0.05 - near; if (k > 0 && Math.abs(player[1] - w.p[1]) < 1.2) { const e = Math.min(k, 1.6 * h) / (near || 1); mx += ax * e; mz += az * e; } }
        w.p[1] ||= world.floor(w.p[0], w.p[2], 99); [w.p[0], w.p[2]] = world.move(w.p, mx, mz, r, 1.25);
      } else { w.p[0] += mx; w.p[2] += mz; }
      const v = first ? 0 : Math.min(go, Math.hypot(w.p[0] - ox, w.p[2] - oz)) / h;
      w.stuck = !first && speed > 0 && v < speed * 0.35 ? w.stuck + h : Math.max(0, w.stuck - h * 2);
      if (v > 0.2) w.yaw += wrap(Math.atan2(dx, dz) - w.yaw) * Math.min(1, h * 7); else if (near < 4) w.yaw += wrap(Math.atan2(player[0] - w.p[0], player[2] - w.p[2]) - w.yaw) * Math.min(1, h * 4);
      if (first) w.yaw = q.yaw + (w.dir < 0 ? Math.PI : 0);
      const y = this.world.floor(w.p[0], w.p[2], first ? 99 : w.p[1] + 0.3);
      w.p[1] += (y - w.p[1]) * (first ? 1 : Math.max(step, Math.min(1, h * 9)));
      Object.assign(w.soft, { x: w.p[0], y: w.p[1], z: w.p[2] });
      const close = Math.hypot(far, eye[1] - w.p[1] - 0.6) < r + 0.35; // 镜头贴到脸上了：先不画
      w.doll.inst.visible = far < this.reach && !close; if (w.doll.hat) w.doll.hat.inst.visible = far < this.reach * 0.6 && !close; if (w.balloon) w.balloon.visible = far < this.reach;
      if (far > this.reach) continue;
      w.doll.act = v > 0.2 ? 'walk' : near < 3 ? 'wave' : w.mood;
      w.doll.update(h, pose(w.p, w.yaw), { speed: v });
      if (w.balloon) w.balloon.setMatrix(pose([w.p[0] + Math.sin(w.doll.time) * 0.06, w.p[1] + 0.9, w.p[2] + Math.cos(w.doll.time * 0.8) * 0.06], w.yaw));
    }
  }
  near(p: V3, r: number): number { let n = 0; for (const w of this.walkers) if (Math.hypot(w.p[0] - p[0], w.p[2] - p[2]) < r) n++; return n; }
}
