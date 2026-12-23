// 界面：平时只有右上角一个册子按钮；提示、分数、表盘用到才出来。样式在 ui.css。
import type { QualityController } from '@dream/engine';
import type { Game } from '@qie/game';
import { HATS } from '@qie/game/crowd';
import { TRIO, isKin } from '@qie/game/puppet';
import { GOLD } from '@qie/game/gold';
import type { Hud } from '@qie/game/hud';
import { STAMPS } from '@qie/game/save';
import type { Input } from './input';
import './ui.css';

const el = (tag: string, cls = '', html = ''): HTMLElement => { const e = document.createElement(tag); if (cls) e.className = cls; if (html) e.innerHTML = html; return e; };
const HAT: Record<string, string> = { hat_straw: '草帽', hat_party: '派对帽', hat_crown: '小皇冠', hat_captain: '船长帽', hat_chef: '厨师帽', hat_flower: '花环', hat_wizard: '巫师帽', hat_beret: '贝雷帽', hat_pilot: '飞行帽', hat_cloud: '云朵帽' };
/** 每种册页的地图范围（米），和 tools/shots/map.mjs 拍的那张对得上 */
/** 地图上的名牌挪开一点，别互相压着（米） */
const NUDGE: Record<string, [number, number]> = { 游戏摊: [-14, -16], 大门: [0, 17], 疯狂下午茶: [-8, 19], 绒绒旋转木马: [0, -8], 糖霜卡丁车: [46, 26], 洋葱公馆: [-20, 0], 豌豆号星际弹射: [24, -6], 皇冠碰碰车: [4, -16], 海风摩天轮: [10, 6], 水晶矿山飞车: [14, 0], 城堡: [0, -6] };
/** 手机上的操作说明：键盘的说法换成推杆和按钮的（长的在前） */
const TOUCH: readonly [string, string][] = [['鼠标（或拖动、方向键）', '拖动画面'], [' · 或方向键选洞、E / 空格 敲', ''], ['W/S 前进后退 · A/D 打方向', '推杆上下是前进后退、左右打方向'], ['W 抬头 S 俯冲', '往上推抬头、往下推俯冲'], ['A/D', '推杆左右'], ['WASD ', '推杆'], ['滚轮变焦', '两指张合变焦'], ['E / 空格', '动手键']];
export const MAP = { x0: -330, z0: -262, w: 620, d: 480 };
export interface Ui { hud: Hud; stage(label: string, k: number): void; attach(g: Game): void; update(): void }

