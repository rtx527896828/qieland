// 蒲公英滑翔：从塔顶的跳板跑出去，绕着整座岛飞一圈，穿花环、借热气往上抬，最后落在海上的靶子里。没有轨道，往哪飞都行。
import type { Instance } from '@dream/engine';
import { RAFT, RIDES, VOLCANO, clamp, cross, dot, mix, sub, unit, wrap, type V3 } from '@qie/park';
import { apply, basis, pose, shift, type Puppet } from '../puppet';
import { chain, ease, frameOf, medal, posOf, put, seat, type Ctx, type Ride } from './ride';

/** 花环：按次序穿，方向由前后两个定 */
const RINGS: readonly V3[] = [
  [-146, 34, 128], [-112, 30, 106], [-74, 26, 93], [-36, 23, 74], [0, 21, 52], [50, 31, 48], [98, 34, 52], [146, 34, 38], [172, 33, 4], [160, 40, -34], [116, 43, -50], [62, 41, -54], [0, 38, -44], [-56, 34, -50],
  [-102, 31, -44], [-150, 32, -22], [-206, 39, 6], [VOLCANO.x, 44, VOLCANO.z], [-284, 31, 88], [-280, 17, 128],
];
/** 往上冒的热气：中心、半径、从多高开始 */
const WARM = [{ x: 24, z: 50, r: 13, y: 3 }, { x: 170, z: -14, r: 13, y: 3 }, { x: -178, z: -8, r: 14, y: 3 }, { x: VOLCANO.x, z: VOLCANO.z, r: 15, y: 27 }] as const;
const OPEN = 4.1, DECK = 0.58, TIME = 120;

