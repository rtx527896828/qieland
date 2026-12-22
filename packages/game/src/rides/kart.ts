// 糖霜卡丁车：六辆饼干车跑两圈。油门自己踩着，你管方向；弯里按住甩尾，攒够了松手窜出去；压上加速带也快。
import type { Instance } from '@dream/engine';
import { KART, KART_BEND, KART_HALF, RIDES, clamp, cross, mix, unit, wrap, type V3 } from '@qie/park';
import { basis, shift, type Puppet } from '../puppet';
import { PADS, createKartTrack } from '../world/kartTrack';
import { chain, ease, medal, put, seat, spin, type Ctx, type Ride } from './ride';

const LEN = KART.length, F = KART.frames, N = F.length, LAPS = 2, EDGE = KART_HALF - 0.62, R = 0.92, CHARGE = [0.6, 1.35] as const;
/** 走线：贴着弯心，前后抹匀 */
const LINE = Float32Array.from(F, (_, i) => { let s = 0; for (let k = -14; k <= 14; k++) s += KART_BEND[(i + k + N) % N]!; return clamp((s / 29) * 34, -2.1, 2.1); });
const NAMES = ['你', '玉米', '番茄', '萝卜', '牛油果', '西兰花'], WHO = ['', 'corn', 'tomato', 'radish', 'avocado', 'broccoli'], TOP = [12.7, 12.95, 12.5, 12.1, 11.7, 11.3], BODY = [0, 2, 0, 1, 2, 1] as const;
interface Kart { inst: Instance; wheels: Instance[]; doll: Puppet | null; x: number; z: number; yaw: number; dir: number; v: number; s: number; i: number; run: number; u: number; steer: number; boost: number; kick: number; lane: number; mood: number; roll: number; done: number; slide: number }

