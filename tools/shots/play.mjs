// 自动玩一遍：node tools/shots/play.mjs [id …]    每个项目先什么都不按、再认真玩，看结束得了没有、得什么章、镜头有没有钻到地底下
import { openPage } from './remote.mjs';
const BOTS = {
  carousel: `(s, t, c) => { c.hold = c.act = (s.v ?? 1) > 0.15 && !(window.__rest && (s.v < 0.6)); window.__rest = s.v < 0.2 ? true : s.v > 0.6 ? false : window.__rest; }`,
  ferris: `(s, t, c) => { c.lookX = 0.01; c.act = Math.floor(t * 40) % 300 === 0; }`,
  teacups: `(s, t, c) => { c.act = s.v > 0.93; }`,
  coaster: `(s, t, c) => { c.hold = s.label === '浮起来了！'; }`,
  beanstalk: `(s, t, c) => { const d = (window.__h ?? 0) - s.v; window.__h = s.v; c.act = d > 0.008 && s.v < 0.47; }`,
  ship: `(s, t, c) => { c.act = Math.abs(s.v - 0.5) < 0.03; }`,
  bumper: `(s, t, c) => { c.mz = 1; c.mx = Math.sin(t * 0.7); }`,
  ring: `(s, t, c) => { const n = Math.floor(t / 3), k = t % 3, w = [0.3, 0.45, 0.6, 0.7, 0.8, 0.9, 1, 1.1][n % 8]; c.hold = k > 1 && k < 1 + w; }`,
  whack: `(s, t, c) => { const k = Math.floor(t * 8); c.act = Math.floor(t * 40) % 5 === 0; c.mx = [1, 0, -1, 0][k % 4]; c.mz = [0, 1, 0, -1][Math.floor(k / 3) % 4]; }`,
  claw: `(s, t, c) => { const k = t % 13, n = Math.floor(t / 13); c.mx = k < [0.55, 1.3, 1.9][n % 3] ? 1 : 0; c.mz = k < [0, 0.5, 0.9][n % 3] ? -1 : 0; c.act = k > 5 && k < 5.03; }`,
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
