// 椒火山漂流：船跟着水走，你管左右。捞漂着的小辣椒、躲木桩；从火山口冲下来，船头碰水的那一下压住，水花最大。
import type { Instance } from '@dream/engine';
import { FLUME, FLUME_MARKS as MK, RIDES, VOLCANO, clamp, mix, ss, type V3 } from '@qie/park';
import { basis, shift, type Puppet } from '../puppet';
import { createFlume } from '../world/flume';
import { chain, ease, medal, put, seat, type Ctx, type Ride } from './ride';

const LEN = FLUME.length, BOATS = 5, WIDE = 1.2, STEP = 0.05;
/** 水把船带着走：每一刻在哪儿。所有的船都照这张表走，隔开一样的时间就永远追不上 */
const PATH: { s: number; v: number }[] = (() => {
  const out: { s: number; v: number }[] = []; let s = MK.stop, v = 0.4;
  while (s < LEN + MK.stop && out.length < 4000) {
    out.push({ s, v });
    const slope = FLUME.at(s).t[1], q = s % LEN, lift = (q > MK.lift1[0] - 2 && q < MK.lift1[1]) || (q > MK.lift2[0] && q < MK.lift2[1]), left = LEN + MK.stop - s;
    if (lift) v += ((q > MK.lift2[0] ? 5.2 : 4.2) - v) * STEP * 1.6;
    else { const wet = q > MK.splash && q < MK.splash + 9 ? 1.5 : Math.abs(slope) < 0.12 ? 0.42 : 0.03, cruise = q > MK.crater - 6 && q < MK.top ? 2.6 : q > MK.splash ? 5.2 : 4.3; v += (-9.81 * slope * 0.9 - Math.max(0, v - cruise) * wet + Math.max(0, cruise - v) * 1.1) * STEP; }
    if (left < 9) v = Math.min(v, 0.5 + left * 0.42);
    v = Math.max(0.4, v); s += v * STEP;
  }
  return out;
})();
const TOUR = PATH.length * STEP, along = (t: number): { s: number; v: number } => { const k = (((t % TOUR) + TOUR) % TOUR) / STEP, i = Math.floor(k), a = PATH[i]!, b = PATH[Math.min(PATH.length - 1, i + 1)]!; return { s: mix(a.s, b.s, k - i), v: mix(a.v, b.v, k - i) }; };
/** 漂着的东西：沿水道多远、偏多少 */
const steep = (s: number): boolean => { const q = s % LEN; return (q > MK.lift1[0] - 6 && q < MK.lift1[1] + 4) || (q > MK.lift2[0] - 5 && q < MK.splash + 12); };
const FOOD: [s: number, u: number][] = [], LOGS: [s: number, u: number][] = [];
for (let s = MK.stop + 9, i = 0; s < LEN + MK.stop - 8; s += 2.35, i++) {
  if (steep(s)) continue;
  const u = clamp(1.5 * Math.sin(s * 0.105 + 0.6) + 0.35 * Math.sin(s * 0.31), -1.12, 1.12);
  if (i % 7 === 6) LOGS.push([s, u > 0 ? u - 1.3 : u + 1.3]); else FOOD.push([s, u]);
}