export async function kart(x: Ctx): Promise<Ride> {
  const gate = RIDES.kart, kinds = await Promise.all(['a', 'b', 'c'].map((n) => x.models.load(`rides/kart_${n}`))), wheel = await x.models.load('rides/kart_wheel'), stand = await x.models.load('rides/kart_stand');
  const { ground } = x.world; await createKartTrack(x.r, x.pal, x.models, ground, x.world, x.near);
  const karts: Kart[] = await Promise.all(NAMES.map(async (_, i) => ({ inst: put(x, kinds[BODY[i]!]!), wheels: [0, 1, 2, 3].map(() => put(x, wheel)), doll: i ? await x.crowd.doll(WHO[i]) : null, x: 0, z: 0, yaw: 0, dir: 0, v: 0, s: 0, i: 0, run: 0, u: 0, steer: 0, boost: 0, kick: 0, lane: 0, mood: i, roll: 0, done: 0, slide: 0 })));
  // 看台上的几位
  const sx = 159.2, sz = 143.4, sy = ground.at(sx, sz), base = chain(shift(sx, sy, sz, Math.PI / 2)), fans = await Promise.all(['fan00', 'fan11', 'fan20', 'fan10'].map(async (k) => ({ d: await x.crowd.doll(), m: chain(base, seat(stand, k)) })));
  const parked = karts.map(() => x.world.add({ x: 0, z: 0, r: 0.95, y0: 0, y1: -99, cam: false }));
  let riding = false, start = 0, t = 0, drift = 0, charge = 0, level = 0, camYaw = 0, shake = 0, place = 6, last = 0, spare = 0, n = 0, rocket = false, smooth = 0;
  const locate = (k: Kart): void => { let b = k.i, d = 1e9; for (let j = -14; j <= 14; j++) { const q = (k.i + j + N) % N, f = F[q]!, e = Math.hypot(f.p[0] - k.x, f.p[2] - k.z); if (e < d) { d = e; b = q; } } const f = F[b]!, along = (k.x - f.p[0]) * f.t[0] + (k.z - f.p[2]) * f.t[2], s = b * KART.step + along; let ds = s - k.s; if (ds > LEN / 2) ds -= LEN; if (ds < -LEN / 2) ds += LEN; k.run += ds; k.s = s; k.i = b; k.u = (k.x - f.p[0]) * f.r[0] + (k.z - f.p[2]) * f.r[2]; };
  const grid = (): void => karts.forEach((k, i) => { const slot = i === 0 ? 3 : i > 3 ? i : i - 1, s = -3.4 - slot * 2.5, f = KART.at(s), u = slot % 2 ? 1.75 : -1.75; Object.assign(k, { x: f.p[0] + f.r[0] * u, z: f.p[2] + f.r[2] * u, yaw: Math.atan2(f.t[0], f.t[2]), v: 0, i: Math.round((s + LEN) / KART.step) % N, s: s + LEN, run: s, steer: 0, boost: 0, kick: 0, lane: 0, done: 0, slide: 0 }); k.dir = k.yaw; locate(k); k.run = s; });
  const park = (on: boolean): void => karts.forEach((k, i) => { const b = parked[i]!; if (on) { const y = ground.at(k.x, k.z); Object.assign(b, { y0: y - 1, y1: y + 1.1 }); } else b.y1 = -99; });
  grid(); karts.forEach((k, i) => { const b = parked[i]!; x.world.blocks.splice(x.world.blocks.indexOf(b), 1); parked[i] = x.world.add({ ...b, x: k.x, z: k.z }); }); park(true);
  /** 往前开一步：转多快（弧度/秒）、想要多快、抓不抓地 */
  const roll = (k: Kart, turn: number, want: number, grip: number, dt: number): number => {
    k.boost = Math.max(0, k.boost - dt); const top = want + (k.boost > 0 ? k.kick : 0);
    k.v += (top - k.v) * (1 - Math.exp(-dt * (top > k.v ? (k.boost > 0 ? 5 : 1.15) : k.boost > 0 ? 0.4 : 1.6)));
    k.yaw += turn * dt; k.dir += wrap(k.yaw - k.dir) * (1 - Math.exp(-dt * grip)); k.slide = wrap(k.yaw - k.dir);
    k.x += Math.sin(k.dir) * k.v * dt; k.z += Math.cos(k.dir) * k.v * dt; k.roll += k.v * dt; locate(k);
    // 出了路沿：弹回来，车头顺着赛道，丢一截速度
    if (Math.abs(k.u) > EDGE) { const f = F[k.i]!, over = k.u - Math.sign(k.u) * EDGE, ty = Math.atan2(f.t[0], f.t[2]), off = wrap(k.dir - ty), hard = Math.abs(Math.sin(off)) * k.v; k.x -= f.r[0] * over; k.z -= f.r[2] * over; k.dir = ty - off * 0.25 * (Math.abs(off) < 1.5 ? 1 : 0); k.yaw += wrap(ty - k.yaw) * Math.min(1, dt * 7); k.v *= Math.max(0.55, 1 - hard * 0.055); return hard; }
    return 0;
  };
  const give = (k: Kart, kick: number, time: number): void => { k.kick = Math.max(k.boost > 0 ? k.kick : 0, kick); k.boost = Math.max(k.boost, time); };
  const drive = (k: Kart, i: number, dt: number): void => {
    k.mood -= dt; if (k.mood < 0) { k.mood = 1.5 + Math.random() * 2.5; k.lane = (Math.random() - 0.5) * 1.9; }
    let aim = LINE[(k.i + 11) % N]! + k.lane, bend = 0; for (let j = 0; j < 22; j += 3) bend = Math.max(bend, Math.abs(KART_BEND[(k.i + j) % N]!));
    for (const o of karts) if (o !== k) { const g = o.run - k.run; if (g > 0 && g < 5.5 && Math.abs(o.u - k.u) < 1.7 && o.v < k.v + 1) aim += o.u > k.u ? -1.9 : 1.9; } // 前面有车就绕
    aim = clamp(aim, -EDGE + 0.5, EDGE - 0.5);
    const f = F[(k.i + 11) % N]!, want = Math.atan2(f.p[0] + f.r[0] * aim - k.x, f.p[2] + f.r[2] * aim - k.z), d = wrap(want - k.yaw), gap = karts[0]!.run - k.run, help = riding ? clamp(1 + gap * 0.004, 0.87, 1.04) : 1;
    k.steer = ease(k.steer, clamp(-d * 2.4, -1, 1), dt, 9);
    roll(k, -k.steer * 2.5, k.done ? 8 : Math.min(TOP[i]! * help, Math.sqrt(14.6 / Math.max(0.03, bend))), 7, dt);
    for (const [s, u] of PADS) if (k.s > s && k.s < s + 5 && Math.abs(k.u - u) < 1.3) give(k, 3, 0.5);
  };
  const draw = (k: Kart, i: number, dt: number): void => {
    const sn = Math.sin(k.yaw), cs = Math.cos(k.yaw), y = (a: number, b: number): number => ground.at(k.x + sn * a - cs * b, k.z + cs * a + sn * b) + 0.06, f0 = y(0.75, 0), b0 = y(-0.75, 0), l0 = y(0, -0.7), r0 = y(0, 0.7);
    const f = unit([sn * 1.5, f0 - b0, cs * 1.5]), r = unit([-cs * 1.4, r0 - l0, sn * 1.4]), u = cross(r, f), hop = i === 0 && drift ? 0.02 : 0, m = basis([k.x, (f0 + b0) / 2 + hop, k.z], r, unit(u), f), tilt = clamp(k.steer * k.v * 0.006 + k.slide * 0.12, -0.13, 0.13), body = chain(m, shift(0, 0, 0, 0, k.boost > 0 ? -0.05 : 0, -tilt));
    k.inst.setMatrix(body);
    k.wheels.forEach((w, j) => { const q = kinds[0]!.meta.sockets![`w${j}`]!.p, left = q[0] < 0; w.setMatrix(chain(m, shift(q[0], q[1], q[2], (j < 2 ? -k.steer * 0.45 : 0) + (left ? Math.PI : 0)), spin('x', (left ? -1 : 1) * (k.roll / 0.36)))); });
    const d = i ? k.doll! : riding ? x.player.puppet : null; if (d) { d.act = k.done && i ? 'cheer' : 'sit'; d.update(dt, chain(body, seat(kinds[BODY[i]!]!, 'rider')), { tilt: clamp(k.steer * 0.22, -0.3, 0.3), look: -k.steer * 0.3 }); }
  };
  const ranks = (): Kart[] => [...karts].sort((a, b) => (a.done && b.done ? a.done - b.done : a.done ? -1 : b.done ? 1 : b.run - a.run));
  const end = { x: 160.4, z: 131, yaw: -Math.PI / 2 };
  return {
    id: 'kart', name: '糖霜卡丁车', verb: '上饼干车', at: [{ x: 161, z: 130.6, r: 3.4 }], help: 'A/D 转向（油门自己踩着）· 弯里按住 E / 空格 甩尾，松手窜出去 · 压黄箭头加速', exit: end,
    aid: () => { const k = karts[0]!, f = F[(k.i + 12) % N]!, u = LINE[(k.i + 12) % N]!, d = wrap(Math.atan2(f.p[0] + f.r[0] * u - k.x, f.p[2] + f.r[2] * u - k.z) - k.dir); let b = 0; for (let j = 2; j < 20; j += 2) { const q = KART_BEND[(k.i + j) % N]!; if (Math.abs(q) > Math.abs(b)) b = q; } return [-d, b, charge, k.steer, start]; },
    tick(dt) {
      n++; const far = Math.hypot(x.cam.eye[0] - 200, x.cam.eye[2] - 140), on = riding || far < 150;
      for (const k of karts) { k.inst.visible = on; for (const w of k.wheels) w.visible = on; if (k.doll) k.doll.inst.visible = on; } for (const q of fans) q.d.inst.visible = on; if (!on) return;
      const calm = riding ? 3 : far < 75 ? 3 : 12;
      if (n % calm === 0) fans.forEach((q, i) => { q.d.act = riding && (i + Math.floor(x.now() / 2)) % 3 ? 'cheer' : (i + Math.floor(x.now() / 5)) % 4 ? 'sit' : 'wave'; q.d.update(dt * calm, q.m); });
      if (!riding) { if (n % calm === 0) karts.forEach((k, i) => draw(k, i, dt * calm)); return; }
      if (start <= 0) for (let i = 1; i < 6; i++) drive(karts[i]!, i, dt);
      for (let i = 0; i < 6; i++) for (let j = i + 1; j < 6; j++) { const a = karts[i]!, b = karts[j]!, dx = b.x - a.x, dz = b.z - a.z, d = Math.hypot(dx, dz) || 1e-3; if (d >= R * 2) continue; const p = (R * 2 - d) / 2, nx = dx / d, nz = dz / d; a.x -= nx * p; a.z -= nz * p; b.x += nx * p; b.z += nz * p; const fa = Math.sin(a.dir) * nx + Math.cos(a.dir) * nz, dv = a.v - b.v; if (Math.abs(dv) > 1 && Math.abs(fa) > 0.6) { a.v -= dv * 0.35; b.v += dv * 0.35; } if (i === 0 && Math.abs(dv) > 1.6 && shake < 0.1) { x.sound.bump(0.45); shake = 0.35; } }
      karts.forEach((k, i) => { if (!k.done && k.run >= LAPS * LEN) k.done = t; draw(k, i, dt); });
    },
    stop() { riding = false; x.sound.song(null); drift = 0; grid(); park(true); },
    enter() { riding = true; start = 3.2; t = 0; drift = charge = level = shake = last = spare = smooth = 0; rocket = false; place = 4; park(false); grid(); camYaw = karts[0]!.yaw; x.hud.title('糖霜卡丁车', '两圈，前三名有章'); x.sound.song('coaster'); },
    step(dt, c) {
      const me = karts[0]!;
      if (start > 0) {
        const b = Math.ceil(start); start -= dt; if (Math.ceil(start) !== b) { x.hud.pop(start > 0 ? String(Math.ceil(start)) : '出发！'); x.sound.chime(start > 0 ? 0 : 7); }
        if (start < 0.45 && start > 0 && (c.act || c.jump)) rocket = true; if (start <= 0 && rocket) { give(me, 5, 1); x.hud.pop('弹射起步！'); x.sound.whoosh(); }
      } else {
        t += dt; smooth = ease(smooth, clamp(c.mx, -1, 1), dt, Math.abs(c.mx) > 0.05 ? 7 : 11); me.steer = smooth;
        // 甩尾：按住 + 打着方向才甩得起来，方向定了就锁住，松手看攒了多少
        if (!drift && c.hold && Math.abs(smooth) > 0.35 && me.v > 7.5) { drift = Math.sign(smooth); charge = 0; level = 0; x.sound.squeak(); }
        if (drift) {
          charge += dt * (0.55 + 0.6 * Math.max(0, smooth * drift)); const lv = charge > CHARGE[1] ? 2 : charge > CHARGE[0] ? 1 : 0; if (lv > level) { level = lv; x.sound.chime(lv * 3); }
          if (!c.hold || me.v < 5) { if (level) { give(me, level > 1 ? 5.6 : 3.8, level > 1 ? 1.15 : 0.7); x.hud.pop(level > 1 ? '大喷射！' : '小喷射'); x.sound.whoosh(); } drift = charge = level = 0; }
        }
        const turn = drift ? -drift * (1.4 + 1.0 * smooth * drift) : -smooth * 1.75 * clamp(me.v / 6) + (Math.abs(c.mx) < 0.1 ? clamp(wrap(Math.atan2(F[(me.i + 6) % N]!.t[0], F[(me.i + 6) % N]!.t[2]) - me.yaw), -0.6, 0.6) * 0.9 : 0), hard = roll(me, turn, TOP[0]! * (c.mz < -0.4 ? 0.35 : 1) - Math.abs(me.slide) * 1.1, drift ? 3.6 : 8.5, dt);
        if (hard > 3) { shake = Math.min(1, hard / 9); x.sound.bump(shake); if (drift) { drift = charge = level = 0; } }
        for (const [s, u] of PADS) if (me.s > s && me.s < s + 5 && Math.abs(me.u - u) < 1.5) { if (me.boost < 0.35) x.sound.whoosh(); give(me, 5, 0.75); }
      }
      // 尾气是糖粉；甩尾时轮子底下冒火星，颜色说明攒到哪一档
      const sn = Math.sin(me.yaw), cs = Math.cos(me.yaw), y = ground.at(me.x, me.z);
      if (Math.random() < dt * (me.boost > 0 ? 70 : 14)) for (const q of [-1, 1]) x.r.particles.emit({ position: [me.x - sn * 1.35 - cs * 0.27 * q, y + 0.6, me.z - cs * 1.35 + sn * 0.27 * q], velocity: [-sn * 2 + (Math.random() - 0.5), 0.5, -cs * 2 + (Math.random() - 0.5)], life: 0.55, size: me.boost > 0 ? 0.14 : 0.07, sizeEnd: 0.3, color: me.boost > 0 ? [1.8, 0.8, 1.1, 0.8] : [1, 0.95, 0.96, 0.4], colorEnd: [1, 0.9, 0.95, 0], shape: 'dot' });
      if (drift && Math.random() < dt * 90) { const q = drift, col: [number, number, number, number] = level > 1 ? [3, 1.2, 0.2, 1] : level ? [0.4, 1.4, 3, 1] : [1, 0.9, 0.8, 0.6]; x.r.particles.emit({ position: [me.x - sn * 0.7 + cs * 0.7 * q, y + 0.12, me.z - cs * 0.7 - sn * 0.7 * q], velocity: [-sn * 3 + cs * q * 2 + (Math.random() - 0.5) * 2, 1.2 + Math.random() * 1.6, -cs * 3 - sn * q * 2 + (Math.random() - 0.5) * 2], life: 0.35, size: 0.07, color: col, gravity: 6, additive: level ? 1 : 0, shape: 'dot' }); }
      const order = ranks(), rank = order.indexOf(me) + 1; if (rank !== place && start <= 0 && t - last > 0.6) { x.hud.pop(`第 ${rank} 名`, rank < place); place = rank; last = t; }
      const lap = clamp(Math.floor(me.run / LEN) + 1, 1, LAPS); x.hud.score(`第 ${rank} 名　第 ${lap} / ${LAPS} 圈${start > 0 ? '' : `　${t.toFixed(1)} 秒`}`);
      if (drift) x.hud.meter('松手喷出去', clamp(charge / 1.7), [CHARGE[1] / 1.7, 1]); else x.hud.meter(null);
      if (karts.filter((k) => k.done).length >= 5 || t > 115) spare += dt;
      if (me.done || spare > 4) {
        riding = false; x.sound.song(null); x.hud.meter(null); const ok = me.done > 0;
        x.hud.result({ ride: 'kart', name: '糖霜卡丁车', medal: ok ? medal(7 - rank, 4, 5, 6) : 0, lines: [ok ? `第 ${rank} 名，${me.done.toFixed(1)} 秒` : '没跑完，下回再来', ...order.slice(0, 3).map((k, i) => `${i + 1}. ${NAMES[karts.indexOf(k)]}${k.done ? `　${k.done.toFixed(1)} 秒` : ''}`)] }); return null;
      }
      camYaw += wrap(mix(me.dir, me.dir + wrap(me.yaw - me.dir) * 0.45, 1) - camYaw) * (1 - Math.exp(-dt * 6)); shake = Math.max(0, shake - dt * 2.6);
      const fast = clamp((me.v - 10) / 8), back = mix(4.7, 5.3, fast), e: V3 = [me.x - Math.sin(camYaw) * back, 0, me.z - Math.cos(camYaw) * back]; e[1] = Math.max(y + 2.35, ground.at(e[0], e[2]) + 1.5) + Math.sin(x.now() * 55) * shake * 0.12;
      return { eye: e, look: [me.x + Math.sin(camYaw) * 3.4, y + 0.85, me.z + Math.cos(camYaw) * 3.4], fov: mix(62, 78, fast), stiff: 16 };
    },
  };
}
