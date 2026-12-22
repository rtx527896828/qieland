// 每个项目坐上去拍几张：node tools/shots/rides.mjs [id …] [--at 2,6,14] [--hour 16] [--out 名字] [--cols 一行几张]   → .cache/shots/<名字>.jpg
import { mkdirSync } from 'node:fs';
import { createRequire } from 'node:module';
import { join, resolve } from 'node:path';
import { openPage } from './remote.mjs';
const root = resolve(import.meta.dirname, '..', '..'), sharp = createRequire(join(root, 'engine/tools/assets/package.json'))('sharp');
const a = process.argv.slice(2), opt = (n, d) => (a.includes(n) ? a[a.indexOf(n) + 1] : d);
const at = opt('--at', '1.5,6,13').split(',').map(Number), [w, h] = [800, 450];
const { page, close } = await openPage(`/?hour=${opt('--hour', '15.4')}&shot=1`, { width: w, height: h });
const imgs = [], errs = [];
page.on('pageerror', (e) => errs.push(String(e).slice(0, 300)));
let ids = a.filter((x, i) => !x.startsWith('--') && !a[i - 1]?.startsWith('--'));
try {
  if (!ids.length) ids = await page.evaluate('window.__game.rides.map((r) => r.id)');
  for (const id of ids) {
    await page.evaluate(`window.__game.board(${JSON.stringify(id)})`);
    const t0 = Date.now();
    for (const t of at) { await new Promise((r) => setTimeout(r, Math.max(0, t * 1000 - (Date.now() - t0)))); imgs.push(await page.screenshot({ type: 'jpeg', quality: 88 })); }
    console.log(id, JSON.stringify(await page.evaluate('({on:window.__game.riding?.id??null,p:window.__game.player.p.map((v)=>+v.toFixed(1)),err:window.__error??null})')));
    await page.evaluate('window.__game.leave()');
  }
} finally { await close(); }
if (errs.length) console.log([...new Set(errs)].join('\n'));
const dir = join(root, '.cache', 'shots'); mkdirSync(dir, { recursive: true });
const out = join(dir, `${opt('--out', 'rides')}.jpg`), c = Number(opt('--cols', at.length));
await sharp({ create: { width: w * c, height: h * Math.ceil(imgs.length / c), channels: 3, background: '#222' } }).composite(imgs.map((input, i) => ({ input: Buffer.from(input), left: (i % c) * w, top: Math.floor(i / c) * h }))).jpeg({ quality: 84 }).toFile(out);
console.log(out); process.exit(0);
