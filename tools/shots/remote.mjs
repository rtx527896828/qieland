// 截图脚本共用：开发服务器在本机，浏览器在哪台机器由环境变量 SHOT_REMOTE 等决定（见 engine/tools/shot/browser.mjs）。
// 同时最多两个浏览器：拿 .cache/shot.lock.0 / .1 当号牌，拿不到就等。
import { mkdirSync, rmSync, statSync, utimesSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { createServer, preview } from 'vite';
import { openBrowser } from '../../engine/tools/shot/browser.mjs';
import { configLoaderOf } from '../../engine/tools/shot/root.mjs';
const root = resolve(import.meta.dirname, '..', '..');
export async function openPage(path, { width = 1280, height = 720, timeout = 45000 } = {}) {
  let lock = null, beat = null;
  mkdirSync(join(root, '.cache'), { recursive: true });
  for (let t = 0; !lock; t++) {
    for (const i of [0, 1]) {
      const d = join(root, '.cache', `shot.lock.${i}`);
      try { mkdirSync(d); lock = d; break; } catch { try { if (Date.now() - statSync(d).mtimeMs > 90000) rmSync(d, { recursive: true }); } catch { /* 别人刚放掉 */ } }
    }
    if (!lock) await new Promise((r) => setTimeout(r, 400));
    if (t > 600) throw new Error('等不到截图的号牌');
  }
  beat = setInterval(() => { try { utimesSync(lock, new Date(), new Date()); } catch { /* 没了 */ } }, 15000);
  const free = () => { clearInterval(beat); rmSync(lock, { recursive: true, force: true }); };
  let target, server;
  const close = async () => { await target?.close().catch(() => {}); await server?.close().catch(() => {}); free(); };
  try {
    for (let k = 0; ; k++) { try { target = await openBrowser({ width, height, scaleFactor: 1 }); break; } catch (e) { if (k > 2) throw e; await new Promise((r) => setTimeout(r, 2500)); } }
    const app = join(root, 'apps', 'web');
    // DIST=1：看打包好的成品（先 pnpm build）
    if (process.env.DIST) server = await preview({ root: app, logLevel: 'error', preview: { port: 0, host: '127.0.0.1' }, ...configLoaderOf(app) });
    else server = await createServer({ root: app, logLevel: 'error', server: { port: 0, host: '127.0.0.1', hmr: false, watch: null }, ...configLoaderOf(app) });
    if (!process.env.DIST) await server.listen();
    const page = target.page, seen = new Set();
    const say = (s) => { if (!seen.has(s) && seen.size < 12) { seen.add(s); console.log(s); } };
    page.on('console', (m) => { if (['error', 'warn', 'warning'].includes(m.type()) && !/适配器|404|external Instance/.test(m.text())) say(`[${m.type()}] ${m.text().slice(0, 600)}`); });
    page.on('pageerror', (e) => say(`[pageerror] ${e.message}`));
    // 编译不过、脚本抛错：立刻退出，不等到超时
    let bad;
    const broken = new Promise((_, no) => (bad = no));
    broken.catch(() => {});
    page.on('response', (q) => { if (q.status() >= 500) void q.text().then((t) => bad(new Error(`${q.url()}\n${t.replace(/<[^>]+>/g, '').slice(0, 700)}`)), () => bad(new Error(q.url()))); });
    page.on('pageerror', (e) => bad(e));
    const url = `${await target.origin(server.httpServer.address().port)}${path}`; let err;
    for (let k = 0; k < 5; k++) { // 显卡正忙时拿不到适配器：等一会儿再开
      await page.goto(url, { waitUntil: 'load' });
      await Promise.race([broken, page.waitForFunction('window.__ready === true || typeof window.__error === "string"', { timeout })]);
      err = await page.evaluate('window.__error ?? null');
      if (!err || !/适配器/.test(err)) break;
      await new Promise((r) => setTimeout(r, 5000));
    }
    if (err) throw new Error(err);
    return { page, close };
  } catch (e) { await close(); throw e; }
}