export async function glide(x: Ctx): Promise<Ride> {
  const item = RIDES.glide, base = frameOf(x, item), [tower, wing, ring, raft] = await Promise.all(['dandelion_tower', 'glider', 'sky_ring', 'target_raft'].map((n) => x.models.load(`rides/${n}`)));
  const start = posOf(chain(base, seat(tower!, 'launch'))), dir0 = Math.atan2(RINGS[0]![0] - start[0], RINGS[0]![2] - start[2]);
  const mine = put(x, wing!), float = put(x, raft!), hoops = RINGS.map((p, i) => { const a = RINGS[i - 1] ?? start, b = RINGS[i + 1] ?? [RAFT.x, 12, RAFT.z], d = unit(sub(b as V3, a)); return { i: put(x, ring!), p, d, got: false, gone: 0, m: basis(p, unit(cross(d, [0, 1, 0])), unit(cross(unit(cross(d, [0, 1, 0])), d)), d) }; });
  for (const h of hoops) h.i.visible = false;
  // 塔边上总有两只在盘旋
  const birds: { inst: Instance; d: Puppet; r: number; y: number; w: number; a: number }[] = await Promise.all([[24, 33, 0.2, 0], [36, 41, -0.15, 2]].map(async ([r, y, w, a]) => ({ inst: put(x, wing!), d: await x.crowd.doll(), r: r!, y: y!, w: w!, a: a! })));
  const ux = Math.sin(item.yaw), uz = Math.cos(item.yaw), gx = item.x + ux * 5.4, gz = item.z + uz * 5.4;
  let riding = false, t = 0, n = 0, p: V3 = [...start], yaw = 0, th = 0, bank = 0, v = 0, lift = 0, next = 0, got = 0, hops = 0, state: 'run' | 'fly' | 'done' = 'run', after = 0, landed = 0, why = '', view = 0, camYaw = 0, streak = 0, puff = 0, warm = 0, told = 0;
  const facing = (): V3 => [Math.sin(yaw) * Math.cos(th), Math.sin(th), Math.cos(yaw) * Math.cos(th)];
  const deckY = (): number => DECK + 0.09 * Math.sin(x.now() * 0.9);
  const frame = (q: V3, y: number, pit: number, roll: number): Float32Array => chain(pose(q, y), shift(0, 0, 0, 0, -pit, roll));
  const finish = (score: number, text: string): void => { state = 'done'; after = 0; landed = score; why = text; };
  const show = (on: boolean): void => { hoops.forEach((h, i) => { const d = Math.hypot(h.p[0] - x.cam.eye[0], h.p[2] - x.cam.eye[2]); h.i.visible = on && !h.got && i >= next - 1 && (i < next + 4 || d < 90); }); };
  return {
    id: 'glide', name: '蒲公英滑翔', verb: '背上叶子翼', at: [{ x: gx, z: gz, r: 3.6 }], help: 'A/D 转弯 · W 抬头 S 俯冲（俯冲攒速度，抬头换高度） · 穿花环，借白绒热气往上飘，最后落在海上的靶子里', exit: { x: gx + ux, z: gz + uz, yaw: item.yaw }, views: true,
    aid: () => { const q = RINGS[next] ?? [RAFT.x, 1.2, RAFT.z], d = sub(q as V3, p), l = Math.hypot(d[0], d[2]); return [wrap(Math.atan2(d[0], d[2]) - yaw), Math.atan2(d[1], l) - th, l, v, next]; },
    tick(dt) {
      n++; const far = Math.hypot(x.cam.eye[0] - item.x, x.cam.eye[2] - item.z), fr = Math.hypot(x.cam.eye[0] - RAFT.x, x.cam.eye[2] - RAFT.z);
      float.visible = fr < 420; if (float.visible && (n % 3 === 0 || state === 'done')) float.setMatrix(chain(shift(RAFT.x, deckY() - DECK, RAFT.z, 0.3, Math.sin(x.now() * 0.7) * 0.008, Math.cos(x.now() * 0.8) * 0.008)));
      const every = far < 110 ? 1 : 3; for (const b of birds) { b.inst.visible = far < 300; b.d.inst.visible = far < 190; if (far > 300 || n % every) continue; b.a += b.w * dt * every; const c = Math.cos(b.a), s = Math.sin(b.a), m = frame([item.x + s * b.r, item.y ?? 13 + b.y + Math.sin(b.a * 3) * 1.5, item.z + c * b.r], b.a + (b.w > 0 ? Math.PI / 2 : -Math.PI / 2), 0.03, b.w > 0 ? -0.28 : 0.28); b.inst.setMatrix(m); if (b.d.inst.visible) { b.d.act = 'sit'; b.d.update(dt * every, chain(m, seat(wing!, 'rider'))); } }
      if (!riding) { mine.visible = far < 170; if (mine.visible && n % 10 === 0) mine.setMatrix(chain(pose([start[0], start[1] + 0.62, start[2]], item.yaw))); return; }
      mine.visible = true; if (n % 2 === 0) show(true);
      // 热气：白绒绒往上飘，近处几根都看得见
      puff -= dt; if (puff < 0) { puff = 0.03; for (const w of WARM) { const d = Math.hypot(w.x - p[0], w.z - p[2]); if (d > 150) continue; const a = Math.random() * 6.28, q = Math.sqrt(Math.random()) * w.r * 0.8, y = Math.max(w.y, x.world.ground.at(w.x, w.z)) + Math.random() * 22; x.r.particles.emit({ position: [w.x + Math.cos(a) * q, y, w.z + Math.sin(a) * q], velocity: [-Math.sin(a) * 1.4, 6.5, Math.cos(a) * 1.4], life: 2.6, size: 0.16, sizeEnd: 0.3, color: [1.25, 1.2, 1.1, 0.85], colorEnd: [1, 1, 1, 0], fadeIn: 0.15, shape: 'dot' }); } }
      hoops.forEach((h, i) => { if (!h.i.visible && !h.gone) return; const on = i === next, k = on ? 1 + 0.045 * Math.sin(x.now() * 5) : 0.94; if (h.gone > 0) { h.gone -= dt; h.i.visible = h.gone > 0; } const g = h.gone > 0 ? 1 + (0.45 - h.gone) * 1.6 : k; h.i.setMatrix(chain(h.m, Float32Array.of(g, 0, 0, 0, 0, g, 0, 0, 0, 0, g, 0, 0, 0, 0, 1), shift(0, 0, 0, 0, 0, on ? x.now() * 0.8 : 0))); });
    },
    stop() { riding = false; x.sound.song(null); x.player.puppet.inst.visible = true; for (const h of hoops) { h.i.visible = false; h.got = false; h.gone = 0; } state = 'run'; },
    enter() { riding = true; t = 0; p = [start[0], start[1] + 0.62, start[2]]; view = 0; yaw = camYaw = item.yaw; th = bank = v = lift = next = got = hops = after = landed = streak = warm = told = 0; state = 'run'; why = ''; for (const h of hoops) { h.got = false; h.gone = 0; } x.hud.title('蒲公英滑翔', '穿花环，绕岛一圈，落在靶心'); x.sound.song('carousel'); },
    step(dt, c) {
      t += dt; const d = x.player.puppet, was: V3 = [...p]; let act: 'sit' | 'cheer' | 'run' = 'sit';
      if (state === 'run') {
        // 助跑：跳板上跑两步，一脚踩空
        act = t > 0.5 ? 'run' : 'sit'; const k = Math.max(0, t - 0.5); v = Math.min(13, 1 + k * 13); yaw += wrap(dir0 - yaw) * Math.min(1, dt * 3); if (t > 0.5) { p[0] += Math.sin(yaw) * v * dt * 0.7; p[2] += Math.cos(yaw) * v * dt * 0.7; }
        if (Math.hypot(p[0] - start[0], p[2] - start[2]) > 2.2) { state = 'fly'; v = 14; x.sound.whoosh(); }
      } else if (state === 'fly') {
        const nose = c.mz > 0.05 ? 0.44 * c.mz : c.mz < -0.05 ? 0.62 * c.mz : -0.035; th = ease(th, v < 8.5 ? Math.min(nose, -0.25) : nose, dt, 2.4);
        bank = ease(bank, clamp(c.mx, -1, 1), dt, 3.6); yaw -= bank * 1.02 * dt;
        v += (-8.4 * Math.sin(th) - (v - 15.5) * 0.24 - Math.abs(bank) * 0.5) * dt; v = clamp(v, 6, 29);
        // 飞太远了，风把你往回带
        const ox = (p[0] + 28) / 345, oz = (p[2] + 24) / 285, out = Math.hypot(ox, oz); if (out > 1) { yaw += clamp(wrap(Math.atan2(-28 - p[0], -24 - p[2]) - yaw), -1, 1) * dt * 2.2 * Math.min(1, (out - 1) * 8); if (told < 1) { told = 1; x.hud.pop('风把你吹回来了', false); } }
        let up = 0; for (const w of WARM) { const e = Math.hypot(p[0] - w.x, p[2] - w.z); if (e < w.r && p[1] < 58) up = Math.max(up, 9.5 * Math.min(1, (w.r - e) / 4)); }
        if (up > 4 && warm <= 0) { x.sound.whoosh(); x.hud.pop('热气！往上飘'); warm = 3; } warm -= dt;
        lift = ease(lift, up, dt, up > lift ? 3 : 1.6);
        const f = facing(); p = [p[0] + f[0] * v * dt, p[1] + (f[1] * v - 0.75 + lift) * dt, p[2] + f[2] * v * dt];
        // 花环：这一帧穿过了环面，看离圆心多远
        for (let i = next; i < Math.min(next + 3, hoops.length); i++) {
          const h = hoops[i]!, a = dot(sub(was, h.p), h.d), b = dot(sub(p, h.p), h.d); if (h.got || a > 0 || b < 0) continue;
          const k = a / (a - b || 1), q = sub([mix(was[0], p[0], k), mix(was[1], p[1], k), mix(was[2], p[2], k)], h.p), e = Math.hypot(q[0], q[1] + 0.9, q[2]);
          if (e < OPEN) { h.got = true; h.gone = 0.45; got++; streak = i === next ? streak + 1 : 1; next = i + 1; v = Math.min(27, v + 3.2); x.sound.chime(streak); if (streak % 5 === 0) { x.hud.pop(`连穿 ×${streak}`); x.sound.good(); } else if (e < 1.3) x.hud.pop('正中！'); for (let j = 0; j < 26; j++) { const w = (j / 26) * 6.28; x.r.particles.emit({ position: apply(h.m, [Math.cos(w) * 3.7, Math.sin(w) * 3.7, 0]), velocity: [f[0] * 8 + (Math.random() - 0.5) * 4, (Math.random() - 0.3) * 4, f[2] * 8 + (Math.random() - 0.5) * 4], life: 1.1, size: 0.16, color: [1.9, 1.5, 0.5, 1], colorEnd: [1.2, 1.1, 0.8, 0], gravity: 1.5, shape: 'dot' }); } }
          else if (e < 22 && i === next) { next = i + 1; streak = 0; x.sound.bad(); x.hud.pop('错过一个', false); }
        }
        // 早就飞过头了：换下一个当目标，不逼人回头
        const h = hoops[next]; if (h && dot(sub(p, h.p), h.d) > 26) { next++; streak = 0; }
        // 撞到房子、树塔：弹开
        const hit = x.world.reach(was, p, 0.7); if (hit < 1) { p = [was[0], was[1] + 0.4, was[2]]; yaw += Math.PI * 0.6 * (Math.random() < 0.5 ? -1 : 1); v = 9; lift = 7; streak = 0; x.sound.bump(0.8); x.hud.pop('撞上了', false); }
        const g = x.world.ground.at(p[0], p[2]), rd = Math.hypot(p[0] - RAFT.x, p[2] - RAFT.z);
        if (rd < 8.7 && p[1] < deckY() + 1.5) { p[1] = deckY() + 0.3; const s = rd < 2.3 ? 4 : rd < 4.3 ? 3 : rd < 6.4 ? 2 : 1; finish(s, s === 4 ? '落在靶心' : s === 3 ? '落在内圈' : '落在浮台上'); x.sound.thud(); if (s > 2) x.sound.cheer(); x.hud.pop(s === 4 ? '正中靶心 +4' : `落在靶子上 +${s}`); }
        else if (g < -0.05 && p[1] < 0.6) { p[1] = 0.1; finish(0, '掉进海里'); x.sound.splash(); for (let i = 0; i < 70; i++) { const a = Math.random() * 6.28, q = 1.5 + Math.random() * 4; x.r.particles.emit({ position: [p[0], 0.1, p[2]], velocity: [Math.cos(a) * q, 4 + Math.random() * 6, Math.sin(a) * q], life: 1.2, size: 0.14, sizeEnd: 0.3, color: [0.86, 0.95, 1, 0.8], gravity: 9.8, shape: 'dot' }); } }
        else if (p[1] < g + 1.1) { if (++hops > 2) { p[1] = g + 0.4; finish(0, '落在草地上'); x.sound.thud(); } else { p[1] = g + 1.15; th = 0.3; v = Math.max(v, 14); lift = 13; streak = 0; x.sound.bump(0.6); x.hud.pop(`擦着地弹起来了（还能弹 ${2 - hops} 次）`, false); } }
        else if (t > TIME) finish(0, '天上待太久啦');
        // 前面一串光点指着下一个目标
        const to = hoops[next]?.p ?? ([RAFT.x, 1.5, RAFT.z] as V3), dd = sub(to, p), l = Math.hypot(...dd); for (let i = 0; i < 5; i++) { const q = 7 + i * 2.2; if (q > l - 2) break; x.r.particles.emit({ position: [p[0] + (dd[0] / l) * q, p[1] + 0.6 + (dd[1] / l) * q, p[2] + (dd[2] / l) * q], velocity: [0, 0, 0], life: 0.04, size: 0.2 - i * 0.024, color: [2.2, 1.7, 0.4, 0.9], shape: 'dot' }); }
        if (next >= hoops.length && told < 2) { told = 2; x.hud.pop('压低，落到红圈里'); }
        x.hud.score(`花环 ${got} / ${hoops.length}　高 ${Math.max(0, Math.round(p[1] - Math.max(0, g)))} 米`);
      } else {
        after += dt; act = landed ? 'cheer' : 'sit'; v = ease(v, 0, dt, 5); bank = ease(bank, 0, dt, 5); th = ease(th, 0, dt, 5); if (landed) p[1] = deckY() + 0.3; const f = facing(); if (Math.hypot(p[0] + f[0] * v * dt - RAFT.x, p[2] + f[2] * v * dt - RAFT.z) < 7.6 || !landed) { p[0] += f[0] * v * dt * 0.5; p[2] += f[2] * v * dt * 0.5; }
        if (after > 2.3) { riding = false; x.sound.song(null); const s = got + landed; x.hud.result({ ride: 'glide', name: '蒲公英滑翔', medal: medal(s, 9, 15, 21), lines: [`穿过 ${got} / ${hoops.length} 个花环`, landed ? `${why} +${landed}` : why] }); return null; }
      }
      const m = frame(p, yaw, th, bank * 0.62), body = chain(m, seat(wing!, 'rider'));
      mine.setMatrix(state === 'done' && landed ? chain(m, shift(0, -0.05, 0.1, 0, -0.18)) : m); d.act = act; d.update(dt, act === 'sit' ? body : chain(m, shift(0, state === 'done' ? -0.28 : -0.6, 0)), { tilt: -bank * 0.35, lean: th < -0.2 ? 0.3 : 0, speed: act === 'run' ? 5 : 0, look: -bank * 0.4 });
      // 翼尖拉两道白线
      if (state === 'fly' && v > 17 && Math.random() < dt * 60) for (const q of [-3.4, 3.4]) x.r.particles.emit({ position: apply(m, [q, 2.6, -0.2]), velocity: [0, 0, 0], life: 0.6, size: 0.06, sizeEnd: 0.14, color: [1, 1, 1, 0.45], colorEnd: [1, 1, 1, 0], shape: 'dot' });
      if (c.view) view = 1 - view; camYaw += wrap(yaw - camYaw) * (1 - Math.exp(-dt * 4)); const fast = clamp((v - 14) / 12), cs = Math.cos(th * 0.75), f: V3 = [Math.sin(camYaw) * cs, Math.sin(th * 0.75), Math.cos(camYaw) * cs], r: V3 = [-Math.cos(camYaw), 0, Math.sin(camYaw)], tilt = -bank * 0.16, up: V3 = unit([r[0] * -tilt, 1, r[2] * -tilt]);
      d.inst.visible = view === 0 || state === 'done';
      if (view === 1 && state !== 'done') { const e = apply(m, [0, 1.15, 0.25]); return { eye: e, look: [e[0] + f[0] * 10, e[1] + f[1] * 10 - 0.6, e[2] + f[2] * 10], fov: mix(70, 84, fast), up, stiff: 0 }; }
      if (state === 'done') { const a = yaw + 2.6 + after * 0.3; return { eye: [p[0] + Math.sin(a) * 6.5, Math.max(p[1] + 3, 2.6), p[2] + Math.cos(a) * 6.5], look: [p[0], p[1] + 1, p[2]], fov: 56, stiff: 3 }; }
      const back = state === 'run' ? 3.9 : mix(7.6, 9, fast), eye: V3 = [p[0] - f[0] * back, p[1] - f[1] * back + 3.7, p[2] - f[2] * back], k = state === 'run' ? 1 : x.world.reach([p[0], p[1] + 1.5, p[2]], eye, 0.3);
      return { eye: [mix(p[0], eye[0], k), mix(p[1] + 1.5, eye[1], k), mix(p[2], eye[2], k)], look: [p[0] + f[0] * 9, p[1] + 1.7 + f[1] * 9, p[2] + f[2] * 9], fov: mix(62, 78, fast), up, stiff: 9 };
    },
  };
}
