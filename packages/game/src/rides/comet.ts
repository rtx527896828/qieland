// 豌豆号星际弹射：从天文台的圆顶里弹出去，坐着豌豆荚在一条光管子里飞。管壁一整圈都能滑，头朝下也行：吃星屑、躲土豆陨石，攒满了冲刺，撞碎石头。
// 星空不在岛上（world/indoor.ts），倒数那几秒才读；只画前头一百多米。
import type { Instance, PointLight } from '@dream/engine';
import { RIDES, buildTrack, clamp, mix, rng, unit, wrap, type Frame, type V3 } from '@qie/park';
import { apply, basis, shift, type M4 } from '../puppet';
import { AWAY, indoor, type Mood } from '../world/indoor';
import { Build } from '../world/tracks';
import { chain, ease, frameOf, medal, posOf, put, seat, type Ctx, type Ride } from './ride';

/** 弹射轨：天文台自己的坐标 (z, y)，和 tools/blender/comet.py 的 RAMP 一样 */
const RAMP = [[13.2, 0.95], [9, 0.95], [5, 1], [1.5, 1.9], [-1.6, 4.2], [-4, 7.8], [-5.9, 12], [-7.2, 16.5]] as const;
const RL = RAMP.reduce<number[]>((l, q, i) => [...l, i ? l[i - 1]! + Math.hypot(q[0] - RAMP[i - 1]![0], q[1] - RAMP[i - 1]![1]) : 0], []);
/** 沿弹射轨走多远 → (z, y, 抬头多少)；两头照着切线接着走 */
function ramp(s: number): [z: number, y: number, e: number] {
  const n = RAMP.length, slope = (i: number): number => { const a = RAMP[Math.max(0, i - 1)]!, b = RAMP[Math.min(n - 1, i + 1)]!; return Math.atan2(b[1] - a[1], a[0] - b[0]); };
  let i = 0; while (i < n - 2 && RL[i + 1]! < s) i++; const a = RAMP[i]!, b = RAMP[i + 1]!, k = (s - RL[i]!) / (RL[i + 1]! - RL[i]!); return [mix(a[0], b[0], k), mix(a[1], b[1], k), mix(slope(i), slope(i + 1), clamp(k))];
}
/** 再抬高两公里：不然底下看得见岛外的海 */
const AT: V3 = [AWAY[0], AWAY[1] + 2400, AWAY[2]];
const TUBE = buildTrack([[0, 0, 0], [0, 12, 90], [40, 28, 170], [120, 22, 212], [200, -10, 190], [250, -32, 110], [242, -12, 20], [186, 30, -34], [122, 58, 12], [70, 74, 82], [-4, 78, 122], [-92, 60, 110], [-152, 30, 40], [-150, 0, -50], [-92, -22, -112], [-22, -14, -84]].map(([a, b, c]) => ({ p: [AT[0] + a!, AT[1] + b!, AT[2] + c!] as V3 })), 1);
const FROM = 16, END = TUBE.length - 110, RAD = 4.15, WALL = 5, FULL = 16;
/** 星屑、石头、加速箭头摆在哪（离起点多远、管壁上哪个角度）：一段一段的花样，次次一样，练得熟 */
const LAY = ((): { stars: [number, number][]; rocks: [number, number][]; pads: [number, number][] } => {
  const stars: [number, number][] = [], rocks: [number, number][] = [], pads: [number, number][] = [], q = rng(23); let a = 0, s = FROM + 46, k = 0;
  while (s < END - 50) {
    const side = q() < 0.5 ? -1 : 1, kind = k++ % 5;
    if (kind === 0) { for (let i = 0; i < 8; i++) stars.push([s + i * 4, a]); s += 32; }
    else if (kind === 1) { for (let i = 0; i < 13; i++) { stars.push([s + i * 3.6, a]); a += side * 0.27; } s += 47; }
    else if (kind === 2) { for (let i = 0; i < 10; i++) stars.push([s + i * 4, a + Math.sin((i / 9) * Math.PI * 2) * 0.62]); for (const w of [-1, 1]) rocks.push([s + 9, a - w * 0.62 + (w < 0 ? -0.35 : 0)], [s + 27, a + w * 0.95]); s += 40; pads.push([s + 3, a]); }
    else if (kind === 3) { for (let i = 0; i < 6; i++) for (const w of [-0.24, 0.24]) stars.push([s + i * 4.4, a + w]); rocks.push([s + 12, a + side * 1.15], [s + 20, a - side * 1.2]); s += 27; }
    else { const gap = a + side * 1.25; for (let i = 0; i < 7; i++) { const w = gap + 0.62 + (i / 6) * (Math.PI * 2 - 1.24); rocks.push([s + 14, w]); } for (let i = 0; i < 8; i++) stars.push([s + 6 + i * 3.8, gap]); a = gap; s += 38; }
    a += (q() < 0.5 ? -1 : 1) * (0.5 + q() * 0.75); s += 21; if (k % 3 === 0) rocks.push([s - 9, a + 2.2], [s - 12, a - 1.7]);
  }
  return { stars, rocks, pads };
})();
const WORLDS: readonly (readonly [id: string, s: number, right: number, up: number, size: number])[] = [['onion', 150, 62, 12, 24], ['tomato', 262, -58, 26, 17], ['corn', 380, 44, -30, 14], ['cabbage', 500, -58, 8, 20], ['tomato', 640, 50, 30, 12], ['onion', 742, -52, -20, 16], ['corn', 860, 64, 18, 22], ['cabbage', 975, -46, 24, 13], ['onion', 1120, 58, -12, 26]];
const MOOD: Mood = { sky: [0.17, 0.15, 0.34], ground: [0.13, 0.08, 0.2], sun: [2.6, 2.3, 1.9], dir: [0.45, 0.6, -0.65], fog: [0.02, 0.02, 0.06], near: 400, far: 900, dense: 0, exposure: 1.05, env: 0.25, bloom: 0.65 };
interface Bit { i: Instance; s: number; a: number; m: M4; p: V3; gone: number }

