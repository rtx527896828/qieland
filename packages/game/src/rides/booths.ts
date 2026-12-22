// 三个摊位：套圈（瞄准、蓄力）、打萝卜（眼疾手快）、抓娃娃（吊钩会晃，等它稳了再放）。
import { BOOTHS, clamp, dot, sub, type V3 } from '@qie/park';
import type { View } from '../camera';
import { HATS } from '../crowd';
import { apply, pose, shift, type Puppet } from '../puppet';
import { store, type SaveData } from '../save';
import { chain, ease, frameOf, medal, posOf, put, seat, spin, type Ctx, type Ride } from './ride';

/** 套圈用的圈比铜环大一号 */
const RING = Float32Array.of(1.4, 0, 0, 0, 0, 1.4, 0, 0, 0, 0, 1.4, 0, 0, 0, 0, 1);
const front = (i: { x: number; z: number; yaw: number }, d: number): { x: number; z: number; yaw: number } => ({ x: i.x + Math.sin(i.yaw) * d, z: i.z + Math.cos(i.yaw) * d, yaw: i.yaw });
/** 画面上指着的点离哪个最近（像素坐标由相机算） */
function pick(x: Ctx, pts: V3[], px: number, py: number): number {
  const { eye } = x.cam, f = x.cam.forward, right: V3 = [-f[2], 0, f[0]], l = Math.hypot(right[0], right[2]) || 1, r: V3 = [right[0] / l, 0, right[2] / l];
  const up: V3 = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]], t = Math.tan((x.cam.fov * Math.PI) / 360), asp = innerWidth / innerHeight;
  let best = 0, bd = 1e9;
  pts.forEach((p, i) => { const d = sub(p, eye), z = dot(d, f), a = dot(d, r) / z / t / asp, b = dot(d, up) / z / t, e = Math.hypot((a - px) * asp, b - py); if (e < bd) { bd = e; best = i; } });
  return best;
}

