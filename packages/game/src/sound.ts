// 声音：环境声和各种小响动现场合成；背景音乐是几首曲子（public/audio/*.mp3，没有就不放）。
import { createAmbience, noise, open, sfx, tone, type Ambience, type Env } from '@dream/sound';

export type Song = 'day' | 'night' | 'parade' | 'coaster' | 'carousel';
export interface Sound {
  update(dt: number, env: () => Env): void;
  song(s: Song | null): void;
  mute(on: boolean): void;
  readonly muted: boolean;
  click(): void; coin(): void; good(): void; bad(): void; chime(n: number): void; fanfare(m: number): void; step(speed: number, hard: boolean): void; squeak(): void; bump(k: number): void; whistle(): void; shutter(): void; clack(): void; scream(): void; splash(): void; bang(d: number): void; cheer(): void; thud(): void; whoosh(): void;
}
export function createSound(base: string): Sound {
  let amb: Ambience | null = null, muted = false, now: Song | null = null;
  const songs = new Map<Song, HTMLAudioElement>(), up = new Set<HTMLAudioElement>();
  /** 每首从哪儿放到哪儿（秒，掐掉头尾的空白）、放多响 */
  const CUT: Record<Song, [from: number, to: number, loud: number]> = { day: [0, 116.2, 0.2], night: [0, 114.2, 0.42], parade: [0, 84.7, 0.34], coaster: [0, 73.2, 0.34], carousel: [1, 77, 0.34] };
  const load = (s: Song): void => { if (songs.has(s)) return; const a = new Audio(`${base}audio/${s}.mp3`); a.loop = true; a.volume = 0; a.preload = 'auto'; a.oncanplay = () => up.add(a); songs.set(s, a); };
  const ok = (): boolean => !muted && open() !== null;
  const scale = [523.25, 587.33, 659.25, 783.99, 880, 1046.5, 1174.66, 1318.51];
  const bell = (f: number, g: number, at = 0): void => { tone(f, g, 0.002, 0.7, at, 'sine'); tone(f * 2.76, g * 0.3, 0.001, 0.22, at, 'sine'); };
  return {
    get muted() { return muted; },
    update(dt, env) {
      if (!muted && open()) (amb ??= createAmbience({ music: false } as never)).update(dt, env);
      // 没有别的曲子要放时：白天一首，天黑以后一首
      let play = now; if (!play && !muted && open()?.[0].state === 'running') { const h = env().hour; load(play = h > 18.4 || h < 7 ? 'night' : 'day'); }
      for (const [k, a] of songs) { const to = !muted && k === play ? CUT[k][2] : 0; if (a.currentTime > CUT[k][1] || (to > 0 && a.currentTime < CUT[k][0])) a.currentTime = CUT[k][0]; a.volume = Math.min(1, Math.max(0, a.volume + Math.sign(to - a.volume) * Math.min(Math.abs(to - a.volume), dt * 0.3))); if (a.volume === 0 && !a.paused) a.pause(); else if (to > 0 && a.paused && up.has(a)) void a.play().catch(() => {}); }
    },
    song(s) {
      now = s;
      if (s) load(s);
    },
    mute(on) { muted = on; if (on) { amb?.update(0.1, () => ({ hour: 12, weather: 'clear', festival: false, town: 0, trees: 0, water: 0, people: 0, indoors: 1, height: 0 })); for (const a of songs.values()) a.pause(); void (open()?.[0].suspend()); } else void (open()?.[0].resume()); },
    click() { if (ok()) { tone(1200, 0.05, 0.001, 0.05); } },
    coin() { if (ok()) { bell(1318, 0.09); bell(1760, 0.09, 0.07); } },
    good() { if (ok()) { bell(784, 0.1); bell(1046, 0.1, 0.09); } },
    bad() { if (ok()) { tone(220, 0.12, 0.004, 0.22, 0, 'triangle', 0.7); } },
    chime(n) { if (ok()) bell(scale[((n % 8) + 8) % 8]!, 0.09); },
    fanfare(m) { if (ok()) [0, 2, 4, 5, ...(m > 1 ? [4, 5] : []), ...(m > 2 ? [6, 7] : [])].forEach((n, i) => { bell(scale[n]!, 0.12, i * 0.12); tone(scale[n]! / 2, 0.05, 0.01, 0.3, i * 0.12, 'triangle'); }); },
    step(v, hard) { if (ok()) { noise(hard ? 900 : 420, 0.9, 0.018 + v * 0.004, 0.002, 0.05); tone(hard ? 150 : 100, 0.02, 0.002, 0.05); } },
    squeak() { if (ok()) { tone(880 + Math.random() * 300, 0.045, 0.01, 0.12, 0, 'sine', 1.5); } },
    bump(k) { if (ok()) { tone(92, 0.4 * k, 0.002, 0.18, 0, 'sine', 0.6); noise(500, 0.8, 0.22 * k, 0.002, 0.09); tone(620, 0.05 * k, 0.004, 0.14, 0.03, 'sine', 1.6); } },
    whistle() { if (ok()) for (const at of [0, 0.5]) for (const f of [523, 659, 784]) { tone(f, 0.05, 0.05, 0.32 + at * 0.6, at, 'triangle', 0.97); } },
    shutter() { if (ok()) { noise(3200, 1, 0.14, 0.001, 0.03); noise(1800, 1, 0.12, 0.001, 0.04, 0.09); } },
    clack() { if (ok()) { noise(1500, 2, 0.06, 0.001, 0.03); tone(210, 0.05, 0.001, 0.04, 0, 'square', 0.8); } },
    scream() { if (ok()) for (let i = 0; i < 5; i++) tone(620 + Math.random() * 420, 0.022, 0.08, 0.7 + Math.random() * 0.5, Math.random() * 0.25, 'triangle', 0.72 + Math.random() * 0.5); },
    splash() { if (ok()) { noise(900, 0.6, 0.3, 0.01, 0.5); } },
    bang(d) { if (ok()) sfx.bang(d); }, cheer() { if (ok()) sfx.cheer(); }, thud() { if (ok()) sfx.thud(); }, whoosh() { if (ok()) sfx.whoosh(); },
  };
}