export async function comet(x: Ctx): Promise<Ride> {
  const item = RIDES.comet, base = frameOf(x, item), rocketM = await x.models.load('rides/pea_rocket'), rocket = put(x, rocketM), jet = seat(rocketM, 'jet');
  const spot = (px: number, pz: number): { x: number; z: number } => { const p = apply(base, [px, 0, pz]); return { x: p[0], z: p[2] }; }, on = spot(0, 15.4), off = spot(5, 15.6);
  let inside: { stars: Bit[]; rocks: Bit[]; pads: Bit[]; rings: { i: Instance; s: number }[]; ribs: { i: Instance; s: number }[]; worlds: { i: Instance; p: V3; size: number; w: number }[]; gate: Instance; dome: Instance; lamp: PointLight; fill: PointLight } | null = null, loading: Promise<void> | null = null;
  const wall = (f: Frame, a: number, r: number): { p: V3; up: V3 } => { const c = Math.cos(a), s = Math.sin(a), up = [0, 1, 2].map((i) => f.u[i]! * c - f.r[i]! * s) as V3; return { p: [0, 1, 2].map((i) => f.p[i]! - up[i]! * r) as V3, up }; };
  const side = (f: Frame, a: number): V3 => { const c = Math.cos(a), s = Math.sin(a); return [0, 1, 2].map((i) => f.r[i]! * c + f.u[i]! * s) as V3; };
  const warm = (): Promise<void> => (loading ??= (async () => {
    const [star, rock, ring, gate, pad, dome, ...globes] = await Promise.all(['star_bit', 'space_rock', 'tube_ring', 'star_gate', 'warp_pad', 'star_dome', 'planet_onion', 'planet_tomato', 'planet_corn', 'planet_cabbage'].map((n) => x.models.load(`rides/${n}`)));
    const hid = (i: Instance): Instance => { i.visible = false; i.castShadow = false; return i; };
    const bits = (l: typeof star, list: [number, number][], r: number): Bit[] => list.map(([s, a]) => { const f = TUBE.at(s), w = wall(f, a, r), back = f.t.map((v) => -v) as V3, m = basis(w.p, side(f, a).map((v) => -v) as V3, w.up, back), i = hid(put(x, l!)); i.setMatrix(m); return { i, s, a, m, p: w.p, gone: 0 }; });
    const F = TUBE.frames, ribs: { i: Instance; s: number }[] = [], STEP = 60;
    // 管子：八根细光条顺着走，隔十二米一个光环
    for (let s = 0; s < F.length; s += STEP) { const a = new Build(), b = new Build(), list = Array.from({ length: STEP / 2 + 1 }, (_, i) => F[(s + i * 2) % F.length]!); for (let k = 0; k < 10; k++) { const q = (k / 10) * Math.PI * 2; (k % 2 ? a : b).sweep(list.map((f) => { const w = wall(f, q, WALL + 0.12); return { c: w.p, a: side(f, q), b: w.up }; }), k % 2 ? 0.03 : 0.055, 0.03, 4); } for (const [w, mat] of [[a, 'neon_mint'], [b, 'neon_lilac']] as const) { const i = w.add(x.r, x.pal, `tube-${mat}-${s}`, mat, false); if (i) ribs.push({ i: hid(i), s: s + STEP / 2 }); } }
    const names = ['onion', 'tomato', 'corn', 'cabbage'], end = TUBE.at(END), g = hid(put(x, gate!)); g.setMatrix(basis(end.p, end.r.map((v) => -v) as V3, end.u, end.t.map((v) => -v) as V3));
    inside = {
      stars: bits(star, LAY.stars, RAD), rocks: bits(rock, LAY.rocks, RAD - 0.1), pads: bits(pad, LAY.pads, WALL), ribs, gate: g, dome: hid(put(x, dome!)),
      rings: Array.from({ length: Math.floor((END - 12) / 12) }, (_, i) => { const s = 12 + i * 12, f = TUBE.at(s), k = hid(put(x, ring!)); k.setMatrix(basis(f.p, f.r.map((v) => -v) as V3, f.u, f.t.map((v) => -v) as V3)); return { i: k, s }; }),
      worlds: WORLDS.map(([id, s, r, u, size]) => { const f = TUBE.at(s); return { i: hid(put(x, globes[names.indexOf(id)]!)), p: [0, 1, 2].map((k) => f.p[k]! + f.r[k]! * r + (k === 1 ? u : 0)) as V3, size, w: 0.05 + (s % 7) * 0.012 }; }),
      lamp: x.r.lights.add({ position: AT, color: [1, 0.66, 0.36], intensity: 0, radius: 7, shadow: false }), fill: x.r.lights.add({ position: AT, color: [0.7, 0.85, 1], intensity: 0, radius: 9, shadow: false, fill: true }),
    };
  })());
  const hide = (): void => { const q = inside; if (!q) return; for (const i of [...q.stars, ...q.rocks, ...q.pads, ...q.rings, ...q.ribs, ...q.worlds]) i.i.visible = false; q.gate.visible = q.dome.visible = false; q.lamp.intensity = q.fill.intensity = 0; };
  const onRail = (s: number): M4 => { const [z, y, e] = ramp(s); return chain(base, shift(0, y + 0.92 * Math.cos(e), z + 0.92 * Math.sin(e), Math.PI, -e)); };
  let riding = false, state: 'count' | 'launch' | 'space' = 'count', t = 0, n = 0, s = 0, v = 0, a = 0, w = 0, got = 0, smash = 0, hits = 0, power = 0, dash = 0, boost = 0, safe = 0, shake = 0, streak = 0, since = 9, view = 0, said = 4, roll = 0, camA = 0, late = 0;
  const flame = (m: M4, k: number, dt: number): void => { const p = apply(m, posOf(jet)), d = [m[8]!, m[9]!, m[10]!]; if (Math.random() < dt * (40 + k * 60)) x.r.particles.emit({ position: p, velocity: [0, 1, 2].map((i) => -d[i]! * (4 + k * 8) + (Math.random() - 0.5) * 1.2) as V3, life: 0.35 + Math.random() * 0.25, size: 0.2 + k * 0.12, sizeEnd: 0.04, color: k > 0.9 ? [1, 2, 3, 0.9] : [3, 1.4, 0.4, 0.9], colorEnd: [0.8, 0.2, 0.9, 0], additive: 1, shape: 'dot' }); };
  const sit = (m: M4, dt: number, tilt: number): void => { const d = x.player.puppet; d.act = since < 0.8 && smash ? 'cheer' : 'sit'; d.update(dt, chain(m, seat(rocketM, 'rider')), { tilt, look: -tilt * 0.8, lean: dash > 0 ? 0.35 : 0.1 }); };
  rocket.setMatrix(onRail(0));
  return {
    id: 'comet', name: '豌豆号星际弹射', verb: '坐进豌豆荚', at: [{ ...on, r: 3.6 }], help: 'A/D 绕着管壁滑，一整圈都能走 · 吃星屑，躲土豆陨石 · 星屑攒满按 E / 空格 冲刺，石头也撞得碎', exit: { ...off, yaw: item.yaw }, views: true, warm,
    aid: () => {
      const q = inside; if (!q || state !== 'space') return [0, 0]; const next = q.stars.find((b) => !b.gone && b.s > s + v * 0.1); let d = next ? wrap(next.a - a) : 0;
      const risk = dash > 0 ? null : q.rocks.find((b) => !b.gone && b.s > s && b.s < s + v * 0.42 && Math.abs(wrap(b.a - a)) < 0.5); if (risk) { const e = wrap(risk.a - a); if (Math.abs(d) < 0.55 || Math.sign(d) === Math.sign(e)) d = e > 0 ? -1 : 1; } return [d, power >= FULL && risk ? 1 : 0, s, got];
    },
    tick(dt) {
      n++; if (riding) return; const far = Math.hypot(x.cam.eye[0] - item.x, x.cam.eye[2] - item.z); rocket.visible = far < 190;
      if (far < 60 && Math.random() < dt * 5) { const p = apply(onRail(0), posOf(jet)); x.r.particles.emit({ position: p, velocity: [(Math.random() - 0.5) * 0.5, 0.3, (Math.random() - 0.5) * 0.5], life: 1.6, size: 0.14, sizeEnd: 0.6, color: [1, 1, 1, 0.3], colorEnd: [1, 1, 1, 0], shape: 'dot' }); }
    },
    stop() { riding = false; indoor.set(null); hide(); rocket.visible = true; rocket.setMatrix(onRail(0)); x.sound.song(null); x.hud.meter(null); x.player.puppet.inst.visible = true; },
    enter() { riding = true; state = 'count'; t = s = v = a = w = got = smash = hits = power = dash = boost = safe = shake = streak = view = roll = camA = late = 0; since = 9; said = 4; rocket.visible = true; void warm(); for (const b of inside ? [...inside.stars, ...inside.rocks, ...inside.pads] : []) b.gone = 0; x.hud.title('豌豆号星际弹射', '坐稳，圆顶开了'); x.sound.song('coaster'); },
    step(dt, c) {
      t += dt; since += dt; if (c.view) view = 1 - view; shake = Math.max(0, shake - dt * 2);
      if (state !== 'space') {
        // 倒数、弹出去：镜头跟在轨道上，一起从圆顶的缝里冲出去
        if (state === 'count') { const k = Math.ceil(3 - t); if (k < said && k > 0) { said = k; x.hud.pop(String(k)); x.sound.chime(0); } if (t > 3 && inside) { state = 'launch'; x.hud.pop('发射！'); x.sound.whoosh(); x.sound.scream(); shake = 1; } }
        else { v = Math.min(58, v + dt * (16 + v * 1.1)); s += v * dt; late += dt; }
        const m = onRail(s), [z, y, e] = ramp(s - 7.2), hum = state === 'count' ? Math.max(0, t - 1) * 0.006 : 0.012; rocket.setMatrix(chain(m, shift((Math.random() - 0.5) * hum, (Math.random() - 0.5) * hum, 0))); sit(m, dt, 0); flame(m, state === 'count' ? 0.2 : 1, dt * (state === 'count' ? 0.6 : 2));
        if (state === 'launch' && Math.random() < dt * 50) { const p = apply(m, [0, 0, -2.6]); x.r.particles.emit({ position: p, velocity: [(Math.random() - 0.5) * 2, -1, (Math.random() - 0.5) * 2], life: 1.5, size: 0.5, sizeEnd: 1.8, color: [1, 1, 1, 0.5], colorEnd: [1, 1, 1, 0], shape: 'dot' }); }
        if (late > 3.1) { state = 'space'; s = FROM; v = 26; x.hud.flash(); indoor.set(MOOD); x.sound.whoosh(); for (const i of [...inside!.worlds.map((q) => q.i), inside!.gate, inside!.dome]) i.visible = true; }
        else {
          const eye = apply(base, [0.02, y + 2.3 * Math.cos(e) + 0.4, z + 2.3 * Math.sin(e)]), look = apply(m, [0, 0.9, 5]), j = Math.sin(t * 70) * shake * 0.05; x.player.puppet.inst.visible = true;
          if (state === 'count') { const k = clamp(t / 2.6), q = apply(base, [mix(5.5, 0.02, k * k * (3 - 2 * k)), mix(3.6, y + 2.7, k), mix(20.5, z, k)]); return { eye: q, look: apply(base, [0, mix(2.6, 2.9, k), mix(8, 6, k)]), fov: 60, stiff: 9 }; }
          return { eye: [eye[0], eye[1] + j, eye[2]], look, fov: mix(62, 86, clamp(v / 50)), stiff: 0 };
        }
      }
      const q = inside!, going = s < END; w += (clamp(c.mx, -1, 1) * 2.75 - w) * (1 - Math.exp(-dt * 9)); a = wrap(a + w * dt); dash = Math.max(0, dash - dt); boost = Math.max(0, boost - dt); safe = Math.max(0, safe - dt);
      if ((c.act || c.jump) && power >= FULL && !dash) { dash = 2.4; power = 0; x.sound.whoosh(); x.hud.pop('冲刺！'); shake = 0.6; }
      v += ((dash ? 48 : boost ? 40 : 30 + (s / END) * 3) - v) * (1 - Math.exp(-dt * (dash || boost ? 4 : 1.8))); s += v * dt; camA += wrap(a - camA) * (1 - Math.exp(-dt * 7)); roll = ease(roll, w, dt, 8);
      const f = TUBE.at(s), me = wall(f, a, RAD - 0.35), m = chain(basis(me.p, side(f, a), me.up, f.t), shift(0, 0, 0, -roll * 0.13, 0, roll * 0.16)); rocket.setMatrix(m); sit(m, dt, -roll * 0.1); flame(m, dash ? 1.2 : boost ? 0.9 : 0.4, dt); rocket.visible = view === 0; x.player.puppet.inst.visible = view === 0;
      // 前头一百来米里的才画；后头的收起来
      const now = x.now(), shown = (at: number, ahead: number): boolean => at > s - 9 && at < s + ahead;
      for (const b of q.stars) {
        const vis = !b.gone && shown(b.s, 125); b.i.visible = vis; if (!vis || b.s > s + 60) continue; const ds = b.s - s, da = Math.abs(wrap(b.a - a)) * RAD;
        if (Math.abs(ds) < 1.7 + v * dt && da < (dash ? 2.2 : 1.45)) { b.gone = 1; b.i.visible = false; got++; power = Math.min(FULL, power + 1); streak = since < 0.6 ? streak + 1 : 0; since = 0; x.sound.chime(streak); if (power === FULL && !dash) x.hud.pop('能冲刺了'); for (let k = 0; k < 6; k++) x.r.particles.emit({ position: b.p, velocity: [0, 1, 2].map((i) => f.t[i]! * v * 0.7 + (Math.random() - 0.5) * 6) as V3, life: 0.4, size: 0.12, color: [3, 2.2, 0.6, 1], colorEnd: [2, 0.8, 0.2, 0], additive: 1, shape: 'dot' }); continue; }
        b.i.setMatrix(chain(b.m, shift(0, 0.12 * Math.sin(now * 3 + b.s), 0, now * 2.6 + b.s * 0.3)));
      }
      for (const b of q.rocks) {
        const vis = !b.gone && shown(b.s, 125); b.i.visible = vis; if (!vis) continue; const ds = b.s - s, da = Math.abs(wrap(b.a - a)) * RAD;
        if (Math.abs(ds) < 1.5 + v * dt && da < 1.55 && (dash || !safe)) {
          b.gone = 1; b.i.visible = false; for (let k = 0; k < 22; k++) x.r.particles.emit({ position: b.p, velocity: [0, 1, 2].map((i) => f.t[i]! * v * 0.8 + (Math.random() - 0.5) * 13) as V3, life: 0.7, size: 0.22, sizeEnd: 0.05, color: [0.55, 0.36, 0.2, 1], colorEnd: [0.5, 0.3, 0.2, 0], shape: 'dot' });
          if (dash) { got += 2; smash++; since = 0; x.sound.bang(20); x.hud.pop('撞碎！+2'); shake = 0.5; } else { const lost = Math.min(got, 4); got -= lost; hits++; safe = 1.1; v *= 0.55; shake = 1; streak = 0; x.sound.bump(1); x.hud.pop(`磕着土豆了 −${lost}`, false); } continue;
        }
        b.i.setMatrix(chain(b.m, shift(0, 0, 0, now * 0.5 + b.s, Math.sin(now * 0.8 + b.s) * 0.5)));
      }
      for (const b of q.pads) { b.i.visible = shown(b.s, 125); if (Math.abs(b.s - s) < 2.4 && Math.abs(wrap(b.a - a)) * RAD < 1.7 && boost < 0.4) { boost = 1.1; x.sound.whoosh(); } }
      for (const b of q.rings) b.i.visible = shown(b.s, 150); for (const b of q.ribs) b.i.visible = b.s > s - 60 && b.s < s + 210;
      if (n % 2 === 0) for (const p of q.worlds) p.i.setMatrix(chain(shift(...p.p, now * p.w * 2, 0.2, 0.15), Float32Array.of(p.size, 0, 0, 0, 0, p.size, 0, 0, 0, 0, p.size, 0, 0, 0, 0, 1)));
      const jp = apply(m, posOf(jet)); [q.lamp.x, q.lamp.y, q.lamp.z] = jp; q.lamp.intensity = dash ? 3 : 1.3; const fp = apply(m, [0, 2.6, -1.4]); [q.fill.x, q.fill.y, q.fill.z] = fp; q.fill.intensity = 1.1;
      if (dash && Math.random() < dt * 90) { const k = Math.random() * 6.28, h = wall(TUBE.at(s + 26), k, 3 + Math.random() * 1.8).p; x.r.particles.emit({ position: h, velocity: f.t.map((z) => -z * 26) as V3, life: 0.6, size: 0.06, color: [1.6, 2, 3, 0.8], colorEnd: [1, 1, 3, 0], additive: 1, stretch: 0.05, shape: 'dot' } as Parameters<typeof x.r.particles.emit>[0]); }
      x.hud.score(`星屑 ${got}　金章 ${Math.ceil(LAY.stars.length * 0.82)}`); x.hud.meter(dash ? '冲刺中' : power >= FULL ? '按 E 冲刺' : '冲刺', dash ? dash / 2.4 : power / FULL);
      if (!going && s > END + 14) {
        riding = false; x.hud.flash(); x.hud.meter(null); const k = got / LAY.stars.length; x.hud.result({ ride: 'comet', name: '豌豆号星际弹射', medal: medal(k, 0.35, 0.6, 0.82), lines: [`星屑 ${got}（一路上有 ${LAY.stars.length} 颗，撞碎一块石头多 2 颗）`, smash ? `撞碎 ${smash} 块陨石` : '一次冲刺都没用上', hits ? `磕了 ${hits} 下` : '一块石头都没磕着'] }); return null;
      }
      const back = mix(6.4, 7.6, clamp((v - 30) / 18)), fb = TUBE.at(Math.max(1, s - back)), ce = wall(fb, camA, 1.35), ff = TUBE.at(s + 13), cl = wall(ff, camA, 2.1), j = Math.sin(t * 62) * shake * 0.12, up = unit([0, 1, 2].map((i) => ce.up[i]!) as V3); q.dome.setMatrix(Float32Array.of(700, 0, 0, 0, 0, 700, 0, 0, 0, 0, 700, 0, ...x.cam.eye, 1));
      if (view === 1) { const e = apply(m, [0, 1.35, 0.5]), l = wall(ff, a, 2.6).p; return { eye: e, look: l, up: me.up, fov: mix(74, 92, clamp((v - 28) / 20)), stiff: 0, far: 1400 }; }
      return { eye: [ce.p[0] + up[0] * j, ce.p[1] + up[1] * j, ce.p[2] + up[2] * j], look: cl.p, up, fov: mix(66, 88, clamp((v - 28) / 20)), stiff: 0, far: 1400 };
    },
  };
}
