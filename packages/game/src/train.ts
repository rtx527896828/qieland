// 环岛小火车：一圈四站，到站停十几秒。随时上车看风景，下一站再下。
import { STATIONS, add, clamp, type Track, type V3 } from '@qie/park';
import { basis, type Puppet } from './puppet';
import { chain, posOf, put, seat, type Ctx, type Ride } from './rides/ride';

const GAPS = [0, 5, 9.6, 14.2], STOP = 13, SITS = [[1, 1], [3, 1], [3, 2], [1, 2], [1, 3]] as const;
export async function train(x: Ctx, track: Track): Promise<Ride & { inTown(): boolean }> {
  const [loco, coach] = await Promise.all(['train_loco', 'train_coach'].map((n) => x.models.load(`rides/${n}`)));
  const cars = GAPS.map((_, i) => ({ l: i ? coach! : loco!, inst: put(x, i ? coach! : loco!) })), riders: Puppet[] = await Promise.all(Array.from({ length: 5 }, () => x.crowd.doll()));
  const hulls = cars.map((c) => { const { min, max } = c.l.meta, b = { x: 0, z: 0, yaw: 0, y0: 0, y1: 0, hw: max[0], hd: (max[2] - min[2]) / 2 }; x.world.movers.push(b); return b; });
  // 每一站车头停在哪儿：站台中心对着车厢中间
  const stops = STATIONS.map((q) => { const p: [number, number] = [188 * Math.sin(q.a), 10 + 157 * Math.cos(q.a)]; let b = 0, d = 1e9; track.frames.forEach((f, i) => { const e = Math.hypot(f.p[0] - p[0], f.p[2] - p[1]); if (e < d) { d = e; b = i; } }); return { s: (b * track.step + 7) % track.length, name: q.name, x: p[0], z: p[1] }; });
  let s = stops[0]!.s, v = 0, rest = STOP, next = 1, riding = false, yaw = 0, pitch = 0.05, rode = 0, seen = 0, off: { x: number; z: number; yaw: number } = { x: 0, z: 0, yaw: 0 }, puff = 0;
  const to = (): number => (((stops[next]!.s - s) % track.length) + track.length) % track.length;
  const m = (i: number) => { const f = track.at(s - GAPS[i]!); return basis(f.p, f.r, f.u, f.t); };
  const here = (): number => (rest > 0 ? (next + stops.length - 1) % stops.length : -1);
  const plat = (i: number): { x: number; z: number; r: number } => { const q = STATIONS[i]!; return { x: 188 * Math.sin(q.a) - 3 * Math.sin(q.a), z: 10 + 157 * Math.cos(q.a) - 3 * Math.cos(q.a), r: 10 }; };
  const all = stops.map((_, i) => plat(i));
  return {
    id: 'train', name: '环岛小火车', verb: '上车', help: '拖动看风景 · 到站时按 E 下车', at: all,
    get exit() { return off; },
    inTown: () => rest > 0,
    tick(dt) {
      // 有人在前面的轨道上：拉笛、慢下来
      const ahead = track.at(s + 5), block = !riding && Math.hypot(ahead.p[0] - x.player.p[0], ahead.p[2] - x.player.p[2]) < 4.5;
      if (rest > 0) { rest -= dt; v = 0; if (rest <= 0) { x.sound.song(null); if (Math.hypot(posOf(m(0))[0] - x.player.p[0], posOf(m(0))[2] - x.player.p[2]) < 60 || riding) x.sound.whistle(); } }
      else { const left = to(), goal = block ? 0 : Math.min(8.2, Math.sqrt(2 * 0.9 * Math.max(0, left)) + 0.15); v += clamp(goal - v, -3 * dt, 1.1 * dt); s += v * dt; if (left < 0.25) { rest = STOP; next = (next + 1) % stops.length; seen++; if (riding) x.hud.title(stops[(next + stops.length - 1) % stops.length]!.name, '按 E 下车'); } }
      cars.forEach((c, i) => { const q = m(i); c.inst.setMatrix(q); Object.assign(hulls[i]!, { x: q[12]!, z: q[14]!, yaw: Math.atan2(q[8]!, q[10]!), y0: q[13]! - 0.6, y1: q[13]! + c.l.meta.max[1] }); });
      riders.forEach((p, i) => { p.act = 'sit'; p.update(dt, chain(m(SITS[i]![0]), seat(coach!, `rider${SITS[i]![1]}`)), { look: Math.sin(x.now() * 0.4 + i * 2) * 0.7 }); });
      puff -= dt * (0.6 + v * 0.35);
      if (puff < 0) { puff = 1; const c = posOf(chain(m(0), seat(loco!, 'chimney'))); smoke?.(c, v); }
    },
    stop() { riding = false; const f = track.at(s - 9.6), h = here(); if (h < 0) off = { x: f.p[0] - f.r[0] * 3.2 * Math.sign(f.r[0] * f.p[0] + f.r[2] * (f.p[2] - 10)), z: f.p[2] - f.r[2] * 3.2 * Math.sign(f.r[0] * f.p[0] + f.r[2] * (f.p[2] - 10)), yaw: Math.atan2(f.t[0], f.t[2]) }; else { const p = plat(h), a = STATIONS[h]!.a; off = { x: p.x, z: p.z, yaw: a + Math.PI }; } },
    enter(gate) { void gate; riding = true; rode = 0; seen = 0; yaw = 0; pitch = 0.05; x.hud.title('环岛小火车', here() >= 0 ? `现在停在${stops[here()]!.name}` : ''); },
    step(dt, c) {
      rode += v * dt; const w = m(2), q = chain(w, seat(coach!, 'rider0')), f = track.at(s - GAPS[2]!); x.player.puppet.act = 'sit'; x.player.puppet.update(dt, q, { look: clamp(yaw, -0.9, 0.9) });
      yaw -= c.lookX + c.mx * dt; pitch = clamp(pitch + c.lookY, -0.4, 0.7);
      const h = here(); x.hud.score(h >= 0 ? `${stops[h]!.name}　按 E 下车` : `下一站：${stops[next]!.name}`);
      if (c.act && h >= 0 && rode + rest > 0.5 && (rode > 1 || rest < STOP - 0.6)) { riding = false; const p = plat(h), a = STATIONS[h]!.a; off = { x: p.x - Math.sin(a) * 0.6, z: p.z - Math.cos(a) * 0.6, yaw: a + Math.PI }; if (rode > track.length * 0.9 || seen >= 4) x.hud.result({ ride: 'train', name: '环岛小火车', medal: 3, lines: ['坐满了一整圈'] }); return null; }
      const p = posOf(q), up: V3 = [0, 1, 0], dir: V3 = [f.t[0] * Math.cos(yaw) - f.r[0] * Math.sin(yaw), 0, f.t[2] * Math.cos(yaw) - f.r[2] * Math.sin(yaw)];
      const eye = add(add(p, up, 2.1 + pitch * 2.6), dir, -3.1);
      return { eye, look: add(add(p, up, 1.15), dir, 4), fov: 60, stiff: 0 };
    },
  };
}
/** 冒烟由外面接上（粒子） */
export let smoke: ((p: V3, v: number) => void) | null = null;
export const onSmoke = (f: typeof smoke): void => { smoke = f; };