export async function flume(x: Ctx): Promise<Ride> {
  const item = RIDES.flume, [boat, pepper, log] = await Promise.all(['flume_boat', 'chili_float', 'log_float'].map((n) => x.models.load(`rides/${n}`)));
  for (const q of createFlume(x.r, x.pal, x.world.ground, x.near).posts) x.world.add({ x: q.x, z: q.z, r: 0.5, y0: -2, y1: q.y, cam: false });
  const boats = Array.from({ length: BOATS }, () => ({ inst: put(x, boat!), was: 0 })), dolls: Puppet[] = await Promise.all(Array.from({ length: BOATS * 2 - 2 }, () => x.crowd.doll()));
  const food = FOOD.map((q) => ({ q, i: put(x, pepper!), got: false })), logs = LOGS.map((q) => ({ q, i: put(x, log!), hit: 0 }));
  let clock = 0, riding = false, u = 0, w = 0, got = 0, bumps = 0, bonus = 0, tried = false, pressed = 0, view = 0, yaw = 0, spinA = 0, wet = 0, clack = 0, snap = false, smoke = 0, combo = 0, shown = true, look = 0;
  const gx = item.x + Math.sin(item.yaw) * 8.6, gz = item.z + Math.cos(item.yaw) * 8.6;
  /** 船的矩阵：s、横向偏多少、船头偏多少 */
  const frame = (s: number, side: number, turn: number, bob: number) => {
    const f = FLUME.at(s), l = Math.hypot(f.t[0], f.t[2]) || 1, r: V3 = [-f.t[2] / l, 0, f.t[0] / l], up: V3 = [-f.t[0] * f.t[1] / l, l, -f.t[2] * f.t[1] / l], p: V3 = [f.p[0] + r[0] * side, f.p[1] + bob, f.p[2] + r[2] * side];
    return { p, r, f, m: chain(basis(p, r, up, f.t), shift(0, 0, 0, turn, 0, side * 0.03)) };
  };
  const splash = (s: number, k: number): void => {
    const { f, r } = frame(s, 0, 0, 0);
    for (let i = 0; i < 90 * k; i++) { const q = Math.random() < 0.5 ? -1 : 1, a = Math.random(); x.r.particles.emit({ position: [f.p[0] + r[0] * q * (0.6 + a), f.p[1] + 0.1, f.p[2] + r[2] * q * (0.6 + a)], velocity: [r[0] * q * (1.5 + a * 4) + f.t[0] * (3 + Math.random() * 6), (3 + Math.random() * 6.5) * k, r[2] * q * (1.5 + a * 4) + f.t[2] * (3 + Math.random() * 6)], life: 0.9 + Math.random() * 0.8, size: 0.1 + Math.random() * 0.14, sizeEnd: 0.32, color: [0.86, 0.95, 1, 0.75], gravity: 9.8, shape: 'dot' }); }
  };
  const show = (on: boolean): void => { if (on !== shown) { shown = on; for (const q of food) q.i.visible = on && !q.got; for (const q of logs) q.i.visible = on; } };
  const target = (s: number): number => { const n = FOOD.find((q) => q[0] > s + 0.6); return n ? n[1] : 0; };
  return {
    id: 'flume', name: '椒火山漂流', verb: '上辣椒船', at: [{ x: gx, z: gz, r: 3.6 }], help: 'A/D 左右划，捞小辣椒、躲木桩 · 冲下来船头碰水时按 E / 空格', exit: { x: gx, z: gz + 0.8, yaw: item.yaw }, views: true,
    aid: () => { const { s } = along(clock); return [target(s) - u, w, tried ? 0 : (MK.splash - (s % LEN)) / Math.max(4, along(clock).v)]; },
    tick(dt) {
      clock += dt; const far = Math.hypot(x.cam.eye[0] - VOLCANO.x, x.cam.eye[2] - 60);
      // 火山口的烟：远处也看得见
      smoke -= dt; if (smoke < 0 && far < 480) { smoke = 0.55; x.r.particles.emit({ position: [VOLCANO.x + (Math.random() - 0.5) * 5, 29, VOLCANO.z + (Math.random() - 0.5) * 5], velocity: [0.9, 2.6, 0.3], life: 8, size: 2.4, sizeEnd: 7, color: [0.62, 0.52, 0.5, 0.5], colorEnd: [0.75, 0.7, 0.7, 0], drag: 0.1, fadeIn: 0.12, shape: 'dot', lit: 0.7 }); }
      show(riding || far < 95); if (far > 240 && !riding) return;
      boats.forEach((b, i) => {
        const { s, v } = along(clock + (i * TOUR) / BOATS), mine = i === 0 && riding, k = x.now() * 1.7 + i * 2, m = mine ? frame(s, u, yaw + spinA, Math.sin(k) * 0.03) : frame(s, Math.sin(s * 0.09 + i) * 0.7, Math.sin(k * 0.6) * 0.08, Math.sin(k) * 0.03);
        b.inst.setMatrix(m.m);
        const q = s % LEN; if (b.was < MK.splash && q >= MK.splash && q < MK.splash + 5 && far < 170) { splash(MK.splash + 1.5, mine ? 1.1 + bonus * 0.09 : 0.8); if (far < 90 || mine) x.sound.splash(); } b.was = q;
        if (i) for (const j of [0, 1]) { const d = dolls[i * 2 - 1 + j]; if (!d) continue; const wild = v > 8; d.act = wild ? 'cheer' : 'sit'; d.update(dt, chain(m.m, seat(boat!, `rider${j}`)), { tilt: Math.sin(k + j) * 0.06 }); }
        else { const d = dolls[0]!; d.act = 'sit'; d.update(dt, chain(m.m, seat(boat!, 'rider0')), { tilt: mine ? -w * 0.05 : 0 }); }
      });
      if (shown) {
        const bob = (inst: Instance, q: readonly [number, number], i: number, turn: number): void => { const f = frame(q[0], q[1], 0, Math.sin(x.now() * 2.2 + i) * 0.05); inst.setMatrix(chain(f.m, shift(0, 0, 0, turn))); };
        food.forEach((q, i) => { if (!q.got) bob(q.i, q.q, i, x.now() * 1.4 + i); }); logs.forEach((q, i) => { q.hit = Math.max(0, q.hit - dt); bob(q.i, q.q, i, 0.3 * Math.sin(i * 3 + x.now() * 0.7) + q.hit * 7); });
      }
    },
    stop() { riding = false; x.sound.song(null); x.player.puppet.inst.visible = dolls[0]!.inst.visible = true; for (const q of food) { q.got = false; q.i.visible = shown; } },
    enter() { riding = true; clock = 0; boats.forEach((b) => (b.was = 0)); u = w = got = bumps = bonus = yaw = spinA = wet = pressed = combo = look = 0; tried = snap = false; for (const q of food) { q.got = false; q.i.visible = true; } x.hud.title('椒火山漂流', '捞小辣椒，躲开木桩'); x.sound.song('coaster'); },
    step(dt, c) {
      const { s, v } = along(clock), q = s % LEN, f = FLUME.at(s), g = FLUME.at(s + 2.5), bend = Math.atan2(g.t[0], g.t[2]) - Math.atan2(f.t[0], f.t[2]), turn = Math.atan2(Math.sin(bend), Math.cos(bend));
      // 划水：转弯时水把船往外推
      const was = u; w += (c.mx * 7.5 + clamp((turn / 2.5) * v * v, -4, 4) * 0.6) * dt; w *= Math.exp(-dt * 2.6); u += w * dt;
      if (Math.abs(u) > WIDE) { u = Math.sign(u) * WIDE; if (Math.abs(w) > 1.5) x.sound.bump(0.35); w *= -0.35; }
      yaw = ease(yaw, clamp(-(u - was) / Math.max(dt, 1e-3) / Math.max(3, v), -0.5, 0.5), dt, 8); spinA *= Math.exp(-dt * 2.4);
      for (const k of food) if (!k.got && Math.abs(k.q[0] - s) < 0.9 && Math.abs(k.q[1] - u) < 0.72) { k.got = true; k.i.visible = false; got++; combo++; x.sound.chime(combo); if (combo % 6 === 0) x.hud.pop(`连捞 ×${combo}`); }
      for (const k of food) if (!k.got && s - k.q[0] > 1 && s - k.q[0] < 1 + v * dt * 1.5) combo = 0;
      for (const k of logs) if (k.hit === 0 && Math.abs(k.q[0] - s) < 1.2 && Math.abs(k.q[1] - u) < 0.95) { k.hit = 1.6; bumps++; combo = 0; spinA = 1.1 * Math.sign(u - k.q[1] || 1); w = Math.sign(u - k.q[1] || 1) * 2.6; x.sound.bump(0.8); x.hud.pop('撞上木桩 −2', false); }
      // 大落差
      const drop = clamp((q - MK.top) / (MK.splash - MK.top)), falling = drop > 0 && drop < 1;
      if (!snap && drop > 0.55 && falling) { snap = true; x.hud.flash(); x.sound.shutter(); x.hud.photo('', '从火山口冲下来'); } if (falling && drop < 0.1 && !pressed) { pressed = 1; x.sound.scream(); }
      if (falling && drop > 0.12 && !tried && (c.act || c.jump || c.click)) { tried = true; const off = Math.abs((MK.splash - q) / Math.max(4, v) - 0.06); bonus = off < 0.09 ? 10 : off < 0.18 ? 6 : off < 0.32 ? 3 : 0; x.hud.pop(bonus === 10 ? '正正好！大水花 +10' : bonus ? `压住了 +${bonus}` : '压早了', bonus > 0); if (bonus) x.sound.good(); else x.sound.bad(); }
      if (q > MK.splash && q < MK.splash + 14) wet = Math.min(1, wet + dt * 4); else wet = Math.max(0, wet - dt * 0.7);
      if ((q > MK.lift1[0] && q < MK.lift1[1]) || (q > MK.lift2[0] && q < MK.lift2[1])) { clack += dt * v; if (clack > 0.9) { clack = 0; x.sound.clack(); } }
      if (q > MK.crater - 6 && q < MK.top && Math.random() < dt * 40) x.r.particles.emit({ position: [VOLCANO.x + (Math.random() - 0.5) * 11, 26, VOLCANO.z + (Math.random() < 0.5 ? -1 : 1) * (2.6 + Math.random() * 3)], velocity: [0, 4 + Math.random() * 4, 0], life: 1.6, size: 0.07, color: [3, 0.9, 0.15, 1], colorEnd: [1.2, 0.1, 0, 0], gravity: 3, additive: 1, shape: 'dot' });
      if (v > 1.5 && Math.random() < dt * 26) { const e = frame(s - 1.6, u, 0, 0); x.r.particles.emit({ position: [e.p[0], e.p[1] + 0.03, e.p[2]], velocity: [(Math.random() - 0.5) * 0.8, 0.1, (Math.random() - 0.5) * 0.8], life: 0.9, size: 0.1, sizeEnd: 0.4, color: [0.9, 0.97, 1, 0.5], shape: 'dot' }); }
      const k = frame(s, u, yaw + spinA, Math.sin(x.now() * 1.7) * 0.03), d = x.player.puppet; d.act = falling && drop > 0.05 ? 'cheer' : 'sit'; d.update(dt, chain(k.m, seat(boat!, 'rider1')), { tilt: clamp(-w * 0.09, -0.35, 0.35) });
      const score = Math.max(0, got + bonus - bumps * 2);
      x.hud.score(`辣椒 ${score}`); if (falling) x.hud.meter('船头碰水时压住', drop, [0.86, 0.985]); else x.hud.meter(null);
      if (clock > TOUR - 0.4) {
        riding = false; x.sound.song(null);
        x.hud.result({ ride: 'flume', name: '椒火山漂流', medal: medal(score, 20, 34, 48), lines: [`捞到 ${got} / ${FOOD.length} 个小辣椒`, bonus === 10 ? '水花：满分' : bonus ? '水花：不小' : '水花：一般', ...(bumps ? [`撞了 ${bumps} 次木桩`] : [])] }); return null;
      }
      if (c.view) view = 1 - view;
      look = clamp(look - c.lookX, -1.2, 1.2); if (!c.lookX) look *= Math.exp(-dt * 1.2);
      // 镜头：船后上方；提升段抬高一点看得见前面，落差里压低往下看
      const t = FLUME.at(s + 3.5), cs = Math.cos(look), sn = Math.sin(look), dir: V3 = [f.t[0] * cs - k.r[0] * sn, f.t[1], f.t[2] * cs - k.r[2] * sn], fast = ss(5, 16, v), sh = wet * Math.sin(x.now() * 47) * 0.03;
      if (view === 1) { const m = chain(k.m, seat(boat!, 'rider0'), shift(0, 1.05, 0.35)), e: V3 = [m[12]!, m[13]!, m[14]!]; d.inst.visible = false; dolls[0]!.inst.visible = false; return { eye: e, look: [e[0] + dir[0] * 6, e[1] + dir[1] * 6 - 0.5, e[2] + dir[2] * 6], fov: mix(68, 82, fast), stiff: 0 }; }
      d.inst.visible = true; dolls[0]!.inst.visible = true;
      const back = mix(4.7, 5.4, fast), eye: V3 = [k.p[0] - dir[0] * back, k.p[1] - f.t[1] * back * 0.92 + 2.5 + sh, k.p[2] - dir[2] * back];
      return { eye, look: [mix(k.p[0] + dir[0] * 4, t.p[0], 0.4), mix(k.p[1] + f.t[1] * 4, t.p[1], 0.4) + 0.75, mix(k.p[2] + dir[2] * 4, t.p[2], 0.4)], fov: mix(60, 76, fast), stiff: 11 };
    },
  };
}
