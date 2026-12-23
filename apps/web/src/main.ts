import { createQuality } from '@dream/engine';
import { createGame } from '@qie/game';
import { quiet } from '@qie/game/hud';
import { queued } from './compile';
import { createInput } from './input';
import { idle } from '@qie/game/player';
import { createUi } from './ui';
import { recorder, simulate } from './bot';

const q = new URLSearchParams(location.search), w = window as unknown as Record<string, unknown>, shot = q.get('shot') === '1';
const fail = (m: string): void => { console.error(m); w['__error'] ??= m; };
addEventListener('unhandledrejection', (e) => fail(String((e.reason as Error)?.stack ?? e.reason)));
const canvas = document.getElementById('c') as HTMLCanvasElement;
try {
  // 苹果手机的屏幕更密、显卡也快一截，3D 多给两成多像素、放大也开大些（再往上手机明显更烫：放大到 2 倍多花约 0.9 瓦）；iPad 报的是 Mac，靠触屏认。安卓照 Pixel 9a 量的来
  const apple = /iPhone|iPad|iPod/.test(navigator.userAgent) || (/Macintosh/.test(navigator.userAgent) && navigator.maxTouchPoints > 1);
  // iPad 清晰优先：照 iPad Air 4（A14）量的数推到 M2（约快 2.2 倍），一百五十万像素、放大到接近屏幕原生，刚好六十帧。慢的 iPad 自动降，最多降三成
  const pad: { scenePixelBudget?: number; taa?: number } = apple && Math.min(innerWidth, innerHeight) >= 600 ? { scenePixelBudget: 1.5e6, taa: 1.55 } : {};
  // 桌面也开动态分辨率：显卡跟不上六十帧就降一点 3D 的分辨率，界面不受影响
  const quality = createQuality(window, q, { profiles: { high: shot ? {} : { dynamic: true, scenePixelBudget: 4.2e6 }, low: apple ? { scenePixelBudget: 0.56e6, taa: 1.65 } : { scenePixelBudget: 0.45e6, taa: 1.4 }, mid: pad }, governor: { minScale: pad.taa ? 0.7 : 0.6, ...(matchMedia('(pointer: coarse)').matches ? { slow: 1.1 } : {}) } });
  if (q.get('perf') === '1') Object.assign(quality.options, { passTiming: true }); // 量性能用：按遍记显卡时间
  const input = createInput(canvas), ui = createUi(document.getElementById('ui')!, input, quality);
  if (!navigator.gpu) throw new Error('这个浏览器还不支持 WebGPU，请换新版的 Chrome、Edge 或 Safari');
  if (apple) GPUDevice.prototype.createRenderPipelineAsync = queued(GPUDevice.prototype.createRenderPipelineAsync);
  const fake = w as { __input?: ReturnType<typeof input.read> };
  const game = await createGame(canvas, { base: './', ...(q.has('guests') ? { guests: Number(q.get('guests')) } : {}), hour: Number(q.get('hour') ?? 16), phone: quality.deviceClass !== 'desktop', quality, onError: fail, onStage: ui.stage, hud: q.get('ui') === '0' ? quiet() : q.get('bot') === '1' ? recorder(w) : ui.hud, input: () => fake.__input ?? input.read() });
  w['__game'] = game;
  if (shot) game.flow = false;
  if (q.get('bot') === '1') { game.r.render = () => {}; w['__sim'] = (id: string, max: number, play: (s: Record<string, unknown>, t: number, c: ReturnType<typeof idle>, g: typeof game) => void) => simulate(game, w, id, max, play); w['__ready'] = true; }
  ui.attach(game);
  let last = performance.now(), n = 0;
  const loop = (now: number): void => { const dt = Math.min(0.05, (now - last) / 1000); last = now; ui.update(); game.frame(dt); if (++n === 8) w['__ready'] = true; requestAnimationFrame(loop); };
  if (q.get('bot') !== '1') requestAnimationFrame(loop);
} catch (e) { fail(String(e instanceof Error ? e.stack : e)); const p = document.querySelector('.load p'); if (p) p.textContent = String((e as Error).message ?? e); }
