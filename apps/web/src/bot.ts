// 自动玩家（tools/shots/play.mjs 用）：不画画面，一帧帧快进着玩一个项目，记下界面收到的东西。
import type { Game } from '@qie/game';
import type { Hud } from '@qie/game/hud';
import { idle, type Controls } from '@qie/game/player';

export function recorder(w: Record<string, unknown>): Hud {
  const s: Record<string, unknown> = {}; w['__hud'] = s;
  const put = (k: string) => (...a: unknown[]): void => { s[k] = a.length > 1 ? a : a[0]; };
  return { prompt: put('prompt'), title: put('title'), tip: put('tip'), pop(t, good = true) { ((s['pops'] ??= []) as unknown[]).push((good ? '+' : '-') + t); }, meter(label, v, zone) { s['label'] = label; s['v'] = v; s['zone'] = zone; }, score: put('score'), frame(on, label) { s['frame'] = on ? label : null; }, flash: () => {}, photo: put('photo'), result: put('result'), riding: put('riding') };
}
export async function simulate(g: Game, w: Record<string, unknown>, id: string, max: number, play: (s: Record<string, unknown>, t: number, c: Controls, g: Game) => void): Promise<unknown> {
  const s = w['__hud'] as Record<string, unknown>, dt = 1 / 40; for (const k of Object.keys(s)) delete s[k];
  g.leave(); await g.rides.find((q) => q.id === id)?.warm?.(); g.board(id); let t = 0, bad = 0;
  for (; t < max && g.riding; t += dt) { const c = idle(); play(s, t, c, g); w['__input'] = c; g.frame(dt); if (!g.cam.eye.every(Number.isFinite) || g.cam.eye[1] < g.world.ground.at(g.cam.eye[0], g.cam.eye[2]) + 0.05) bad++; }
  delete w['__input']; const pops = (s['pops'] as string[]) ?? [];
  return { id, t: Math.round(t), ended: !g.riding, result: s['result'], pops: pops.length, last: pops.slice(-3), under: bad, at: g.player.p.map((v) => Math.round(v * 10) / 10) };
}
