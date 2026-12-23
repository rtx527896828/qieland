// 穿模检查：从大门口出发铺满所有走得到的地方，拿身子（一根圆柱）和摆着的模型的三角面比，列出插进去的地方；顺便看几处该到的地方到不到得了。
// node tools/shots/clip.mjs [--who eggplant_l]     缺省小茄子，另有 eggplant_m、eggplant_l
import { openPage } from './remote.mjs';
const a = process.argv.slice(2), who = a.includes('--who') ? a[a.indexOf('--who') + 1] : 'eggplant';
const { page, close } = await openPage('/?shot=1&bot=1&guests=1', { width: 480, height: 270 });
async function audit(who) {
  const g = window.__game; await g.become(who); const { radius: R, tall: T } = g.player.puppet, top = Math.max(1.05, T * 0.75);
  const { world, built, models } = g, hash = new Map(), key = (i, j) => (i + 3000) * 8000 + j + 3000;
  // 模型表面撒点：每 14 厘米一个，按 1 米一格存
  for (const { item, y } of built.items) {
    const l = await models.load(item.id), c = Math.cos(item.yaw), n = Math.sin(item.yaw), s = item.s ?? 1;
    for (const m of l.data.meshes) {
      const P = m.positions, I = m.indices, V = (k) => { const x = P[k * 3] * s, h = P[k * 3 + 1] * s, z = P[k * 3 + 2] * s; return [item.x + x * c + z * n, y + h, item.z - x * n + z * c]; };
      for (let t = 0; t < I.length; t += 3) {
        const A = V(I[t]), B = V(I[t + 1]), C = V(I[t + 2]), lo = Math.min(A[1], B[1], C[1]), hi = Math.max(A[1], B[1], C[1]), gy = world.floor(A[0], A[2], A[1]);
        if (hi < Math.min(gy, y) || lo > Math.max(gy, y) + 6) continue;
        const L = Math.max(Math.hypot(B[0] - A[0], B[1] - A[1], B[2] - A[2]), Math.hypot(C[0] - A[0], C[1] - A[1], C[2] - A[2]), Math.hypot(C[0] - B[0], C[1] - B[1], C[2] - B[2])), q = Math.max(1, Math.ceil(L / 0.14));
        for (let u = 0; u <= q; u++) for (let v = 0; v <= q - u; v++) { const p = [0, 1, 2].map((k) => A[k] + ((B[k] - A[k]) * u + (C[k] - A[k]) * v) / q), h = key(Math.floor(p[0]), Math.floor(p[2])); let b = hash.get(h); if (!b) hash.set(h, (b = [])); b.push(p[0], p[1], p[2], item); }
      }
    }
  }
  const S = 0.4, seen = new Map(), k2 = (i, j) => (i + 2000) * 4000 + j + 2000, start = [0, world.floor(0, 175, 99), 175], todo = [[0, Math.round(175 / S), start]]; seen.set(k2(0, todo[0][1]), start[1]);
  const bad = new Map(); let count = 0;
  while (todo.length) {
    const [i, j, p] = todo.pop(); count++;
    let deep = null;
    for (let u = -1; u <= 1; u++) for (let v = -1; v <= 1; v++) { const b = hash.get(key(Math.floor(p[0]) + u, Math.floor(p[2]) + v)); if (!b) continue; for (let k = 0; k < b.length; k += 4) { if (b[k + 1] < p[1] + 0.35 || b[k + 1] > p[1] + top) continue; const d = R - Math.hypot(b[k] - p[0], b[k + 2] - p[2]); if (d > 0.06 && (!deep || d > deep[0])) deep = [d, b[k + 3]]; } }
    if (deep) { const id = deep[1].id, e = bad.get(id) ?? { n: 0, d: 0, at: null, spots: new Set() }; e.n++; e.spots.add(`${deep[1].x.toFixed(0)},${deep[1].z.toFixed(0)}`); if (deep[0] > e.d) { e.d = deep[0]; e.at = [...p.map((v) => +v.toFixed(1)), +(((p[0] - deep[1].x) * Math.cos(deep[1].yaw) - (p[2] - deep[1].z) * Math.sin(deep[1].yaw)).toFixed(1)), +(((p[0] - deep[1].x) * Math.sin(deep[1].yaw) + (p[2] - deep[1].z) * Math.cos(deep[1].yaw)).toFixed(1))]; } bad.set(id, e); }
    for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const ni = i + di, nj = j + dj, h = k2(ni, nj); if (seen.has(h)) continue;
      const tx = ni * S, tz = nj * S, [x, z] = world.move(p, tx - p[0], tz - p[2], R, T);
      if (Math.hypot(x - tx, z - tz) > S * 0.45) continue;
      const y = world.floor(x, z, p[1]); if (y > p[1] + 0.62) continue;
      seen.set(h, y); todo.push([ni, nj, [x, y, z]]);
    }
  }
  const GOALS = { 广场: [0, 30], 桥中: [0, 5], 城堡前庭: [0, -56], 城堡后门: [0, -110], 北站: [0, -138], 木桥中: [-116.4, -22], 木桥南: [-116.4, -9], 豆藤: [-104, -58], 收成林: [-120, 45], 栈桥: [225, 52], 矿山: [78, -32], 甜品园: [112, 106], 椒火岛: [-193, 70], 漂流码头: [-230, 104], 蒲公英崖顶: [-164, 146], 糖霜看台: [158, 134], 月光湾: [2, -174], 公馆门口: [-37, -191], 天文台门口: [48, -200] };
  const got = Object.entries(GOALS).map(([n, [x, z]]) => { let b = null; for (let u = -4; u <= 4; u++) for (let v = -4; v <= 4; v++) { const y = seen.get(k2(Math.round(x / S) + u, Math.round(z / S) + v)); if (y !== undefined && (b === null || y > b)) b = y; } return `${n} ${b === null ? '到不了！' : b.toFixed(1)}`; });
  for (const q of g.rides) if (q.id !== 'train') { const ok = q.at.some((c) => { for (let u = -9; u <= 9; u++) for (let v = -9; v <= 9; v++) if (Math.hypot(u, v) * S < c.r - 0.3 && seen.has(k2(Math.round(c.x / S) + u, Math.round(c.z / S) + v))) return true; return false; }), e = q.exit, y = world.floor(e.x, e.z, 99), m = world.move([e.x, y, e.z], 0, 0, R, T), off = Math.hypot(m[0] - e.x, m[1] - e.z); got.push(`${q.id}${ok ? '' : ' 到不了！'}${off > 0.02 ? ` 下来卡在东西里 ${off.toFixed(2)}` : ''}`); }
  return { count, got, bad: [...bad].sort((p, q) => q[1].n - p[1].n).map(([id, e]) => `${id.padEnd(26)} ${String(e.n).padStart(5)} 处 最深 ${e.d.toFixed(2)} 件数 ${e.spots.size} 例 ${e.at.join(' ')}`) };
}
try {
  const q = await page.evaluate(`(${audit})(${JSON.stringify(who)})`);
  console.log(`${who} 走得到 ${q.count} 格\n${q.got.join('，')}\n${q.bad.join('\n') || '没有插进去的'}`);
} finally { await close(); }
process.exit(0);
