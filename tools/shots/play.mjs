// 自动玩一遍：node tools/shots/play.mjs [id …]    每个项目先什么都不按、再认真玩，看结束得了没有、得什么章、镜头有没有钻到地底下
import { openPage } from './remote.mjs';
const BOTS = {
  carousel: `(s, t, c) => { c.hold = c.act = (s.v ?? 1) > 0.15 && !(window.__rest && (s.v < 0.6)); window.__rest = s.v < 0.2 ? true : s.v > 0.6 ? false : window.__rest; }`,
  ferris: `(s, t, c, g) => { const [y, p, z, q] = g.riding.aid(); c.lookX = -y * q * 0.2; c.lookY = -p * q * 0.2; c.zoom = Math.max(-1, Math.min(1, -Math.log(z || 1) * 2)); c.act = t > 3 && Math.abs(y) + Math.abs(p) < 0.01 && (Math.abs(z - 1) < 0.1 || (q > 8.9 && z > 1)); }`,
  teacups: `(s, t, c) => { c.act = s.v > 0.93; }`,
  coaster: `(s, t, c) => { c.hold = s.label === '浮起来了！'; }`,
  beanstalk: `(s, t, c, g) => { const [f, h] = g.riding.aid(); c.act = f > 0 && h < 2.2; }`,
  ship: `(s, t, c) => { c.act = Math.abs(s.v - 0.5) < 0.03; }`,
  bumper: `(s, t, c, g) => { const [hunt, a] = g.riding.aid(); c.mz = 1; c.mx = hunt ? Math.max(-1, Math.min(1, -a * 1.6)) : Math.sin(t * 1.3); c.run = true; }`,
  ring: `(s, t, c, g) => { const n = Math.floor(t * 40 + 0.5), z = n % 6, on = window.__on; if (n === 0) window.__on = window.__a = 0; if (z === 0 && !on) window.__a = g.riding.aid(); if (!window.__a) return; const [y, p, w, , k] = window.__a; if (on) { c.hold = s.v < w - 0.012; if (!c.hold) window.__on = 0; } else if (z === 1) { c.lookX = -y / 0.45; c.lookY = -p / 0.45; } else if (z === 2 && k < -1.2 && Math.abs(y) + Math.abs(p) < 0.01) { window.__on = 1; c.hold = true; } }`,
  whack: `(s, t, c) => { const k = Math.floor(t * 8); c.act = Math.floor(t * 40) % 5 === 0; c.mx = [1, 0, -1, 0][k % 4]; c.mz = [0, 1, 0, -1][Math.floor(k / 3) % 4]; }`,
  claw: `(s, t, c) => { const k = t % 13, n = Math.floor(t / 13); c.mx = k < [0.55, 1.3, 1.9][n % 3] ? 1 : 0; c.mz = k < [0, 0.5, 0.9][n % 3] ? -1 : 0; c.act = k > 5 && k < 5.03; }`,
  flume: `(s, t, c, g) => { const [d, w, left] = g.riding.aid(); c.mx = Math.max(-1, Math.min(1, d * 3 - w * 0.9)); c.act = left > 0 && left < 0.09; }`,
  kart: `(s, t, c, g) => { const [d, b, q, st, wait] = g.riding.aid(), w = window; if (wait > 0) { c.act = wait < 0.3; w.__dr = 0; return; } if (!w.__dr && Math.abs(b) > 0.075 && d * b > 0 && Math.abs(d) > 0.1) w.__dr = Math.sign(b); if (w.__dr && (q > 1.4 || b * w.__dr < 0.04 || d * w.__dr < -0.25)) w.__dr = 0; c.hold = !!w.__dr; c.mx = Math.max(-1, Math.min(1, w.__dr ? w.__dr * (Math.abs(d) * 6 * Math.sign(d * w.__dr) - 0.2) : d * 3.4 - st * 0.25)); }`,
  glide: `(s, t, c, g) => { const [y, p, l, v] = g.riding.aid(); c.mx = Math.max(-1, Math.min(1, -y * 2.6)); c.mz = Math.max(-1, Math.min(1, (p + 0.05) * 3 + 0.05)); if (v < 10) c.mz = Math.min(c.mz, 0); }`,
  manor: `(s, t, c, g) => { const [on, a, p, x, y] = g.riding.aid(); c.mx = Math.max(-1, Math.min(1, (x - a) * 7)); c.mz = Math.max(-1, Math.min(1, (y - p) * 7)); }`,
  comet: `(s, t, c, g) => { const [d, full] = g.riding.aid(); c.mx = Math.max(-1, Math.min(1, d * 3.2)); c.act = full > 0; }`,
  train: `(s, t, c) => { c.act = t > 60; }`,
};
const pick = process.argv.slice(2), ids = pick.length ? pick : Object.keys(BOTS);
const { page, close } = await openPage('/?shot=1&bot=1', { width: 480, height: 270 });
page.on('pageerror', (e) => console.log('出错', e.message));
try {
  for (const id of ids) for (const [name, bot] of [['不按', '() => {}'], ['认真', BOTS[id]]]) {
    if (id === 'train' && name === '不按') continue;
    const r = await page.evaluate(`window.__sim(${JSON.stringify(id)}, 200, ${bot})`);
    console.log(`${id.padEnd(9)} ${name} ${r.ended ? '结束' : '没结束'} ${r.t}秒 章${r.result?.medal ?? '-'} ${r.result?.lines?.join('；') ?? ''} | 提示${r.pops} ${r.last.join(' ')} | 钻地${r.under} 下在${r.at}`);
  }
} finally { await close(); }
process.exit(0);
