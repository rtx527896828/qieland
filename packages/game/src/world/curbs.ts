// 路缘石：沿着每条路、每块铺石场地的边摆一溜石条，路口自己断开。地面贴图的边再毛，有这一溜石头压着就利落。
import type { Renderer } from '@dream/engine';
import { HUB, PATHS, pathGap, yards, type Ground } from '@qie/park';
import type { Palette } from '../palette';

const LONG = 0.92, GAP = 0.035, W = 0.15, H = 0.13;
export function createCurbs(r: Renderer, pal: Palette, ground: Ground): void {
  const lines: [number, number][][] = [];
  for (const p of PATHS) for (const s of [-1, 1]) lines.push(p.line.map(([x, z], i) => { const a = p.line[Math.max(0, i - 1)]!, b = p.line[Math.min(p.line.length - 1, i + 1)]!, l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [x - ((b[1] - a[1]) / l) * s * (p.w / 2), z + ((b[0] - a[0]) / l) * s * (p.w / 2)]; }));
  const disc = (x: number, z: number, q: number): void => void lines.push(Array.from({ length: 97 }, (_, i) => [x + q * Math.sin((i / 96) * Math.PI * 2), z + q * Math.cos((i / 96) * Math.PI * 2)]));
  const box = (x: number, z: number, w: number, d: number): void => void lines.push([[x - w, z - d], [x + w, z - d], [x + w, z + d], [x - w, z + d], [x - w, z - d]]);
  disc(HUB.x, HUB.z, HUB.r); disc(58, 110, 14); disc(104, 121.5, 14); disc(-74, 104, 12); disc(-112, -72, 13); disc(-128, 62, 8);
  box(0, 173, 26, 13); box(0, -56, 22, 6.5); box(150, 28, 15, 14); box(98, 52, 18, 15); box(0, 118, 9, 32); box(78, -34, 16, 9); box(-100, 36, 12, 8);
  // 按 60 米一片分开建：看不见的整片不画
  const tiles = new Map<string, { P: number[]; N: number[]; I: number[] }>();
  for (const line of lines) {
    let run = 0, next = 0;
    for (let i = 0; i + 1 < line.length; i++) {
      const [ax, az] = line[i]!, [bx, bz] = line[i + 1]!, l = Math.hypot(bx - ax, bz - az);
      while (next + LONG / 2 <= run + l) {
        const t = (next + LONG / 2 - run) / (l || 1), x = ax + (bx - ax) * t, z = az + (bz - az) * t;
        next += LONG;
        if (Math.min(pathGap(x, z), yards(x, z)) < -0.12) continue;
        const y = ground.at(x, z);
        if (y < 0.6 || t < 0) continue;
        const dx = (bx - ax) / l, dz = (bz - az) / l, h = LONG / 2 - GAP / 2, k = `${Math.floor(x / 60)},${Math.floor(z / 60)}`;
        let m = tiles.get(k);
        if (!m) tiles.set(k, (m = { P: [], N: [], I: [] }));
        // 一条倒了棱的石头：截面五段（两个侧面、两条斜棱、顶），两头平
        const e = 0.035, prof: [number, number][] = [[-W, -0.25], [-W, H - e], [-W + e, H], [W - e, H], [W, H - e], [W, -0.25]];
        const y0 = ground.at(x - dx * h, z - dz * h) - y, y1 = ground.at(x + dx * h, z + dz * h) - y;
        const put = (u: number, v: number, s: number, n: [number, number, number]): void => { m!.P.push(x + dx * u - dz * s, y + v + (y0 + ((u + h) / (2 * h)) * (y1 - y0)), z + dz * u + dx * s); m!.N.push(...n); };
        for (let q = 0; q < 5; q++) {
          const [s0, v0] = prof[q]!, [s1, v1] = prof[q + 1]!, nl = Math.hypot(s1 - s0, v1 - v0), ns = -(v1 - v0) / nl, nv = (s1 - s0) / nl, n: [number, number, number] = [-dz * ns, nv, dx * ns], b = m.P.length / 3;
          put(-h, v0, s0, n); put(h, v0, s0, n); put(h, v1, s1, n); put(-h, v1, s1, n);
          m.I.push(b, b + 2, b + 1, b, b + 3, b + 2);
        }
        for (const u of [-h, h]) { const b = m.P.length / 3, f = Math.sign(u); for (const [s, v] of prof) put(u, v, s, [dx * f, 0, dz * f]); for (let q = 1; q < 5; q++) m.I.push(b, f > 0 ? b + q + 1 : b + q, f > 0 ? b + q : b + q + 1); }
      }
      run += l;
    }
  }
  for (const [k, m] of tiles) {
    const P = new Float32Array(m.P), lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    for (let i = 0; i < P.length; i++) { lo[i % 3] = Math.min(lo[i % 3]!, P[i]!); hi[i % 3] = Math.max(hi[i % 3]!, P[i]!); }
    r.addStatic(r.createMesh({ name: `curb-${k}`, positions: P, normals: new Float32Array(m.N), uvs: new Float32Array((P.length / 3) * 2), indices: new Uint32Array(m.I), submeshes: [{ material: 0, start: 0, count: m.I.length }], bounds: { min: lo as [number, number, number], max: hi as [number, number, number] } }, [pal.get('trim_cream')]), { castShadow: false });
  }
}
