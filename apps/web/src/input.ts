// 键盘、鼠标、触屏 → 一份 Controls。鼠标按住拖动转镜头；触屏左边推杆、右边拖动转镜头，按钮由界面调 press/release。
import { idle, type Controls } from '@qie/game/player';

export interface Input { read(): Controls; press(k: 'act' | 'jump' | 'run' | 'view'): void; release(k: 'act' | 'jump' | 'run' | 'view'): void; stick: { x: number; y: number }; enabled: boolean; readonly touch: boolean }
export function createInput(el: HTMLElement): Input {
  const keys = new Set<string>(), once = new Set<string>(), held = new Set<string>();
  let lx = 0, ly = 0, zoom = 0, px = 0, py = 0, click = false, up = false, touch = matchMedia('(pointer: coarse)').matches;
  const drags = new Map<number, { x: number; y: number; moved: number }>();
  const code = (e: KeyboardEvent): string => e.code;
  addEventListener('keydown', (e) => { if ((e.target as HTMLElement).tagName === 'INPUT') return; if (!e.repeat) once.add(code(e)); keys.add(code(e)); if (['Space', 'ArrowUp', 'ArrowDown', 'Tab'].includes(e.code)) e.preventDefault(); });
  addEventListener('keyup', (e) => { keys.delete(code(e)); if (e.code === 'KeyE' || e.code === 'Space') up = true; });
  addEventListener('blur', () => { keys.clear(); held.clear(); drags.clear(); });
  const at = (e: PointerEvent): void => { px = (e.clientX / innerWidth) * 2 - 1; py = 1 - (e.clientY / innerHeight) * 2; };
  el.addEventListener('pointerdown', (e) => { touch = e.pointerType === 'touch'; at(e); drags.set(e.pointerId, { x: e.clientX, y: e.clientY, moved: 0 }); el.setPointerCapture(e.pointerId); held.add('mouse'); });
  el.addEventListener('pointermove', (e) => {
    at(e);
    const d = drags.get(e.pointerId);
    if (!d) return;
    const dx = e.clientX - d.x, dy = e.clientY - d.y, k = touch ? 0.0062 : 0.0042;
    // 两根手指：张开拉近、合拢拉远，不转镜头
    if (touch && drags.size === 2) {
      const o = [...drags.values()].find((q) => q !== d)!, was = Math.hypot(d.x - o.x, d.y - o.y), now = Math.hypot(e.clientX - o.x, e.clientY - o.y);
      if (was > 20 && now > 20) zoom -= Math.log(now / was) * 6;
      d.x = e.clientX; d.y = e.clientY; d.moved += 9; return;
    }
    d.x = e.clientX; d.y = e.clientY; d.moved += Math.abs(dx) + Math.abs(dy); lx += dx * k; ly += dy * k * 0.8;
  });
  const end = (e: PointerEvent): void => { const d = drags.get(e.pointerId); if (d && d.moved < 8) click = true; drags.delete(e.pointerId); held.delete('mouse'); up = true; };
  el.addEventListener('pointerup', end); el.addEventListener('pointercancel', end);
  el.addEventListener('wheel', (e) => { zoom += Math.sign(e.deltaY); e.preventDefault(); }, { passive: false });
  el.addEventListener('contextmenu', (e) => e.preventDefault());
  const self: Input = {
    stick: { x: 0, y: 0 }, enabled: true, get touch() { return touch; },
    press(k) { once.add(k); held.add(k); }, release(k) { held.delete(k); up = true; },
    read() {
      const c = idle(), dn = (...k: string[]): number => (k.some((q) => keys.has(q)) ? 1 : 0);
      c.mx = dn('KeyD', 'ArrowRight') - dn('KeyA', 'ArrowLeft') + self.stick.x; c.mz = dn('KeyW', 'ArrowUp') - dn('KeyS', 'ArrowDown') + self.stick.y;
      c.run = !!dn('ShiftLeft', 'ShiftRight') || held.has('run') || Math.hypot(self.stick.x, self.stick.y) > 0.92;
      c.jump = once.has('Space') || once.has('jump'); c.act = once.has('KeyE') || once.has('Enter') || once.has('act'); c.view = once.has('KeyV') || once.has('view'); c.hold = !!dn('KeyE', 'Space') || held.has('act') || held.has('jump') || held.has('mouse'); c.up = up;
      c.lookX = lx; c.lookY = ly; c.zoom = zoom; c.px = px; c.py = py; c.click = click; c.touch = touch;
      lx = ly = zoom = 0; click = up = false; once.clear();
      return self.enabled ? c : idle();
    },
  };
  return self;
}
