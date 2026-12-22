// 烘走路用的障碍：把每件摆着的模型在身子高度里的三角面投到地上，占住的格子、和走不进去的空隙，合成几块盒子（圆的就是圆柱）。
//   pnpm solids     写 packages/game/src/world/solids.json。加了模型、改了模型之后跑一次，再用 tools/shots/clip.mjs 验
import { readFileSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { decodeModel } from '@dream/format';
import { BOOTHS, ITEMS, RIDES } from '../packages/park/src/index';

const root = resolve(import.meta.dirname, '..'), dir = join(root, 'apps', 'web', 'public', 'models');
const index = JSON.parse(readFileSync(join(dir, 'index.json'), 'utf8')) as Record<string, { max: number[] }>;
const ids = [...new Set([...ITEMS, ...Object.values(RIDES), ...Object.values(BOOTHS)].map((i) => i.id).concat('rides/crystal_gate', 'arch/pier_rail', 'arch/railway_station'))].filter((id) => id in index && !/bridge|windmill_sails/.test(id)).sort();
const LOW = 1.3, HIGH = 2.45, BODY = 0.27; // 小的、中的身高以内；大茄子头顶；身子多粗
/** 站在多高的台面上碰它（站台） */
const FLOOR: Record<string, number> = { 'arch/railway_station': 0.55 };
type Shape = number[]; // [x, z, 半宽, 半深] 或 [x, z, 半径]

/** 占住的格子 → 几块形状 */
function shapes(solid: Uint8Array, W: number, H: number, x0: number, z0: number, S: number): Shape[] {
  const out: Shape[] = [], left = Uint8Array.from(solid), seen = new Uint8Array(W * H);
  for (let k = 0; k < W * H; k++) {
    if (!solid[k] || seen[k]) continue;
    const comp = [k]; seen[k] = 1; let i0 = W, i1 = 0, j0 = H, j1 = 0;
    for (let q = 0; q < comp.length; q++) { const i = comp[q]! % W, j = (comp[q]! / W) | 0; i0 = Math.min(i0, i); i1 = Math.max(i1, i); j0 = Math.min(j0, j); j1 = Math.max(j1, j); for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) { const u = i + a, v = j + b, n = v * W + u; if (u >= 0 && v >= 0 && u < W && v < H && solid[n] && !seen[n]) { seen[n] = 1; comp.push(n); } } }
    // 近圆的一块：用圆柱，贴着走不磕磕绊绊
    const cx = (i0 + i1 + 1) / 2, cz = (j0 + j1 + 1) / 2, w = i1 - i0 + 1, d = j1 - j0 + 1, r = (w + d) / 4;
    if (Math.abs(w - d) <= Math.max(1, r * 0.2)) {
      const inside = comp.filter((n) => Math.hypot((n % W) + 0.5 - cx, ((n / W) | 0) + 0.5 - cz) <= r + 0.35).length;
      if (inside === comp.length && comp.length > Math.PI * r * r * 0.8) { out.push([x0 + cx * S, z0 + cz * S, r * S]); for (const n of comp) left[n] = 0; }
    }
  }
  // 其余的：每次挑最大的长方形
  for (;;) {
    let best = 0, at = [0, 0, 0, 0]; const run = new Int32Array(W);
    for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
      run[i] = left[j * W + i] ? run[i]! + 1 : 0; let h = run[i]!;
      for (let k = i; k >= 0 && h > 0; k--) { h = Math.min(h, run[k]!); const a = h * (i - k + 1); if (a > best) { best = a; at = [k, j - h + 1, i, j]; } }
    }
    if (!best) break;
    const [a, b, c, d] = at as [number, number, number, number];
    for (let j = b; j <= d; j++) for (let i = a; i <= c; i++) left[j * W + i] = 0;
    out.push([x0 + ((a + c + 1) / 2) * S, z0 + ((b + d + 1) / 2) * S, ((c - a + 1) / 2) * S, ((d - b + 1) / 2) * S]);
  }
  return out.map((q) => q.map((v) => Math.round(v * 100) / 100));
}

