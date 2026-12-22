// 看模型：node tools/shots/look.mjs 组/id [组/id …] [--night] [--out 名字] [--views 25:14,205:18,…（偏航:俯仰[:放大]）]
// 一件：四个角度；几件：排成一排拍两个角度，再各拍一张。拼成 .cache/look/<名字>.jpg
import { mkdirSync } from 'node:fs';
import { createRequire } from 'node:module';
import { join, resolve } from 'node:path';
import { openPage } from './remote.mjs';
const root = resolve(import.meta.dirname, '..', '..');
const sharp = createRequire(join(root, 'engine/tools/assets/package.json'))('sharp');
const a = process.argv.slice(2), opt = (n) => (a.includes(n) ? a[a.indexOf(n) + 1] : null);
const ids = a.filter((x, i) => !x.startsWith('--') && !['--out', '--views'].includes(a[i - 1]));
const name = opt('--out') ?? ids[0].replace('/', '_');
const V = opt('--views')?.split(',').map((v) => v.split(':').map(Number));
const shots = V ? V.map((v) => [...v.slice(0, 2), v[2] ?? 1, -1]) : ids.length === 1 ? [[25, 12, 1, -1], [-50, 28, 1, -1], [180, 14, 1, -1], [20, 6, 2.2, -1]] : [[18, 14, 1, -1], [198, 22, 1, -1], ...ids.map((_, i) => [28, 12, 1, i])];
const [w, h] = [960, 640];
const { page, close } = await openPage(`/look.html?ids=${ids.join(',')}${a.includes('--night') ? '&night=1' : ''}`, { width: w, height: h });
const imgs = [];
try {
  for (const s of shots) {
    await page.evaluate(`window.__look.aim(${s.join()})`);
    await new Promise((r) => setTimeout(r, 350));
    imgs.push(await page.screenshot({ type: 'jpeg', quality: 90 }));
  }
} finally { await close(); }
const cols = 2, dir = join(root, '.cache', 'look');
mkdirSync(dir, { recursive: true });
const out = join(dir, `${name}.jpg`);
await sharp({ create: { width: w * cols, height: h * Math.ceil(imgs.length / cols), channels: 3, background: '#222' } }).composite(imgs.map((input, i) => ({ input: Buffer.from(input), left: (i % cols) * w, top: Math.floor(i / cols) * h }))).jpeg({ quality: 86 }).toFile(out);
console.log(out);
process.exit(0);
