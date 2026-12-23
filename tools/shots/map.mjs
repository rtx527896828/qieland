// 园区册的图：俯视拍一张地图，每个项目拍一张圆章用的照片 → apps/web/public/ui/*.webp   node tools/shots/map.mjs [map] [stamps]
import { mkdirSync } from 'node:fs';
import { createRequire } from 'node:module';
import { join, resolve } from 'node:path';
import { openPage } from './remote.mjs';
const root = resolve(import.meta.dirname, '..', '..'), sharp = createRequire(join(root, 'engine/tools/assets/package.json'))('sharp'), out = join(root, 'apps/web/public/ui');
mkdirSync(out, { recursive: true });
const what = process.argv.slice(2), all = !what.length;
// 和 ui.ts 的 MAP 一致：x −330…290、z −262…218。很高、很窄的视角，近似正投影
const MAP = { x0: -330, z0: -262, w: 620, d: 480 }, H = 900;
const shot = async (page, v, wait = 900) => { await page.evaluate(`window.__game.fixed=${JSON.stringify({ ...v, stiff: 0 })}`); await new Promise((r) => setTimeout(r, wait)); return Buffer.from(await page.screenshot({ type: 'png' })); };
const { page, close } = await openPage('/?shot=1&ui=0&hour=13&guests=0', { width: 1085, height: 840 });
try {
  await page.evaluate('window.__game.player.puppet.inst.visible=false');
  await page.evaluate("document.getElementById('ui').style.display='none'");
  if (all || what.includes('map')) {
    await page.evaluate('(()=>{const g=window.__game,f=g.frame;g.frame=(d)=>{g.r.fog.opacity=0;f(d)}})()');
    const cx = MAP.x0 + MAP.w / 2, cz = MAP.z0 + MAP.d / 2, b = await shot(page, { eye: [cx, H, cz + 0.5], look: [cx, 0, cz], fov: (2 * Math.atan(MAP.d / 2 / H) * 180) / Math.PI }, 2500);
    // 树从正上方看是几张竖着的卡片：盖上画出来的树冠
    const T = await page.evaluate('window.__game.trees'), C = { broadleaf: ['#3f7d2c', '#6aa83f'], elm: ['#4b8a33', '#7bb54a'], pine: ['#2c6a40', '#4b9159'], willow: ['#7ba53c', '#a9cc5e'], peach: ['#d98fc0', '#f5c3de'], maple: ['#c9571f', '#f08a34'] };
    const X = (x) => ((x - MAP.x0) / MAP.w) * 1085, Z = (z) => ((z - MAP.z0) / MAP.d) * 840;
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1085" height="840">${T.sort((p, q) => p.z - q.z).map((t) => { const r = (t.kind === 'peach' ? 5.6 : 7) + t.k * 5, [a, c] = C[t.kind], x = X(t.x), y = Z(t.z); return `<circle cx="${x + 2.5}" cy="${y + 3}" r="${r}" fill="#1d4a24" opacity=".35"/><circle cx="${x}" cy="${y}" r="${r}" fill="${a}"/><circle cx="${x - r * 0.22}" cy="${y - r * 0.26}" r="${r * 0.62}" fill="${c}"/>`; }).join('')}</svg>`;
    await sharp(await sharp(b).composite([{ input: Buffer.from(svg) }]).png().toBuffer()).modulate({ brightness: 1.06, saturation: 1.08 }).webp({ quality: 82 }).toFile(join(out, 'map.webp'));
  }
  if (all || what.includes('hats')) {
    await page.evaluate("__game.player.puppet.inst.visible=true;__game.player.teleport(0,128,0)");
    for (const h of ['none', 'straw', 'party', 'crown', 'captain', 'chef', 'flower', 'wizard', 'beret', 'pilot', 'cloud']) {
      await page.evaluate(`__game.wear(${h === 'none' ? 'null' : `'hat_${h}'`})`);
      await sharp(await shot(page, { eye: [0.75, 3.62, 131.6], look: [0, 3.34, 128], fov: 17 }, 260)).extract({ left: 100, top: 0, width: 840, height: 840 }).resize(200).webp({ quality: 82 }).toFile(join(out, `hat_${h}.webp`));
    }
  }
  if (all || what.includes('trio')) {
    await page.evaluate("__game.player.puppet.inst.visible=true;__game.player.teleport(0,128,-0.35)");
    for (const [k, h] of [['eggplant', 1.15], ['eggplant_m', 1.67], ['eggplant_l', 2.4]]) {
      await page.evaluate(`__game.wear(null).then(()=>__game.become('${k}')).then(()=>__game.player.teleport(0,128,0.3))`);
      await sharp(await shot(page, { eye: [0.5, 2.4 + h * 0.62, 128 + h * 3.1], look: [0, 2.4 + h * 0.5, 128], fov: 24 }, 1500)).resize(480, 320, { fit: 'cover' }).webp({ quality: 84 }).toFile(join(out, `${k}.webp`));
    }
    await page.evaluate("__game.become('eggplant')");
  }
  if (all || what.includes('stamps')) {
    const S = { flume: [[-212, 7, 120], [-238, 11, 86], 62], kart: [[178, 6, 114], [168, 4.6, 137], 58], glide: [[-140, 19, 128], [-172, 25, 152], 58], manor: [[-24, 7, -185], [-50, 9.5, -196], 64], comet: [[37, 6, -196], [62, 7.5, -206], 62], carousel: [[58, 9, 134], [58, 6, 110], 50], ferris: [[196, 22, 12], [232, 26, 40], 62], teacups: [[104, 12, 146], [104, 3, 121], 44], bumper: [[150, 12, 56], [150, 3, 26], 50], coaster: [[40, 16, -60], [70, 14, -92], 52], beanstalk: [[-92, 14, -30], [-112, 24, -72], 62], ship: [[-60, 9, 84], [-74, 8, 108], 46], train: [[36, 7, 176], [30, 3, 163], 40], ring: [[96, 3.6, 49], [96, 4.4, 40], 50], whack: [[108, 5.6, 55.4], [108, 3.6, 62], 44], claw: [[88, 4.6, 54.6], [88, 4.5, 62], 46], gold: [[-14.4, 3.3, 164.3], [-15.5, 2.72, 163], 30] };
    for (const [id, s] of Object.entries(S)) {
      const v = { eye: s[0], look: s[1], fov: s[2] };
      await sharp(await shot(page, v)).extract({ left: 100, top: 0, width: 840, height: 840 }).resize(240).webp({ quality: 82 }).toFile(join(out, `${id}.webp`));
    }
  }
} finally { await close(); }
await sharp({ create: { width: 1000, height: 560, channels: 3, background: '#222' } }).composite(await Promise.all(['map', 'carousel', 'ferris', 'teacups', 'bumper', 'coaster', 'beanstalk', 'ship', 'train', 'ring', 'whack', 'claw', 'gold', 'flume', 'kart', 'glide', 'manor', 'comet'].map(async (n, i) => ({ input: await sharp(join(out, `${n}.webp`)).resize(i ? 140 : 280, i ? 140 : 226, { fit: 'fill' }).toBuffer().catch(() => sharp({ create: { width: 10, height: 10, channels: 3, background: '#f00' } }).png().toBuffer()), left: i ? 290 + ((i - 1) % 5) * 142 : 0, top: i ? Math.floor((i - 1) / 5) * 140 : 0 })))).jpeg().toFile(join(root, '.cache/shots/ui-art.jpg'));
process.exit(0);
