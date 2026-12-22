// 界面截图：册子的五页、结果卡、手机竖屏横屏 → .cache/shots/ui.jpg
import { createRequire } from 'node:module';
import { join, resolve } from 'node:path';
import { openPage } from './remote.mjs';
const root = resolve(import.meta.dirname, '..', '..'), sharp = createRequire(join(root, 'engine/tools/assets/package.json'))('sharp');
const { page, close } = await openPage('/?shot=1', { width: 960, height: 540 }), imgs = [], wait = (n) => new Promise((r) => setTimeout(r, n));
try {
  await page.evaluate("Object.assign(__game.save.medals,{carousel:2,coaster:3,ship:1,gold:1});__game.save.hats.push('hat_crown','hat_flower');__game.save.gold.push(0,1,2);document.querySelector('.corner button').click()");
  for (let i = 0; i < 5; i++) { await page.evaluate(`document.querySelectorAll('.book nav button')[${i}].click()`); await wait(350); imgs.push(await page.screenshot({ type: 'png' })); }
  await page.evaluate("document.querySelector('.book .x').click();__game.board('ship')"); await wait(400);
  await page.evaluate("document.querySelector('.card')&&0"); imgs.push(await page.screenshot({ type: 'png' }));
  await page.evaluate("__game.leave();dispatchEvent(new PointerEvent('x'));document.getElementById('c').dispatchEvent(new PointerEvent('pointerdown',{pointerType:'touch',pointerId:1,bubbles:true}))").catch(() => {});
  for (const [w, h] of [[390, 844], [844, 390]]) { await page.setViewport({ width: w, height: h }); await page.evaluate("__game.player.teleport(96,45.5,3.14)"); await wait(900); imgs.push(await page.screenshot({ type: 'png' })); }
} finally { await close(); }
await sharp({ create: { width: 1920, height: 2160, channels: 3, background: '#222' } }).composite(await Promise.all(imgs.map(async (b, i) => ({ input: await sharp(Buffer.from(b)).resize(960, 540, { fit: 'inside' }).toBuffer(), left: (i % 2) * 960, top: Math.floor(i / 2) * 540 })))).jpeg({ quality: 86 }).toFile(join(root, '.cache/shots/ui.jpg'));
process.exit(0);