export async function ringToss(x: Ctx): Promise<Ride> {
  const item = BOOTHS.ring, base = frameOf(x, item), booth = await x.models.load('street/booth_ring'), hoop = await x.models.load('rides/brass_ring');
  const necks = Array.from({ length: 9 }, (_, i) => apply(chain(base, seat(booth, `bottle${i}`)), [0, 0.3, 0])), won = new Set<number>(), rings: { i: ReturnType<typeof put>; p: V3; v: V3; live: boolean; tilt: number; /** 平着转 */ spin: number }[] = [];
  let left = 0, yaw = 0, pitch = 0, power = 0, charging = false, clock = 0, playing = false, points = 0, lag = 0;
  const stand = front(item, 3.4), WORTH = [1, 1, 1, 2, 2, 2, 3, 3, 3], eye = (): V3 => apply(base, [0, 1.75, 3.5]);
  const aim = (): V3 => { const c = Math.cos(pitch), s = apply(base, [0, 0, 0]), q = apply(base, [-Math.sin(yaw) * c, Math.sin(pitch), -Math.cos(yaw) * c]); return sub(q, s); };
  const start = (w: number): { p: V3; v: V3 } => { const d = aim(), v = 2.6 + w * 4.8, e = eye(); return { p: [e[0] + d[0] * 0.5, e[1] - 0.35, e[2] + d[2] * 0.5], v: [d[0] * v, d[1] * v + 1.5, d[2] * v] }; };
  const catches = (p: V3, vy: number): number => necks.findIndex((n, i) => !won.has(i) && vy < 0 && Math.abs(p[1] - n[1]) < 0.12 && Math.hypot(p[0] - n[0], p[2] - n[2]) < 0.22);
  /** 用这么大劲扔会飞成什么样、套中哪个（-1 = 套不中） */
  const fly = (w: number): { path: V3[]; hit: number } => {
    const { p, v } = start(w), path: V3[] = [];
    for (let k = 0; k < 90; k++) { v[1] -= 9.81 / 60; for (let j = 0; j < 3; j++) p[j]! += v[j]! / 60; if (k % 3 === 2) path.push([...p]); const hit = catches(p, v[1]); if (hit >= 0) return { path, hit }; if (p[1] < necks[0]![1] - 0.5) break; }
    return { path, hit: -1 };
  };
  return {
    id: 'ring', name: '套圈摊', verb: '买一把圈', at: [{ ...front(item, 3.6), r: 2.2 }], help: '拖动瞄准 · 按住 E / 空格 蓄力，光点变绿时松开', exit: stand,
    tick(dt) {
      lag = Math.min(lag + dt, 0.2); const n = Math.floor(lag * 60); lag -= n / 60; // 固定步长：和预测的光点走同一条线
      for (const q of rings) {
        for (let k = 0; k < n && q.live; k++) {
          q.v[1] -= 9.81 / 60; q.p = [q.p[0] + q.v[0] / 60, q.p[1] + q.v[1] / 60, q.p[2] + q.v[2] / 60]; q.tilt *= 0.985; q.spin += 0.2;
          const hit = catches(q.p, q.v[1]);
          if (hit >= 0) { won.add(hit); q.live = false; q.p = [necks[hit]![0], necks[hit]![1] - 0.2, necks[hit]![2]]; q.tilt = 0.1; points += WORTH[hit]!; x.sound.coin(); x.hud.pop(`套中！+${WORTH[hit]}`); }
          else if (q.p[1] < base[13]! + 0.4 + (q.p[1] < necks[0]![1] - 0.5 ? 0 : 0) || Math.hypot(q.p[0] - item.x, q.p[2] - item.z) > 9) { q.live = false; x.sound.clack(); if (playing) x.hud.pop('没套住', false); }
        }
        q.i.setMatrix(chain(pose(q.p, q.spin), spin('z', Math.PI / 2 + q.tilt * Math.cos(q.spin * 1.7)), RING));
      }
    },
    stop() { playing = false; charging = false; },
    // 远的先套：该偏到哪儿、抬多高、使多大劲
    aid() {
      const i = [6, 7, 8, 3, 4, 5, 0, 1, 2].find((q) => !won.has(q)) ?? 0, was = [yaw, pitch] as const, e = eye(), n = necks[i]!, c = apply(base, [0, 0, 0]), f = sub(apply(base, [0, 0, -1]), c), g = sub(apply(base, [-1, 0, 0]), c), v = sub(n, e);
      let best = [0, 0, 0, 0]; const to = Math.atan2(dot(v, g), dot(v, f));
      for (let p = 0.6; p > 0 && !best[3]; p -= 0.05) for (let w = 0; w <= 1; w += 0.01) { yaw = to; pitch = p; if (fly(w).hit === i) { let k = w; while (k < 1 && fly(k + 0.01).hit === i) k += 0.01; best = [to - was[0], p - was[1], (w + k) / 2, 1]; break; } }
      [yaw, pitch] = was; return [...best, clock];
    },
    enter() { for (const q of rings) x.r.removeInstance(q.i); rings.length = 0; won.clear(); left = 8; points = 0; yaw = 0; pitch = 0.46; power = 0; clock = 0; playing = true; x.hud.title('套圈摊', '八个圈，越远越值钱'); },
    step(dt, c) {
      yaw = clamp(yaw - c.lookX * 0.45 - c.mx * dt * 0.4, -0.6, 0.6); pitch = clamp(pitch - c.lookY * 0.45 + c.mz * dt * 0.3, -0.1, 0.6);
      if (left > 0 && c.hold && clock <= 0) { charging = true; power = Math.min(1, power + dt * 0.5);
        // 画出这一下会落到哪儿：一串小光点，套得中就变绿
        const { path, hit } = fly(power), ok = hit >= 0;
        path.forEach((p, k) => x.r.particles.emit({ position: p, velocity: [0, 0, 0], life: 0.05, size: ok ? 0.036 : k === path.length - 1 ? 0.04 : 0.024, color: ok ? [0.35, 2, 0.5, 1] : [1.6, 1.35, 0.8, 0.95], shape: 'dot' }));
      }
      else if (charging) {
        charging = false; left--; clock = 0.5; const o = start(power);
        rings.push({ i: put(x, hoop), p: o.p, v: o.v, live: true, tilt: 0.3, spin: 0 }); power = 0; x.sound.whoosh();
      }
      clock -= dt; x.hud.meter('力道', power); x.hud.score(`圈 ${left}　得分 ${points}`);
      if (left === 0 && clock < -1.8) { playing = false; x.hud.result({ ride: 'ring', name: '套圈摊', medal: medal(points, 2, 5, 9), lines: [`套中 ${won.size} 个，${points} 分`] }); return null; }
      const e = eye(), d = aim(); x.player.puppet.act = 'idle'; x.player.puppet.update(dt, pose(apply(base, [0.9, 0, 3.3]), item.yaw + Math.PI + yaw * 0.5));
      return { eye: e, look: [e[0] + d[0] * 4, e[1] - 0.75 + (d[1] - 0.44) * 2, e[2] + d[2] * 4], fov: 58, stiff: 14 };
    },
  };
}

