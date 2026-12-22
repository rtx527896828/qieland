// 园子各处的截图：node tools/shots/tour.mjs [名字 …] [--hour 15.4] [--out 名字] [--run "页面里执行的 JS"]    → .cache/shots/<名字>.jpg（拼成一张）
import { mkdirSync } from 'node:fs';
import { createRequire } from 'node:module';
import { join, resolve } from 'node:path';
import { openPage } from './remote.mjs';
const root = resolve(import.meta.dirname, '..', '..'), sharp = createRequire(join(root, 'engine/tools/assets/package.json'))('sharp');
const a = process.argv.slice(2), opt = (n, d) => (a.includes(n) ? a[a.indexOf(n) + 1] : d);
/** 眼睛 → 看哪、视角 */
const SPOTS = {
  gate: [[0, 5.2, 194], [0, 9, 150], 52], street: [[1.5, 4.6, 146], [0, 14, 60], 50], hub: [[14, 5, 80], [-2, 12, 0], 55], castle: [[10, 8, 28], [0, 30, -80], 55], court: [[-13, 14.6, -48], [2, 26, -80], 62],
  east: [[24, 6, 56], [120, 14, 44], 52], pier: [[188, 6, 66], [232, 22, 40], 58], dessert: [[34, 7, 84], [80, 3, 114], 55], west: [[-60, 7, 56], [-128, 8, 50], 55], mine: [[60, 7, -14], [112, 18, -80], 58], bean: [[-78, 6, -44], [-112, 26, -72], 60], lake: [[56, 5, 26], [-10, 10, -40], 58], ship: [[-52, 5, 90], [-74, 7, 108], 60],
  fire: [[-172, 9, 66], [-240, 15, 50], 58], dock: [[-214, 6, 116], [-236, 8, 88], 60], firetop: [[-300, 46, 96], [-250, 18, 50], 58], moon: [[-22, 7, -158], [14, 12, -200], 62], manor: [[-22, 5.5, -184], [-52, 10, -197], 58], dome: [[36, 6, -188], [64, 12, -207], 58], bluff: [[-142, 9, 120], [-172, 26, 152], 58], sugar: [[150, 8, 106], [186, 4, 134], 62], sugartop: [[150, 44, 176], [206, 0, 138], 58],
  air: [[150, 150, 290], [0, 0, 0], 48], top: [[-27, 560, -24], [-27, 0, -26], 52], airw: [[-330, 120, 210], [-120, 0, 20], 52], north: [[-60, 40, -190], [10, 16, -40], 55], play: null,
};
const names = a.filter((x, i) => !x.startsWith('--') && !['--hour', '--out', '--run', '--wait'].includes(a[i - 1]));
const list = names.length ? names : Object.keys(SPOTS).filter((k) => k !== 'play');
const [w, h] = [960, 540];
const { page, close } = await openPage(`/?hour=${opt('--hour', '15.4')}&shot=1`, { width: w, height: h });
const imgs = [];
try {
  if (opt('--run')) await page.evaluate(opt('--run'));
  for (const n of list) {
    const s = SPOTS[n];
    await page.evaluate(`window.__game.fixed = ${s ? JSON.stringify({ eye: s[0], look: s[1], fov: s[2], stiff: 0 }) : 'null'}`);
    await new Promise((r) => setTimeout(r, Number(opt('--wait', '900'))));
    imgs.push(await page.screenshot({ type: 'jpeg', quality: 90 }));
  }
  console.log(JSON.stringify(await page.evaluate('window.__game.stats()')));
} finally { await close(); }
const cols = list.length > 1 ? 2 : 1, dir = join(root, '.cache', 'shots');
mkdirSync(dir, { recursive: true });
const out = join(dir, `${opt('--out', list[0])}.jpg`);
await sharp({ create: { width: w * cols, height: h * Math.ceil(imgs.length / cols), channels: 3, background: '#222' } }).composite(imgs.map((input, i) => ({ input: Buffer.from(input), left: (i % cols) * w, top: Math.floor(i / cols) * h }))).jpeg({ quality: 86 }).toFile(out);
console.log(out);
process.exit(0);
