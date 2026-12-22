// 碰碰车抢皇冠：八辆车一顶冠，谁戴着谁得分；被撞狠了冠就飞到撞人的那辆头上。
import { RIDES, clamp, mix, wrap, type V3 } from '@qie/park';
import { apply, pose, shift, type Puppet } from '../puppet';
import { chain, frameOf, put, seat, type Ctx, type Ride } from './ride';

const HW = 12.1, HD = 8.1, TIME = 70, R = 0.98;
interface Car { inst: ReturnType<typeof put>; l: Awaited<ReturnType<Ctx['models']['load']>>; doll: Puppet | null; x: number; z: number; yaw: number; vx: number; vz: number; score: number; aim: number; mood: number; hit: number; name: string }
export async function bumper(x: Ctx): Promise<Ride> {
  const item = RIDES.bumper, base = chain(frameOf(x, item), shift(0, 0.25, 0));
  const kinds = await Promise.all(['eggplant', 'tomato', 'corn', 'pea'].map((n) => x.models.load(`rides/bumper_${n}`))), crownL = await x.models.load('hats/hat_crown');
  const names = ['你', '番茄', '玉米', '牛油果', '胡萝卜', '蘑菇', '萝卜', '南瓜'], who = ['', 'tomato', 'corn', 'avocado', 'carrot', 'mushroom', 'radish', 'pumpkin'];
  const cars: Car[] = await Promise.all(names.map(async (name, i) => ({ l: kinds[i % 4]!, inst: put(x, kinds[i % 4]!), doll: i ? await x.crowd.doll(who[i]) : null, x: ((i % 4) - 1.5) * 5, z: i < 4 ? 4.5 : -4.5, yaw: i < 4 ? Math.PI : 0, vx: 0, vz: 0, score: 0, aim: 0, mood: i * 1.3, hit: 0, name })));
  const crown = put(x, crownL);
  let king = 1, safe = 0, riding = false, t = 0, start = 0, camYaw = 0, shake = 0, reign = 0, longest = 0;
  const gx = item.x, gz = item.z + 12.4;
  const toKing = (): number => { const m = cars[0]!, k = cars[king]!; return wrap(Math.atan2(k.x + k.vx * 0.35 - m.x, k.z + k.vz * 0.35 - m.z) - m.yaw); };
  const drive = (c: Car, gas: number, turn: number, dt: number, top: number): void => {
    c.hit = Math.max(0, c.hit - dt);
    const f = [Math.sin(c.yaw), Math.cos(c.yaw)] as const, v = c.vx * f[0] + c.vz * f[1], side = c.vx * f[1] - c.vz * f[0];
    c.yaw += turn * dt * (1.4 + Math.min(1.6, Math.abs(v) * 0.5)) * (v < -0.3 ? -1 : 1);
    const nv = v + (gas * top - v) * (1 - Math.exp(-dt * (c.hit > 0 ? 0.6 : 2.2))), ns = side * Math.exp(-dt * (c.hit > 0 ? 1.4 : 5));
    c.vx = nv * Math.sin(c.yaw) + ns * Math.cos(c.yaw); c.vz = nv * Math.cos(c.yaw) - ns * Math.sin(c.yaw);
    c.x += c.vx * dt; c.z += c.vz * dt;
    if (Math.abs(c.x) > HW) { c.x = Math.sign(c.x) * HW; if (Math.abs(c.vx) > 1.5 && c === cars[0] && riding) { x.sound.bump(0.5); shake = 0.4; } c.vx *= -0.55; }
    if (Math.abs(c.z) > HD) { c.z = Math.sign(c.z) * HD; if (Math.abs(c.vz) > 1.5 && c === cars[0] && riding) { x.sound.bump(0.5); shake = 0.4; } c.vz *= -0.55; }
  };
  const steer = (c: Car, i: number, dt: number): void => {
    c.mood -= dt; if (c.mood < 0) { c.mood = 1.2 + Math.random() * 2; c.aim = (Math.random() - 0.5) * 2; }
    const k = cars[king]!; let tx: number, tz: number;
    if (i === king) { let bx = 0, bz = 0; for (const o of cars) if (o !== c) { const d = Math.hypot(c.x - o.x, c.z - o.z) || 1; bx += (c.x - o.x) / (d * d); bz += (c.z - o.z) / (d * d); } tx = c.x + bx * 9 - c.x * 0.35 + c.aim * 2; tz = c.z + bz * 9 - c.z * 0.5; } // 戴冠的往空处躲
    else if (i % 3 === 0 && !riding) { tx = Math.sin(x.now() * 0.4 + i) * 9; tz = Math.cos(x.now() * 0.5 + i * 2) * 6; }
    else { tx = k.x + k.vx * 0.5 + c.aim * 2.4; tz = k.z + k.vz * 0.5; }
    const want = Math.atan2(tx - c.x, tz - c.z), d = wrap(want - c.yaw), stuck = Math.abs(c.x) > HW - 0.6 || Math.abs(c.z) > HD - 0.6;
    drive(c, Math.abs(d) > 2.2 && stuck ? -0.7 : 0.9 - Math.min(0.5, Math.abs(d) * 0.25), clamp(d * 1.8, -1, 1), dt, riding ? 4.9 : 3);
  };
  return {
    id: 'bumper', name: '皇冠碰碰车', verb: '挑一辆车', at: [{ x: gx, z: gz, r: 3.2 }], help: 'W/S 前进后退 · A/D 打方向 · 撞上戴皇冠的把它抢过来', exit: { x: gx, z: gz, yaw: 0 },
    tick(dt) {
      safe = Math.max(0, safe - dt);
      const far = Math.hypot(x.cam.eye[0] - item.x, x.cam.eye[2] - item.z) > 120;
      if (!far) {
        cars.forEach((c, i) => { if (i || !riding) { if (start > 0) return; if (!i) { c.vx *= 0.9; c.vz *= 0.9; } else steer(c, i, dt); } });
        for (let i = 0; i < 8; i++) for (let j = i + 1; j < 8; j++) {
          const a = cars[i]!, b = cars[j]!, dx = b.x - a.x, dz = b.z - a.z, d = Math.hypot(dx, dz) || 1e-3;
          if (d >= R * 2) continue;
          const nx = dx / d, nz = dz / d, p = (R * 2 - d) / 2; a.x -= nx * p; a.z -= nz * p; b.x += nx * p; b.z += nz * p;
          const rel = (a.vx - b.vx) * nx + (a.vz - b.vz) * nz;
          if (rel <= 0) continue;
          const va = a.vx * nx + a.vz * nz, vb = -(b.vx * nx + b.vz * nz), k = rel * 0.92 + 0.8;
          a.vx -= nx * k; a.vz -= nz * k; b.vx += nx * k; b.vz += nz * k; a.hit = b.hit = 0.45;
          if ((i === 0 || j === 0) && riding) { x.sound.bump(clamp(rel / 6, 0.3, 1)); shake = clamp(rel / 6); }
          const thief = king === i && vb > va ? j : king === j && va > vb ? i : -1; // 冲得更猛的那个得手
          if (thief >= 0 && rel > 1.8 && safe === 0 && (start <= 0)) { king = thief; safe = 1.1; if (riding) { x.sound[thief === 0 ? 'coin' : 'squeak'](); if (thief === 0) x.hud.pop('皇冠到手！'); else if (i === 0 || j === 0) x.hud.pop('皇冠被抢走了', false); } }
        }
      }
      cars.forEach((c, i) => {
        const m = chain(base, pose([c.x, 0, c.z], c.yaw)); c.inst.setMatrix(m);
        const s = chain(m, seat(c.l, 'rider')), d = i ? c.doll! : riding ? x.player.puppet : null;
        if (d && !far) { d.act = 'sit'; d.update(dt, s, { tilt: clamp((c.vx * Math.cos(c.yaw) - c.vz * Math.sin(c.yaw)) * 0.12, -0.4, 0.4), lean: c.hit > 0 ? 0.6 : 0 }); }
        if (i === king) crown.setMatrix(d ? chain(d.socket('hat'), shift(0, 0.1 + safe * 0.5, 0, x.now() * 2 * safe), Float32Array.of(1.5, 0, 0, 0, 0, 1.5, 0, 0, 0, 0, 1.5, 0, 0, 0, 0, 1)) : chain(s, shift(0, 1.2, 0)));
      });
    },
    stop() { riding = false; x.sound.song(null); },
    aid: () => [king === 0 ? 0 : 1, toKing(), Math.hypot(cars[king]!.x - cars[0]!.x, cars[king]!.z - cars[0]!.z)],
    enter() {
      riding = true; t = 0; start = 3; reign = longest = 0; king = 1 + Math.floor(Math.random() * 7);
      cars.forEach((c, i) => { c.x = ((i % 4) - 1.5) * 5.4; c.z = i < 4 ? 5.4 : -5.4; c.yaw = i < 4 ? Math.PI : 0; c.vx = c.vz = c.score = 0; }); camYaw = cars[0]!.yaw;
      x.hud.title('皇冠碰碰车', '戴着皇冠才得分'); x.sound.song('parade');
    },
    step(dt, c) {
      const me = cars[0]!;
      if (start > 0) { const b = Math.ceil(start); start -= dt; if (Math.ceil(start) !== b) { x.hud.pop(start > 0 ? String(Math.ceil(start)) : '开撞！'); x.sound.chime(start > 0 ? 0 : 7); } }
      else { t += dt; drive(me, clamp(c.mz + (c.touch ? 0.0 : 0), -0.7, 1), clamp(-c.mx, -1, 1) * 1.15, dt, c.run ? 6.1 : 5.6); cars[king]!.score += dt; if (king === 0) { reign += dt; longest = Math.max(longest, reign); } else reign = 0; }
      // 车前一串金点指着戴皇冠的那辆
      if (king !== 0) { const k = cars[king]!, l = Math.hypot(k.x - me.x, k.z - me.z) || 1; for (let i = 0; i < 4; i++) { const q = 1.5 + i * 0.42; if (q > l - 1) break; x.r.particles.emit({ position: apply(base, [me.x + ((k.x - me.x) / l) * q, 0.95, me.z + ((k.z - me.z) / l) * q]), velocity: [0, 0, 0], life: 0.05, size: 0.15 - i * 0.022, color: [2.2, 1.5, 0.35, 0.95], shape: 'dot' }); } }
      const rank = 1 + cars.filter((q) => q !== me && q.score > me.score).length;
      x.hud.score(`戴冠 ${me.score.toFixed(1)} 秒　第 ${rank} 名　还剩 ${Math.max(0, Math.ceil(TIME - t))} 秒`);
      if (t > TIME) {
        riding = false; x.sound.song(null); const top = [...cars].sort((a, b) => b.score - a.score).slice(0, 3);
        x.hud.result({ ride: 'bumper', name: '皇冠碰碰车', medal: rank === 1 ? 3 : rank === 2 ? 2 : rank <= 4 ? 1 : 0, lines: [`第 ${rank} 名，戴冠 ${me.score.toFixed(1)} 秒`, ...top.map((q, i) => `${i + 1}. ${q.name}　${q.score.toFixed(1)}`)] });
        return null;
      }
      camYaw += wrap(me.yaw - camYaw) * (1 - Math.exp(-dt * 4)); shake = Math.max(0, shake - dt * 2.4);
      const w = chain(base, pose([me.x, 0, me.z], camYaw)), q = Math.sin(x.now() * 60) * shake * 0.12, e = apply(w, [q, 3, -4.9]), b = base;
      // 镜头留在场子里：贴墙时往里收
      const lx = clamp(e[0] - b[12]!, -HW - 0.6, HW + 0.6), lz = clamp(e[2] - b[14]!, -HD - 0.5, HD + 0.5), pull = Math.hypot(e[0] - b[12]! - lx, e[2] - b[14]! - lz);
      return { eye: [b[12]! + lx, e[1] + Math.min(1.1, pull * 0.35), b[14]! + lz], look: apply(w, [0, 0.9, mix(2.6, 1.2, clamp(pull / 3))]) as V3, fov: 64, stiff: 12 };
    },
  };
}