export function createUi(root: HTMLElement, input: Input, quality: QualityController): Ui {
  const load = el('div', 'load', '<h1>茄子乐园</h1><div class="bar"><i></i></div><p>开门</p>'); document.body.append(load);
  const add = (cls: string, tag = 'div', html = ''): HTMLElement => { const e = el(tag, cls, html); root.append(e); return e; };
  const flash = add('flash'), frame = add('frame', 'div', '<span></span>'), title = add('title', 'div', '<b></b><i></i>'), pops = add('pops'), score = add('score panel'), meter = add('meter', 'div', '<span></span><div class="bar"><u></u><i></i></div>'), help = add('help'), film = add('film');
  const prompt = add('prompt', 'button', '<span class="key">E</span><span></span>'), quit = add('quit', 'button', '提前下来'), swap = add('quit swap', 'button', '换镜头<span class="key">V</span>'), corner = add('corner', 'div', '<button aria-label="打开园区册">园区册<span class="key">M</span></button>');
  const stick = add('stick', 'div', '<i></i>'), pads = add('pads', 'div', '<button>跳</button><button class="big">动手</button>'), card = add('card panel'), book = add('book panel', 'div', '<nav></nav><div class="page"></div>');
  let game: Game | null = null, titleAt = 0, tipAt = 0, tab = '地图', level = 'auto', open = false, cardAt = 0; const album: { url: string; caption: string }[] = [], last = new Map<HTMLElement, string>();
  const text = (e: HTMLElement, s: string): void => { if (last.get(e) !== s) { last.set(e, s); e.textContent = s; } }, on = (e: HTMLElement, v: boolean): void => { e.classList.toggle('on', v); };
  const hud: Hud = {
    prompt(s) { on(prompt, !!s && !open); if (s) text(prompt.lastElementChild as HTMLElement, s); },
    title(a, b = '') { text(title.children[0] as HTMLElement, a); text(title.children[1] as HTMLElement, b); on(title, true); clearTimeout(titleAt); titleAt = window.setTimeout(() => on(title, false), 2800); },
    tip(s, n = 5) { text(help, s); on(help, true); clearTimeout(tipAt); tipAt = window.setTimeout(() => on(help, false), n * 1000); },
    pop(s, good = true) { pops.replaceChildren(el('b', good ? '' : 'no', s)); },
    meter(label, v = 0, zone) { on(meter, label !== null); if (label === null) return; text(meter.children[0] as HTMLElement, label); const [u, i] = meter.children[1]!.children as unknown as [HTMLElement, HTMLElement]; i.style.width = `${v * 100}%`; u.style.display = zone ? '' : 'none'; if (zone) { u.style.left = `${zone[0] * 100}%`; u.style.width = `${(zone[1] - zone[0]) * 100}%`; } },
    score(s) { on(score, s !== null); if (s) text(score, s); },
    frame(v, label = '') { on(frame, v); text(frame.firstElementChild as HTMLElement, label); },
    flash() { flash.classList.remove('on'); void flash.offsetWidth; flash.classList.add('on'); },
    photo(url, caption) { album.unshift({ url, caption }); const f = el('figure', '', `<img alt="${caption}"><figcaption>${caption}</figcaption>`); (f.firstElementChild as HTMLImageElement).src = url; film.append(f); setTimeout(() => f.remove(), 4200); },
    result(o) { card.innerHTML = `<div class="medal m${o.medal}">${['加油', '铜章', '银章', '金章'][o.medal]}</div><h2>${o.name}</h2>${o.lines.map((l) => `<p>${l}</p>`).join('')}<button class="go">继续逛</button>`; on(card, true); cardAt = performance.now(); (card.querySelector('.go') as HTMLElement).onclick = () => on(card, false); },
    riding(h, views) { on(quit, h !== null); on(swap, h !== null && !!views); root.classList.toggle('hide', h !== null); if (h) hud.tip(input.touch ? TOUCH.reduce((s, [a, b]) => s.replaceAll(a, b), h) : h, 9); else on(help, false); },
  };
  const show = (v: boolean): void => { open = v; on(book, v); root.classList.toggle('open', v); input.enabled = !v; if (v) page(); };
  const page = (): void => {
    if (!game) return; const g = game, nav = book.children[0]!, body = book.children[1] as HTMLElement;
    nav.replaceChildren(...['地图', '集章', '衣柜', '相册', '设置'].map((t) => { const b = el('button', t === tab ? 'on' : '', t); b.onclick = () => { tab = t; g.sound.click(); page(); }; return b; }), (() => { const b = el('button', 'x', '合上'); b.onclick = () => show(false); return b; })());
    body.replaceChildren();
    if (tab === '地图') {
      const m = el('div', 'map'), s = el('div', 'sheet'); s.style.aspectRatio = `${MAP.w}/${MAP.d}`; s.style.backgroundImage = 'url(./ui/map.webp)'; const at = (e: HTMLElement, x: number, z: number): void => { e.style.left = `${((x - MAP.x0) / MAP.w) * 100}%`; e.style.top = `${((z - MAP.z0) / MAP.d) * 100}%`; s.append(e); };
      const spots: [string, number, number, number][] = [['大门', 0, 172, Math.PI], ['城堡', 0, -46, Math.PI], ...g.rides.filter((r) => !['train', 'whack', 'claw'].includes(r.id)).map((r): [string, number, number, number] => [r.id === 'ring' ? '游戏摊' : r.name, r.at[0]!.x, r.at[0]!.z, r.exit.yaw + Math.PI]), ['收成林', -86, 50, -Math.PI / 2]];
      for (const [n, x, z, yaw] of spots) { const b = el('button', '', n); b.onclick = () => { show(false); g.leave(); g.player.teleport(x, z, yaw, 99); g.cam.cut(1.4); }; const [dx, dz] = NUDGE[n] ?? [0, 0]; at(b, x + dx, z + dz); }
      at(el('div', 'me'), g.player.p[0], g.player.p[2]); m.append(s); body.append(m);
    } else if (tab === '集章') {
      const w = el('div', 'stamps'); for (const [id, name] of STAMPS) { const k = g.save.medals[id] ?? 0, c = el('div', `stamp${k ? ` got s${k}` : ''}`, `<div class="art" style="background-image:url(./ui/${id}.webp)"></div><div>${name}</div><small>${id === 'gold' ? `找到 ${g.save.gold.length} / ${GOLD.length}` : ['还没有章', '铜章', '银章', '金章'][k]}</small>`); w.append(c); } body.append(w);
    } else if (tab === '衣柜') {
      const t = el('div', 'trio'); for (const [k, v] of Object.entries(TRIO)) { const b = el('button', g.who === k ? 'on' : '', `<i style="background-image:url(./ui/${k}.webp)"></i><b>${v.name}</b><small>${v.note}</small>`) as HTMLButtonElement; b.disabled = !!g.riding; b.onclick = () => { if (isKin(k)) void g.become(k).then(page); }; t.append(b); } body.append(t);
      const w = el('div', 'hats'); for (const h of [null, ...HATS]) { const b = el('button', g.save.hat === h ? 'on' : '', `<i style="background-image:url(./ui/${h ?? 'hat_none'}.webp)"></i>${h ? (g.save.hats.includes(h) ? HAT[h]! : '抓娃娃机里') : '不戴'}`) as HTMLButtonElement; b.disabled = h !== null && !g.save.hats.includes(h); b.onclick = () => { void g.wear(h).then(page); }; w.append(b); } body.append(w);
    } else if (tab === '相册') {
      if (!album.length) body.append(el('p', 'empty', '还没有照片。坐摩天轮可以拍四张，过山车冲下大坡时会自动拍一张。'));
      const w = el('div', 'album'); for (const p of album) { const f = el('figure', '', `<a download="${p.caption}.jpg"><img alt="${p.caption}"></a><figcaption>${p.caption}</figcaption>`); const a = f.firstElementChild as HTMLAnchorElement; a.href = p.url; (a.firstElementChild as HTMLImageElement).src = p.url; w.append(f); } body.append(w);
    } else {
      const w = el('div', 'rows'), row = (label: string, list: [string, boolean, () => void][]): void => { const d = el('div', '', `<label>${label}</label>`); for (const [n, sel, f] of list) { const b = el('button', sel ? 'on' : '', n); b.onclick = () => { f(); page(); }; d.append(b); } w.append(d); };
      row('时间', ([['上午', 9.5], ['下午', 16], ['傍晚', 18.2], ['巡游', 18.75], ['烟花', 20.05]] as const).map(([n, h]) => [n, Math.abs(g.sky.hour - h) < 0.3, () => g.setHour(h)]));
      row('时钟', [['走着', g.flow, () => { g.flow = true; }], ['停住', !g.flow, () => { g.flow = false; }]]);
      row('画质', ([['自动', 'auto'], ['高', 'high'], ['中', 'mid'], ['低', 'low']] as const).map(([n, k]) => [n, level === k, () => { level = k; quality.use(k); }]));
      row('声音', [['开', !g.sound.muted, () => g.sound.mute(false)], ['关', g.sound.muted, () => g.sound.mute(true)]]);
      w.append(el('div', 'keys', '<span class="key">W A S D</span> 走路　<span class="key">Shift</span> 跑　<span class="key">空格</span> 跳<br>拖动转镜头，滚轮拉远近　<span class="key">E</span> 坐上去、动手　<span class="key">M</span> 园区册')); body.append(w);
    }
  };
  prompt.onclick = () => { input.press('act'); setTimeout(() => input.release('act'), 60); }; quit.onclick = () => game?.leave(); swap.onclick = () => input.press('view'); (corner.firstElementChild as HTMLElement).onclick = () => show(!open);
  addEventListener('keydown', (e) => { if (e.code === 'KeyM' || e.code === 'Tab') { e.preventDefault(); show(!open); } else if (e.code === 'Escape') { if (open) show(false); else if (card.classList.contains('on')) on(card, false); else game?.leave(); } else if (card.classList.contains('on') && performance.now() - cardAt > 700 && ['KeyE', 'Space', 'Enter'].includes(e.code)) { on(card, false); e.stopImmediatePropagation(); } }, true);
  // 触屏：推杆和两个按钮
  const knob = stick.firstElementChild as HTMLElement, push = (e: PointerEvent): void => { const q = stick.getBoundingClientRect(); let x = (e.clientX - q.left) / q.width * 2 - 1, y = 1 - (e.clientY - q.top) / q.height * 2; const l = Math.max(1, Math.hypot(x, y)); x /= l; y /= l; input.stick.x = x; input.stick.y = y; knob.style.transform = `translate(${x * 40}px,${-y * 40}px)`; };
  stick.onpointerdown = (e) => { stick.setPointerCapture(e.pointerId); push(e); }; stick.onpointermove = (e) => { if (stick.hasPointerCapture(e.pointerId)) push(e); }; stick.onpointerup = stick.onpointercancel = () => { input.stick.x = input.stick.y = 0; knob.style.transform = ''; };
  (['jump', 'act'] as const).forEach((k, i) => { const b = pads.children[i] as HTMLElement; b.onpointerdown = (e) => { b.setPointerCapture(e.pointerId); if (card.classList.contains('on')) { on(card, false); return; } input.press(k); }; b.onpointerup = b.onpointercancel = () => input.release(k); });
  return {
    hud,
    stage(label, k) { (load.querySelector('i') as HTMLElement).style.width = `${k * 100}%`; load.querySelector('p')!.textContent = label; },
    attach(g) { game = g; load.classList.add('off'); setTimeout(() => load.remove(), 900); hud.tip(input.touch ? '左边推杆走路，右边拖动看四周' : 'WASD 走路，拖动转镜头，Shift 跑', 9); },
    update() { root.classList.toggle('touch', input.touch); },
  };
}