export async function whack(x: Ctx): Promise<Ride> {
  const item = BOOTHS.whack, base = frameOf(x, item), [booth, radish, mallet] = await Promise.all(['booth_whack', 'whack_radish', 'whack_mallet'].map((n) => x.models.load(`street/${n}`)));
  const at = Array.from({ length: 9 }, (_, i) => chain(base, seat(booth!, `hole${i}`))), tops = at.map((m) => apply(m, [0, 0.35, 0]));
  const pop = at.map(() => ({ i: put(x, radish!), h: 0, up: 0, hit: 0, bad: false })), hammer = put(x, mallet!); hammer.visible = false;
  let playing = false, t = 0, next = 0, score = 0, combo = 0, best = 0, sel = 4, swing = 0, lastP = [0, 0], wait = 0;
  const TIME = 40, eye = apply(base, [0, 3.05, 3.1]), look = apply(base, [0, 0.95, 0]);
  return {
    id: 'whack', name: '打萝卜', verb: '拿起锤子', at: [{ ...front(item, 2.4), r: 2 }], help: '点冒出来的萝卜 · 或方向键选洞、E / 空格 敲', exit: front(item, 2.3),
    tick(dt) {
      if (!playing) { next -= dt; if (next < 0) { next = 0.8; pop[Math.floor(Math.random() * 9)]!.up = 1.1; } }
      pop.forEach((p, i) => { p.up = Math.max(0, p.up - dt); p.hit = Math.max(0, p.hit - dt); p.h = ease(p.h, p.up > 0 && p.hit === 0 ? 1 : 0, dt, p.hit > 0 ? 30 : 13); p.i.setMatrix(chain(at[i]!, shift(0, (p.h - 1) * 0.86, 0, Math.sin(x.now() * 6 + i) * 0.35 * p.h, 0, Math.sin(x.now() * 9 + i) * 0.1), Float32Array.of(1, 0, 0, 0, 0, p.hit > 0 ? 0.6 : 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1))); });
    },
    stop() { playing = false; hammer.visible = false; },
    enter() { playing = true; t = score = combo = best = 0; next = 1.4; hammer.visible = true; pop.forEach((p) => (p.up = 0)); x.hud.title('打萝卜', '四十秒，手要快'); },
    step(dt, c) {
      t += dt; next -= dt; swing = Math.max(0, swing - dt * 5); wait -= dt;
      const hard = clamp(t / TIME);
      if (next < 0 && t < TIME - 1) { next = 0.72 - hard * 0.38; const free = pop.map((p, i) => [p, i] as const).filter(([p]) => p.up === 0 && p.h < 0.1); const q = free[Math.floor(Math.random() * free.length)]; if (q) q[0].up = 1.15 - hard * 0.5; }
      if (c.px !== lastP[0] || c.py !== lastP[1]) { sel = pick(x, tops, c.px, c.py); lastP = [c.px, c.py]; }
      if (wait < 0 && (c.mx || c.mz)) { wait = 0.16; const row = Math.floor(sel / 3), col = sel % 3; sel = clamp(row + Math.round(c.mz), 0, 2) * 3 + clamp(col + Math.round(c.mx), 0, 2); } else if (!c.mx && !c.mz) wait = 0;
      if (c.act || c.jump || c.click) {
        swing = 1; const p = pop[sel]!; x.sound.thud();
        if (p.h > 0.45 && p.hit === 0) { p.hit = 0.35; p.up = 0; combo++; best = Math.max(best, combo); score += 10 + Math.min(10, combo); x.sound.squeak(); x.hud.pop(combo > 4 ? `连击 ×${combo}` : '咚！'); } else { combo = 0; }
      }
      const s = apply(at[sel]!, [0, 0.62 - Math.sin(Math.min(1, 1 - swing) * Math.PI) * 0 , 0]); hammer.setMatrix(chain(pose([s[0], s[1], s[2]], item.yaw), shift(0.3, -0.1 + (swing > 0 ? 0 : 0.35), 0.75, 0, -0.35 - swing * 1.1)));
      x.player.puppet.act = swing > 0.3 ? 'jump' : 'idle'; x.player.puppet.update(dt, pose(apply(base, [-2.7, 0, 1.2]), item.yaw + Math.PI + 0.6));
      x.hud.score(`${score} 分　${Math.max(0, Math.ceil(TIME - t))} 秒`);
      if (t > TIME) { playing = false; hammer.visible = false; x.hud.result({ ride: 'whack', name: '打萝卜', medal: medal(score, 250, 450, 650), lines: [`${score} 分`, `最长连击 ${best}`] }); return null; }
      return { eye, look, fov: 48, stiff: 10 };
    },
  };
}