const all: Record<string, { low: Shape[]; high: Shape[] }> = {};
for (const id of ids) {
  const m = decodeModel(new Uint8Array(readFileSync(join(dir, `${id}.wxm`)))), base = FLOOR[id] ?? 0, rocky = /crystal_\d|rock/.test(id); // 石头摆在坡上，低处也要挡
  const pts: number[] = []; let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9;
  for (const { positions: P, indices: I } of m.meshes) for (let t = 0; t < I.length; t += 3) {
    const [a, b, c] = [I[t]! * 3, I[t + 1]! * 3, I[t + 2]! * 3], ys = [P[a + 1]!, P[b + 1]!, P[c + 1]!];
    if (Math.max(...ys) < base - 1 || Math.min(...ys) > base + HIGH) continue;
    const len = (p: number, q: number): number => Math.hypot(P[p]! - P[q]!, P[p + 1]! - P[q + 1]!, P[p + 2]! - P[q + 2]!), n = Math.max(1, Math.ceil(Math.max(len(a, b), len(b, c), len(a, c)) / 0.07));
    for (let u = 0; u <= n; u++) for (let v = 0; v <= n - u; v++) {
      const y = P[a + 1]! + ((P[b + 1]! - P[a + 1]!) * u + (P[c + 1]! - P[a + 1]!) * v) / n - base;
      if (y < (rocky ? -0.4 : 0.22) || y > HIGH) continue;
      const x = P[a]! + ((P[b]! - P[a]!) * u + (P[c]! - P[a]!) * v) / n, z = P[a + 2]! + ((P[b + 2]! - P[a + 2]!) * u + (P[c + 2]! - P[a + 2]!) * v) / n;
      pts.push(x, y, z); x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z);
    }
  }
  if (!pts.length) { all[id] = { low: [], high: [] }; continue; }
  const S = Math.max(x1 - x0, z1 - z0) < 3.5 ? 0.1 : 0.2, pad = 3, W = Math.ceil((x1 - x0) / S) + pad * 2, H = Math.ceil((z1 - z0) / S) + pad * 2;
  x0 = (x0 + x1) / 2 - (W * S) / 2; z0 = (z0 + z1) / 2 - (H * S) / 2;
  const low = new Uint8Array(W * H), high = new Uint8Array(W * H);
  for (let k = 0; k < pts.length; k += 3) { const n = Math.floor((pts[k + 2]! - z0) / S) * W + Math.floor((pts[k]! - x0) / S); if (pts[k + 1]! < LOW || rocky) low[n] = 1; else high[n] = 1; }
  // 身子站得下、又能从外面走到的格子，身子盖到的都算空；剩下的全填实
  const q = Math.ceil(BODY / S), disc: [number, number][] = []; for (let j = -q; j <= q; j++) for (let i = -q; i <= q; i++) if (Math.hypot(i, j) * S <= BODY) disc.push([i, j]);
  const fits = (i: number, j: number): boolean => disc.every(([a, b]) => { const u = i + a, v = j + b; return u < 0 || v < 0 || u >= W || v >= H || !low[v * W + u]; });
  const go = new Uint8Array(W * H), todo: number[] = [];
  for (let i = 0; i < W; i++) for (const j of [0, H - 1]) todo.push(j * W + i); for (let j = 0; j < H; j++) for (const i of [0, W - 1]) todo.push(j * W + i);
  while (todo.length) { const k = todo.pop()!; if (go[k]) continue; const i = k % W, j = (k / W) | 0; if (!fits(i, j)) continue; go[k] = 1; if (i) todo.push(k - 1); if (i < W - 1) todo.push(k + 1); if (j) todo.push(k - W); if (j < H - 1) todo.push(k + W); }
  const open = new Uint8Array(W * H); for (let k = 0; k < W * H; k++) if (go[k]) for (const [a, b] of disc) { const u = (k % W) + a, v = ((k / W) | 0) + b; if (u >= 0 && v >= 0 && u < W && v < H) open[v * W + u] = 1; }
  for (let k = 0; k < W * H; k++) { if (!open[k]) low[k] = 1; if (low[k]) high[k] = 0; }
  // 细碎的尖角（够不着身子的）不要，盒子少一点
  all[id] = { low: shapes(low, W, H, x0, z0, S).filter((s) => s.length === 3 || s[2]! * s[3]! > 0.0051), high: shapes(high, W, H, x0, z0, S).filter((s) => s.length === 3 || s[2]! * s[3]! > (S < 0.15 ? 0.0045 : 0.0101)) };
}
const out = join(root, 'packages', 'game', 'src', 'world', 'solids.json');
writeFileSync(out, `{\n${Object.entries(all).map(([k, v]) => `${JSON.stringify(k)}: ${JSON.stringify(v)}`).join(',\n')}\n}\n`);
console.log(`${ids.length} 件，${Object.values(all).reduce((s, v) => s + v.low.length + v.high.length, 0)} 块；最多的：${Object.entries(all).sort((a, b) => b[1].low.length + b[1].high.length - a[1].low.length - a[1].high.length).slice(0, 12).map(([k, v]) => `${k} ${v.low.length}+${v.high.length}`).join('，')}`);
