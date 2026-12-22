// 走路和镜头的碰撞：地面 + 台面（桥、栈桥、圆台）+ 立着的障碍（圆柱、转了方向的盒子）。纯函数，不碰画面。
import type { Ground } from './ground';
import { clamp, type V3 } from './math';

export interface Block { x: number; z: number; /** 圆柱半径；或盒子半宽、半深加朝向 */ r?: number; hw?: number; hd?: number; yaw?: number; y0: number; y1: number; /** 镜头要不要躲它（细柱子不用） */ cam?: boolean; /** 只给镜头躲，走路不管 */ walk?: boolean }
/** 会动的人：圆柱，互相挡 */
export interface Soft { x: number; y: number; z: number; r: number }
/** 台面：给位置，返回那儿的高度；不在台面上返回 null */
export interface Deck { x0: number; x1: number; z0: number; z1: number; y(x: number, z: number): number | null }
const CELL = 10, STEP = 0.62, WADE = -0.05; // 最多湿个脚

export class World {
  private readonly cells = new Map<number, Block[]>();
  readonly blocks: Block[] = [];
  readonly decks: Deck[] = [];
  /** 每帧在挪的障碍（小火车）；站着、走着的人 */
  readonly movers: Block[] = [];
  people: Soft[] = [];
  constructor(readonly ground: Ground) {}
  private key(i: number, j: number): number { return (i + 500) * 1000 + j + 500; }
  add(b: Block): Block {
    this.blocks.push(b);
    const q = (b.r ?? Math.hypot(b.hw!, b.hd!)) + 1; // 多登记一个身位：人站在隔壁格子里也要查到它
    for (let i = Math.floor((b.x - q) / CELL); i <= Math.floor((b.x + q) / CELL); i++) for (let j = Math.floor((b.z - q) / CELL); j <= Math.floor((b.z + q) / CELL); j++) { const k = this.key(i, j), l = this.cells.get(k); if (l) l.push(b); else this.cells.set(k, [b]); }
    return b;
  }
  /** 脚下有多高：站得上去的台面里最高的那个，没有就是地面 */
  floor(x: number, z: number, y: number): number {
    let h = this.ground.at(x, z);
    for (const d of this.decks) if (x >= d.x0 && x <= d.x1 && z >= d.z0 && z <= d.z1) { const v = d.y(x, z); if (v !== null && v <= y + STEP && v > h) h = v; }
    return h;
  }
  /** 从 p 挪 (dx, dz)：挡住的方向滑开。返回新的 x、z */
  move(p: V3, dx: number, dz: number, r = 0.32, tall = 1.2, people: readonly Soft[] = []): [number, number] {
    let x = p[0], z = p[2];
    const n = Math.max(1, Math.ceil(Math.hypot(dx, dz) / 0.25));
    for (let i = 0; i < n; i++) {
      x += dx / n; z += dz / n;
      for (const q of people) { const ex = x - q.x, ez = z - q.z, m = q.r + r, d = Math.hypot(ex, ez); if (d < m && q.y < p[1] + tall && q.y > p[1] - 1.2) { x = q.x + (d > 1e-3 ? ex / d : 1) * m; z = q.z + (d > 1e-3 ? ez / d : 0) * m; } }
      const near = this.cells.get(this.key(Math.floor(x / CELL), Math.floor(z / CELL))) ?? [];
      for (let pass = 0; pass < 2; pass++) for (const b of this.movers.length ? [...this.movers, ...near] : near) {
        if (b.walk === false || b.y1 < p[1] + 0.3 || b.y0 > p[1] + tall) continue;
        const ex = x - b.x, ez = z - b.z;
        if (b.r !== undefined) {
          const d = Math.hypot(ex, ez), m = b.r + r;
          if (d < m) { const k = m / (d || 1e-3); x = b.x + (d ? ex : 1e-3) * k; z = b.z + ez * k; }
        } else {
          const c = Math.cos(b.yaw!), s = Math.sin(b.yaw!), u = ex * c - ez * s, v = ex * s + ez * c, cu = clamp(u, -b.hw!, b.hw!), cv = clamp(v, -b.hd!, b.hd!);
          let du = u - cu, dv = v - cv;
          const d = Math.hypot(du, dv);
          if (d >= r) continue;
          let nu = u, nv = v;
          if (d > 1e-6) { nu = cu + (du / d) * r; nv = cv + (dv / d) * r; }
          else if (b.hw! - Math.abs(u) < b.hd! - Math.abs(v)) nu = (Math.sign(u) || 1) * (b.hw! + r);
          else nv = (Math.sign(v) || 1) * (b.hd! + r);
          du = nu; dv = nv;
          x = b.x + du * c + dv * s; z = b.z - du * s + dv * c;
        }
      }
      // 往水里走、坡太陡：不让过去（已经在水里的可以往岸上走）
      const f = this.floor(x, z, p[1]);
      if ((f < WADE && f < this.floor(x - dx / n, z - dz / n, p[1])) || (f - p[1] > STEP && f - this.floor(x - dx / n, z - dz / n, p[1]) > 0.5)) { x -= dx / n; z -= dz / n; }
    }
    return [x, z];
  }
  /** 从 a 看向 b 被挡住没有：返回能走到的比例 0..1（镜头往回收用） */
  reach(a: V3, b: V3, pad = 0.25): number {
    const d: V3 = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], L = Math.hypot(...d);
    let best = 1;
    const seen = new Set<Block>();
    for (let i = 0; i <= Math.ceil(L / CELL) * 2; i++) {
      const t = i / (Math.ceil(L / CELL) * 2 || 1);
      for (const q of this.cells.get(this.key(Math.floor((a[0] + d[0] * t) / CELL), Math.floor((a[2] + d[2] * t) / CELL))) ?? []) if (q.cam !== false) seen.add(q);
    }
    for (const q of seen) {
      let t0 = 0, t1 = best;
      const clip = (o: number, v: number, lo: number, hi: number): void => { if (Math.abs(v) < 1e-9) { if (o < lo || o > hi) t1 = -1; return; } let p = (lo - o) / v, s = (hi - o) / v; if (p > s) [p, s] = [s, p]; t0 = Math.max(t0, p); t1 = Math.min(t1, s); };
      clip(a[1], d[1], q.y0 - pad, q.y1 + pad);
      if (q.r !== undefined) {
        const ox = a[0] - q.x, oz = a[2] - q.z, A = d[0] ** 2 + d[2] ** 2 || 1e-9, B = ox * d[0] + oz * d[2], C = ox * ox + oz * oz - (q.r + pad) ** 2, D = B * B - A * C;
        if (D < 0) continue;
        t0 = Math.max(t0, (-B - Math.sqrt(D)) / A); t1 = Math.min(t1, (-B + Math.sqrt(D)) / A);
      } else {
        const c = Math.cos(q.yaw!), s = Math.sin(q.yaw!), ox = a[0] - q.x, oz = a[2] - q.z;
        clip(ox * c - oz * s, d[0] * c - d[2] * s, -q.hw! - pad, q.hw! + pad);
        clip(ox * s + oz * c, d[0] * s + d[2] * c, -q.hd! - pad, q.hd! + pad);
      }
      if (t0 <= t1 && t0 > 0) best = Math.min(best, t0);
    }
    // 地面：镜头别钻到地底下
    for (let t = 0.15; t < best; t += 0.12) if (this.ground.at(a[0] + d[0] * t, a[2] + d[2] * t) > a[1] + d[1] * t - 0.15) { best = Math.max(0.05, t - 0.12); break; }
    return best;
  }
}