export async function claw(x: Ctx, save: SaveData): Promise<Ride> {
  const item = BOOTHS.claw, base = frameOf(x, item), [booth, head, prong] = await Promise.all(['booth_claw', 'claw_head', 'claw_prong'].map((n) => x.models.load(`street/${n}`)));
  const rail = posOf(chain(shift(0, 0, 0), seat(booth!, 'rail'))), top = put(x, head!), fingers = [0, 1, 2].map(() => put(x, prong!));
  const rope = x.r.addStatic(x.r.createMesh({ name: 'rope', positions: new Float32Array([-0.012, 0, 0, 0.012, 0, 0, 0.012, 1, 0, -0.012, 1, 0, 0, 0, -0.012, 0, 0, 0.012, 0, 1, 0.012, 0, 1, -0.012]), normals: new Float32Array(Array.from({ length: 8 }, () => [0, 0, 1]).flat()), uvs: new Float32Array(16), indices: new Uint32Array([0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2, 4, 5, 6, 4, 6, 7, 4, 6, 5, 4, 7, 6]), submeshes: [{ material: 0, start: 0, count: 24 }], bounds: { min: [-0.02, 0, -0.02], max: [0.02, 1, 0.02] } }, [x.r.createMaterial({ name: 'rope', kind: 'pbr', baseColor: [0.4, 0.4, 0.42, 1], roughness: 0.5, outline: false })]));
  const kinds = ['eggplant', 'tomato', 'avocado', 'carrot', 'mushroom', 'pea', 'croissant', 'onion', 'pumpkin'];
  const toys = await Promise.all(kinds.map(async (k, i) => { const d: Puppet = await x.crowd.doll(k, false); d.scale = 0.36; const a = i * 2.4, q = i === 0 ? 0.25 : 0.45 + (i % 3) * 0.17; return { d, x: Math.cos(a) * q, z: Math.sin(a) * q, y: 0, yaw: a, held: false, gone: false, home: [Math.cos(a) * q, Math.sin(a) * q] as const }; }));
  const floor = posOf(seat(booth!, 'floor'))[1], H = rail[1] - floor, LIM = 0.86;
  let cx = 0, cz = 0, vx = 0, vz = 0, ax = 0, az = 0, wx = 0, wz = 0, drop = 0, open = 1, mode: 'move' | 'down' | 'grab' | 'up' | 'carry' | 'off' = 'off', tries = 0, clock = 0, grip = 0, got = 0, prize: string | null = null, idle = 0;
  const hang = (): V3 => [cx + Math.sin(ax) * (0.35 + drop), rail[1] - 0.35 - drop * Math.cos(Math.hypot(ax, az)), cz + Math.sin(az) * (0.35 + drop)];
  return {
    id: 'claw', name: '抓娃娃', verb: '投一枚币', at: [{ ...front(item, 2.7), r: 2 }], help: 'WASD 挪爪子，等它不晃了按 E / 空格 放下去 · 抓到送帽子', exit: front(item, 2.6),
    tick(dt) {
      if (mode === 'off') { idle += dt; cx = ease(cx, Math.sin(idle * 0.4) * 0.5, dt, 1); cz = ease(cz, Math.cos(idle * 0.3) * 0.4, dt, 1); }
      const p = hang(), m = chain(base, shift(p[0], p[1], p[2], 0, az * 0.8, -ax * 0.8)); top.setMatrix(m);
      fingers.forEach((f, i) => f.setMatrix(chain(m, seat(head!, `prong${i}`), shift(0, 0, 0, 0, -0.15 - open * 0.62))));
      const a = apply(base, [cx, rail[1], cz]), b = apply(m, [0, 0, 0]), d = sub(a, b), L = Math.hypot(...d); rope.setMatrix([1, 0, 0, 0, d[0], d[1], d[2], 0, 0, 0, 1, 0, b[0], b[1], b[2], 1]); void L;
      for (const t of toys) {
        if (t.held) { t.x = p[0]; t.z = p[2]; t.y = p[1] - floor - 0.66; } else if (t.y > 0) t.y = Math.max(0, t.y - dt * 3);
        t.d.act = t.held ? 'jump' : 'idle'; if (Math.hypot(x.cam.eye[0] - item.x, x.cam.eye[2] - item.z) < 45) t.d.update(dt, chain(base, shift(t.x, floor + t.y, t.z, t.yaw, t.held ? 0.3 : 0)));
      }
    },
    stop() { mode = 'off'; },
    enter() { mode = 'move'; tries = 3; got = 0; prize = null; drop = 0; open = 1; cx = cz = 0; for (const t of toys) { t.x = t.home[0]; t.z = t.home[1]; t.y = 0; t.held = t.gone = false; } x.hud.title('抓娃娃', '三次机会'); },
    step(dt, c) {
      clock -= dt; const gas = mode === 'move' ? 1 : 0, px = vx, pz = vz;
      vx = ease(vx, c.mx * 0.75 * gas, dt, 6); vz = ease(vz, -c.mz * 0.75 * gas, dt, 6); cx = clamp(cx + vx * dt, -LIM, LIM); cz = clamp(cz + vz * dt, -LIM, LIM);
      // 吊钩是个摆：急停急转就晃
      const G = 9.81 / (0.7 + drop); wx += (-G * ax - (vx - px) / Math.max(dt, 1e-3) * 0.55 - wx * 1.1) * dt; wz += (-G * az - (vz - pz) / Math.max(dt, 1e-3) * 0.55 - wz * 1.1) * dt; ax = clamp(ax + wx * dt, -0.7, 0.7); az = clamp(az + wz * dt, -0.7, 0.7);
      const p = hang();
      if (mode === 'move' && (c.act || c.jump)) { mode = 'down'; tries--; x.sound.clack(); }
      else if (mode === 'down') { drop += dt * 0.85; if (drop > H - 0.95) { mode = 'grab'; clock = 0.6; } }
      else if (mode === 'grab') { open = ease(open, 0, dt, 7); if (clock < 0) { let best = 0.24, hit: (typeof toys)[number] | null = null; for (const t of toys) { if (t.gone) continue; const d = Math.hypot(t.x - p[0], t.z - p[2]); if (d < best) { best = d; hit = t; } } if (hit) { hit.held = true; grip = 1.15 - best * 5; } mode = 'up'; } }
      else if (mode === 'up') { drop = Math.max(0, drop - dt * 0.7); const h = toys.find((t) => t.held); if (h) { grip -= dt * (0.12 + Math.hypot(ax, az) * 0.6); if (grip < 0) { h.held = false; x.hud.pop('滑掉了！', false); x.sound.bad(); } } if (drop === 0) mode = 'carry'; }
      else if (mode === 'carry') { cx = ease(cx, -0.75, dt, 2.2); cz = ease(cz, 0.8, dt, 2.2); if (Math.hypot(cx + 0.75, cz - 0.8) < 0.06) { open = 1; const h = toys.find((t) => t.held); if (h) { h.held = false; h.gone = true; got++; h.x = -0.75; h.z = 1.6; x.sound.fanfare(1); const pool = HATS.filter((n) => !save.hats.includes(n)); if (pool.length) { prize = pool[Math.floor(Math.random() * pool.length)]!; save.hats.push(prize); store(save); } x.hud.pop(prize ? '抓到了！送你一顶帽子' : '抓到了！'); } mode = 'move'; clock = 1.4; } }
      x.player.puppet.act = got ? 'cheer' : 'idle'; x.player.puppet.update(dt, pose(apply(base, [1.9, 0, 2.2]), item.yaw + Math.PI + 0.4));
      x.hud.score(`还能抓 ${tries} 次　抓到 ${got} 只`);
      if (mode === 'move' && tries === 0 && clock < 0) { mode = 'off'; x.hud.result({ ride: 'claw', name: '抓娃娃', medal: Math.min(3, got) as 0 | 1 | 2 | 3, lines: [`三次抓到 ${got} 只`, ...(prize ? ['帽子放进衣柜了'] : [])] }); return null; }
      const v: View = { eye: apply(base, [0.35 + cx * 0.25, 2.35, 3.7]), look: apply(base, [cx * 0.35, 1.72, 0]), fov: 44, stiff: 8 };
      return v;
    },
  };
}
