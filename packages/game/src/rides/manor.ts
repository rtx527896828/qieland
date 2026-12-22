// 洋葱公馆：坐南瓜车慢慢穿过五间屋，手里一盏灯。害羞的洋葱幽灵被照着一会儿就笑了；打瞌睡的甜菜蝙蝠别照，灯会被扑灭。
// 屋里的布景不在岛上（world/indoor.ts），进门那几秒才读、才画，只画脚下这间和隔壁那间。
import type { FxMesh, Instance, PointLight } from '@dream/engine';
import { RIDES, buildTrack, clamp, mix, wrap, type V3 } from '@qie/park';
import { apply, pose, shift, type M4, type Puppet } from '../puppet';
import { AWAY, indoor, type Mood } from '../world/indoor';
import { Build } from '../world/tracks';
import { chain, ease, frameOf, medal, posOf, put, seat, type Ctx, type Ride } from './ride';

/** 屋子：中心、半宽、半深、高、灯（位置、颜色、多亮、多远） */
interface Room { id: string; x: number; z: number; hw: number; hd: number; h: number; lamps: readonly [x: number, y: number, z: number, color: V3, power: number, radius: number][] }
const ROOMS: readonly Room[] = [
  { id: 'hall', x: 0, z: 8, hw: 7, hd: 8, h: 6.5, lamps: [[0, 4.3, 8, [1, 0.62, 0.3], 1.5, 12], [-4.6, 2, 13.4, [0.55, 0.42, 1], 1.1, 9]] },
  { id: 'library', x: 0, z: 25, hw: 8, hd: 9, h: 7, lamps: [[-6, 1.4, 20.9, [1, 0.42, 0.16], 2.2, 10], [4.6, 4, 27, [0.4, 0.62, 1], 1.4, 12]] },
  { id: 'kitchen', x: 0, z: 43, hw: 9, hd: 9, h: 6, lamps: [[-5.6, 2.6, 45.5, [0.45, 1, 0.62], 2, 11], [4, 3.6, 41, [1, 0.6, 0.32], 1.5, 11]] },
  { id: 'garden', x: 23, z: 43, hw: 14, hd: 12, h: 9, lamps: [[29, 6.6, 33.4, [0.62, 0.76, 1.1], 2.6, 22], [16, 2.4, 48, [0.4, 0.9, 0.85], 1, 12]] },
  { id: 'ball', x: 50, z: 43, hw: 13, hd: 13, h: 9, lamps: [[50, 5.6, 43, [1, 0.7, 0.42], 2.3, 19], [50, 2.4, 33, [0.72, 0.45, 1], 1.5, 13]] },
];
const PATH = buildTrack([[0, 0, -8], [0, 0, 0], [0, 0, 8], [0, 0, 16], [0.5, 0, 22], [-0.4, 0, 29], [0, 0, 34.4], [0.6, 0, 38.6], [3.6, 0, 42.2], [9, 0, 43], [14.5, 0, 44.1], [20, 0, 42.2], [26, 0, 43.8], [32, 0, 42.4], [37, 0, 43], [41, 0, 42.6], [43.8, 0, 38.4], [49, 0, 35.8], [55, 0, 37.6], [57.6, 0, 42.6], [55.4, 0, 47.4], [51.4, 0, 50.4], [50, 0, 56], [50, 0, 64], [30, 0, 90], [-20, 0, 80], [-20, 0, -20]].map((p) => ({ p: p as V3 })), 0.25);
const near = (x: number, z: number): number => { let b = 0, d = 1e9; PATH.frames.forEach((f, i) => { const e = Math.hypot(f.p[0] - x, f.p[2] - z); if (e < d) { d = e; b = i; } }); return b * PATH.step; };
const S0 = near(0, 1.6), S1 = near(50, 55.4), SPEED = 2.05;
const DOORS: readonly (readonly [x: number, z: number])[] = [[0, 0], [0, 16], [0, 34], [9, 43], [37, 43], [50, 56]];
/** 幽灵：在哪间、哪儿；最后一只是舞厅里的大个子 */
const SPOTS: readonly (readonly [room: number, x: number, y: number, z: number])[] = [
  [0, -4.9, 2.1, 8.6], [0, 5.0, 3.3, 9.6], [0, 3.9, 1.3, 13.8], [0, -4.3, 1.5, 13.7], [0, 2.8, 4.9, 12.6],
  [1, -5.6, 3.0, 23.4], [1, 5.9, 4.4, 23.6], [1, 6.2, 2.9, 26.6], [1, -3.9, 2.3, 29.2], [1, 4.7, 1.4, 30.4], [1, -5.9, 4.8, 30.6],
  [2, -5.2, 3.2, 43.2], [2, -4.6, 1.5, 47.4], [2, 3.0, 2.3, 48.6], [2, 6.9, 1.4, 48.4], [2, 5.6, 3.5, 38.6],
  [3, 16.7, 1.8, 36.8], [3, 20.6, 1.9, 35.6], [3, 19.4, 1.8, 49.8], [3, 27.8, 2.0, 48.2], [3, 30.8, 1.8, 37.6], [3, 33.6, 3.6, 49.4],
  [4, 0, 1.4, 0], [4, 0, 1.4, 0], [4, 0, 1.4, 0], [4, 0, 1.4, 0], [4, 50, 1.5, 43],
];
const BATS: readonly (readonly [room: number, x: number, y: number, z: number])[] = [[0, -1.9, 4.6, 10.4], [1, 2.2, 5.1, 26], [2, 2, 5.4, 45], [3, 25.4, 4.6, 36.2], [4, 55.4, 6.2, 44]];
const GIANT = SPOTS.length - 1, FULL = SPOTS.length - 1 + 3, HOLD = 0.5;
const MOOD: Mood = { sky: [0.09, 0.078, 0.17], ground: [0.042, 0.03, 0.055], sun: [0.05, 0.055, 0.1], dir: [0.3, 0.9, 0.25], fog: [0.03, 0.022, 0.06], near: 9, far: 60, dense: 0.75, exposure: 1.22, env: 0.1, bloom: 0.5 };
interface Ghost { shy: Instance; glad: Instance; room: number; home: V3; p: V3; s: number; up: number; lit: number; won: number; size: number; seed: number }

export async function manor(x: Ctx): Promise<Ride> {
  const item = RIDES.manor, base = frameOf(x, item), y0 = posOf(base)[1], house = await x.models.load('rides/manor'), [cartM, lampM, doorM] = await Promise.all(['cart', 'lamp', 'door'].map((n) => x.models.load(`rides/manor_${n}`)));
  const cart = put(x, cartM!), lamp = put(x, lampM!), leaf = [put(x, doorM!), put(x, doorM!)], sock = seat(house, 'door'), porch = chain(base, sock), spotM = await x.models.load('rides/onion_ghost');
  const roam = [0, 1].map(() => put(x, spotM)), pal = await x.crowd.doll('onion');
  const ux = Math.sin(item.yaw), uz = Math.cos(item.yaw), exit = { x: item.x + ux * 12.6 + uz * 3, z: item.z + uz * 12.6 - ux * 3, yaw: item.yaw };
  // ---------- 屋里的布景：第一次坐才读 ----------
  let inside: { rooms: Instance[]; rails: Instance[]; doors: Instance[][]; ghosts: Ghost[]; bats: { i: Instance; room: number; p: V3; s: number; wake: number; lit: number }[]; books: Instance[]; lights: PointLight[]; hand: PointLight; fill: PointLight; cone: FxMesh; halo: FxMesh } | null = null, loading: Promise<void> | null = null;
  const W = (px: number, py: number, pz: number): V3 => [AWAY[0] + px, AWAY[1] + py, AWAY[2] + pz];
  const warm = (): Promise<void> => (loading ??= (async () => {
    const L = await Promise.all([...ROOMS.map((q) => `manor_${q.id}`), 'onion_ghost', 'onion_ghost_happy', 'beet_bat', 'ghost_book'].map((n) => x.models.load(`rides/${n}`))), [shy, glad, bat, book] = L.slice(5);
    const off = (i: Instance): Instance => { i.visible = false; i.castShadow = false; return i; };
    const rooms = ROOMS.map((q, i) => { const k = off(put(x, L[i]!)); k.setMatrix(shift(...W(q.x, 0, q.z))); return k; });
    // 地毯和两根细轨，照着走的线铺
    const rug = new Build(), rail = new Build(), n = Math.round((S1 + 2) / PATH.step), rows = PATH.frames.slice(Math.round((S0 - 1.6) / PATH.step), n).filter((_, i) => i % 2 === 0);
    rows.forEach((f, i) => { for (const u of [-1.05, 1.05]) { rug.P.push(...W(f.p[0] + f.r[0] * u, 0.045, f.p[2] + f.r[2] * u)); rug.N.push(0, 1, 0); rug.U.push(u, i / 2); } if (i) { const a = i * 2; rug.I.push(a - 2, a - 1, a + 1, a - 2, a + 1, a); } });
    for (const u of [-0.72, 0.72]) rail.sweep(rows.map((f) => ({ c: W(f.p[0] + f.r[0] * u, 0.06, f.p[2] + f.r[2] * u), a: f.r, b: [0, 1, 0] as V3 })), 0.035, 0.03, 5);
    const rails = [rug.add(x.r, x.pal, 'manor-rug', 'canvas_red', false), rail.add(x.r, x.pal, 'manor-rail', 'metal_brass', false)].filter((q): q is Instance => q !== null).map(off);
    const ghosts = SPOTS.map(([room, gx, gy, gz], i): Ghost => ({ shy: off(put(x, shy!)), glad: off(put(x, glad!)), room, home: [gx, gy, gz], p: [gx, gy, gz], s: near(gx, gz), up: 0, lit: 0, won: 0, size: i === GIANT ? 2.7 : 1.3, seed: i * 1.7 }));
    const light = (radius: number, fill = false): PointLight => x.r.lights.add({ position: W(0, 0, 0), color: [1, 0.74, 0.42], intensity: 0, radius, shadow: false, fill });
    inside = {
      rooms, rails, ghosts, doors: DOORS.map(() => [off(put(x, doorM!)), off(put(x, doorM!))]), books: [0, 1, 2, 3].map(() => off(put(x, book!))), lights: [0, 1, 2, 3].map(() => light(12)), hand: light(6.5), fill: light(6, true),
      bats: BATS.map(([room, bx, by, bz]) => ({ i: off(put(x, bat!)), room, p: [bx, by, bz] as V3, s: near(bx, bz), wake: 0, lit: 0 })),
      cone: x.r.fxMeshes.add({ mesh: 'cone', position: W(0, 0, 0), color: [1, 0.72, 0.36], opacity: 0.16, tile: [0, 0], edge: [0, 0, 0.02, 0.55], fresnel: 1.1, fresnelMin: 0.25, soft: 0.8 }), halo: x.r.fxMeshes.add({ mesh: 'sphere', position: W(0, 0, 0), color: [1.4, 0.9, 0.45], opacity: 0.35, tile: [0, 0], fresnel: 0, soft: 0.1 }),
    };
    inside.cone.opacity = inside.halo.opacity = 0;
  })());
  let riding = false, state: 'in' | 'show' | 'end' = 'in', t = 0, n = 0, s = 0, aim = 0, pit = 0, wantA = 0, wantP = 0.05, last: [number, number] = [0, 0], mouse = false, camYaw = 0, score = 0, won = 0, combo = 0, since = 0, dim = 0, view = 0, room = 0, target: Ghost | null = null, giant = 0, bad = 0;
  const roomAt = (px: number, pz: number): number => { let b = 0, d = 1e9; ROOMS.forEach((q, i) => { const e = Math.max(Math.abs(px - q.x) - q.hw, Math.abs(pz - q.z) - q.hd); if (e < d) { d = e; b = i; } }); return b; };
  const hide = (): void => { const q = inside; if (!q) return; for (const i of [...q.rooms, ...q.rails, ...q.doors.flat(), ...q.books, ...q.bats.map((b) => b.i), ...q.ghosts.flatMap((g) => [g.shy, g.glad])]) i.visible = false; for (const l of [...q.lights, q.hand, q.fill]) l.intensity = 0; q.cone.opacity = q.halo.opacity = 0; };
  const reset = (): void => { const q = inside; if (!q) return; for (const g of q.ghosts) { g.up = g.lit = g.won = 0; g.p = [...g.home]; } for (const b of q.bats) b.wake = b.lit = 0; };
  /** 大门：外面的两扇往外开 */
  const gates = (k: number): void => { const a = k * 1.75; leaf[0]!.setMatrix(chain(porch, shift(-1.45, 0, 0, -a))); leaf[1]!.setMatrix(chain(porch, shift(1.45, 0, 0, Math.PI + a))); };
  const outside = (z: number): M4 => chain(base, shift(0, 0.17 + 0.35 * clamp((8 - z) / 2.1), z, Math.PI, z < 8 && z > 5.9 ? -0.16 : 0));
  const place = (m: M4, dt: number, live: boolean): void => {
    cart.setMatrix(m); if (live) { const d = x.player.puppet; d.act = giant && won > 0 && since < 1.4 ? 'cheer' : 'sit'; d.update(dt, chain(m, seat(cartM!, 'rider0')), { look: clamp(aim, -1, 1) * 0.7 }); }
    pal.act = live && since < 1 ? 'cheer' : 'sit'; pal.update(dt, chain(m, seat(cartM!, 'rider1')), { look: live ? clamp(aim * 0.6, -0.8, 0.8) : Math.sin(x.now() * 0.4) * 0.4 });
    lamp.setMatrix(chain(m, seat(cartM!, 'lamp'), shift(0, 0.08, 0, -aim, -pit)));
  };
  gates(0);
  return {
    id: 'manor', name: '洋葱公馆', verb: '坐上南瓜车', at: [{ x: item.x + ux * 11.6, z: item.z + uz * 11.6, r: 3.4 }], help: '鼠标（或拖动、方向键）转手里的灯 · 照住害羞的幽灵，它就笑了 · 倒挂着打瞌睡的蝙蝠别照', exit, views: true, warm,
    // 这会儿该照谁：偏多少、抬多少，附近有没有蝙蝠挡着
    aid: () => [target ? 1 : 0, wantA, wantP, ...(target ? aimAt(target.p) : [0, 0.05])],
    tick(dt) {
      n++; const far = Math.hypot(x.cam.eye[0] - item.x, x.cam.eye[2] - item.z), out = !riding || state === 'in';
      const show = out && far < 160; for (const i of [cart, lamp, ...leaf]) i.visible = riding ? (i === cart || i === lamp || state === 'in') : show; pal.inst.visible = riding || far < 90; for (const g of roam) g.visible = out && far < 200;
      if (out && far < 200 && n % (far < 70 ? 1 : 3) === 0) roam.forEach((g, i) => { const a = x.now() * (0.24 - i * 0.07) + i * 3, r = 9.5 + i * 2.5, up = 9 + i * 4.5 + Math.sin(x.now() * 0.9 + i) * 1.1; g.setMatrix(chain(base, shift(Math.sin(a) * r, up, Math.cos(a) * r * 0.85, a + Math.PI / 2, 0, Math.sin(x.now() * 1.7) * 0.12), Float32Array.of(1.7, 0, 0, 0, 0, 1.7, 0, 0, 0, 0, 1.7, 0, 0, 0, 0, 1))); });
      if (!riding && show && n % 4 === 0) { aim = Math.sin(x.now() * 0.5) * 0.4; pit = 0; place(outside(9), dt * 4, false); }
    },
    stop() { riding = false; indoor.set(null); hide(); gates(0); aim = pit = 0; place(outside(9), 0.05, false); x.sound.song(null); x.player.puppet.inst.visible = true; },
    enter() { riding = true; state = 'in'; t = s = aim = pit = wantA = score = won = combo = dim = view = room = giant = bad = 0; wantP = 0.05; since = 9; mouse = false; last = [NaN, NaN]; target = null; void warm(); reset(); x.hud.title('洋葱公馆', '把灯举稳，里头的都怕生'); x.sound.song('night'); },
    step(dt, c) {
      t += dt; since += dt; if (c.view) view = 1 - view;
      if (state === 'in') {
        // 门开了，车自己爬上门槛；布景没读完就在门口多等一会儿
        const wait = t > 1.3 && !inside, k = clamp((t - 0.7) / 1.1), z = 9 - Math.max(0, (wait ? 1.3 : t) - 1.3) * 1.5 - Math.max(0, t - 2) * 0.5; gates(k * k * (3 - 2 * k)); if (t > 0.7 && t - dt <= 0.7) x.sound.squeak(); const m = outside(z); place(m, dt, true);
        if (inside && z < 6.7) { state = 'show'; s = S0; camYaw = 0; indoor.set(MOOD); x.sound.thud(); }
        const a = item.yaw, p = posOf(m); x.player.puppet.inst.visible = true; return { eye: [p[0] + Math.sin(a) * 5.2 + Math.cos(a) * 1.3, y0 + 3.5, p[2] + Math.cos(a) * 5.2 - Math.sin(a) * 1.3], look: [p[0] - Math.sin(a) * 4, y0 + 2.1, p[2] - Math.cos(a) * 4], fov: 60, stiff: 6 };
      }
      const q = inside!; s = Math.min(S1, s + SPEED * dt * clamp((s - S0) / 2 + 0.35) * (room === 4 ? 0.86 : 1));
      const f = PATH.at(s), yaw = Math.atan2(f.t[0], f.t[2]), jig = Math.sin(s * 5) * 0.006, m = pose(W(f.p[0], 0.05 + Math.abs(jig), f.p[2]), yaw), was = room; room = roomAt(f.p[0], f.p[2]); if (room !== was) x.sound.squeak();
      // 灯往哪照：鼠标指着哪就照哪；推杆和拖动是一点点转过去
      const asp = 16 / 9, moved = Number.isFinite(last[0]) && (c.px !== last[0] || c.py !== last[1]); if (moved && !c.touch) mouse = true; last = [c.px, c.py];
      if (Math.abs(c.mx) + Math.abs(c.mz) > 0.05) { mouse = false; wantA += c.mx * dt * 2.1; wantP += c.mz * dt * 1.3; } else if (c.touch) { wantA += c.lookX * 0.9; wantP -= c.lookY * 0.9; }
      if (mouse) { wantA = Math.atan(c.px * Math.tan(0.53) * asp) / 0.56; wantP = Math.atan(c.py * Math.tan(0.53)) * 1.02 + 0.02; }
      wantA = clamp(wantA, -1.75, 1.75); wantP = clamp(wantP, -0.4, 1.05); aim += (wantA - aim) * (1 - Math.exp(-dt * 13)); pit += (wantP - pit) * (1 - Math.exp(-dt * 13)); dim = Math.max(0, dim - dt);
      place(m, dt, true);
      const from = apply(m, [0, 1.3, 1]), dir = heading(yaw, aim, pit), on = dim <= 0;
      // 光打在哪儿：这间屋子的墙、地、顶
      const R = ROOMS[room]!, lo = W(R.x - R.hw, 0, R.z - R.hd), hi = W(R.x + R.hw, R.h, R.z + R.hd); let reach = 14; for (let i = 0; i < 3; i++) if (Math.abs(dir[i]!) > 1e-3) { const e = ((dir[i]! > 0 ? hi[i]! : lo[i]!) - from[i]!) / dir[i]!; if (e > 0) reach = Math.min(reach, e); }
      // 幽灵：轮到了就从暗处冒出来；照够了就笑，飘上天
      target = null; let best = 1.4, hit: Ghost | null = null;
      for (const [i, g] of q.ghosts.entries()) {
        const big = i === GIANT, here = room === g.room && (g.room === 4 || (s > g.s - 11.5 && s < g.s + 3.2));
        if (g.room === 4 && !big) { const a = x.now() * 0.42 + (i - GIANT + 4) * (Math.PI / 2), r = 4.3 + Math.sin(x.now() * 0.8 + i) * 0.5; g.p = [50 + Math.sin(a) * r, 1.5 + Math.abs(Math.sin(x.now() * 2.4 + i)) * 0.5, 43 + Math.cos(a) * r]; }
        else { const k = big ? 0.12 : 0.22; g.p = [g.home[0] + Math.sin(x.now() * 0.9 + g.seed) * k, g.home[1] + Math.sin(x.now() * 1.5 + g.seed) * k * 0.7, g.home[2] + Math.cos(x.now() * 0.7 + g.seed) * k]; }
        g.up = ease(g.up, here || g.won ? 1 : 0, dt, here ? 4 : 6);
        if (g.won) g.won += dt;
        const e = aimAt(g.p), miss = Math.hypot(wrap(aim - e[0]!) * Math.cos(e[1]!), pit - e[1]!), wide = big ? 0.3 : 0.15; let shake = 0;
        if (here && !g.won && g.up > 0.4) {
          const w = Math.hypot(wrap(aim - e[0]!), pit - e[1]!) + (big ? 0.35 : 0) + (Math.abs(e[0]!) > 1.6 ? 9 : 0); if (w < best) { best = w; target = g; }
          if (miss < wide && on) { hit = g; g.lit += dt; shake = Math.sin(x.now() * 46) * 0.035 * g.size; if (g.lit > (big ? 2 : HOLD)) {
            g.won = 0.001; combo = since < 3.2 ? combo + 1 : 1; since = 0; won++; score += big ? 3 : 1; x.sound.squeak(); x.sound.chime(combo); const at = W(...g.p);
            for (let j = 0; j < (big ? 60 : 16); j++) { const a = Math.random() * 6.28, v = 0.8 + Math.random() * (big ? 3.4 : 1.6); x.r.particles.emit({ position: at, velocity: [Math.cos(a) * v, 0.6 + Math.random() * 2, Math.sin(a) * v], life: 0.9, size: 0.1, color: [2.4, 1.5, 0.6, 1], colorEnd: [2, 0.7, 1.4, 0], gravity: 1.5, drag: 1, additive: 1, shape: 'dot' }); }
            if (big) { giant = 1; x.sound.cheer(); x.hud.pop('大个子也笑了 +3'); } else if (combo === 3 || combo === 6 || combo % 10 === 0) x.hud.pop(`连着逗笑 ${combo} 只`);
          } } else g.lit = Math.max(0, g.lit - dt * 0.5);
        }
        const stay = g.room === 4 && !big && g.won > 0; const seen = g.up > 0.03 && (g.won < 2.1 || stay || (big && here)); g.shy.visible = seen && !g.won; g.glad.visible = seen && g.won > 0; if (!seen) continue;
        const lift = !g.won ? 0 : big || stay ? Math.abs(Math.sin(g.won * 5)) * 0.3 : g.won * g.won * 0.9, k = g.size * (g.won ? 1 + Math.sin(Math.min(1, g.won * 3) * Math.PI) * 0.25 : 0.35 + 0.65 * g.up) * (1 + g.lit * 0.12) * (g.won > 1.6 && !stay && !big ? Math.max(0.02, (2.1 - g.won) * 2) : 1), face = Math.atan2(f.p[0] - g.p[0], f.p[2] - g.p[2]);
        (g.won ? g.glad : g.shy).setMatrix(chain(shift(...W(g.p[0] + shake, g.p[1] - (1 - g.up) * 1.1 + lift, g.p[2]), face + (g.won ? Math.sin(g.won * (stay || big ? 4 : 7)) * 0.5 : 0), 0, Math.sin(x.now() * 2 + g.seed) * 0.09), Float32Array.of(k, 0, 0, 0, 0, k, 0, 0, 0, 0, k, 0, 0, 0, 0, 1)));
      }
      // 蝙蝠：照醒了就扑过来把灯扇灭
      for (const b of q.bats) {
        const here = room === b.room, e = aimAt([b.p[0], b.p[1] - 0.5, b.p[2]]); if (here && !b.wake && on && Math.hypot(wrap(aim - e[0]!) * Math.cos(e[1]!), pit - e[1]!) < 0.11 && s < b.s + 2.5) { b.lit += dt; if (b.lit > 0.32) { b.wake = 0.001; dim = 1.6; bad++; score = Math.max(0, score - 1); combo = 0; x.sound.bad(); x.sound.whoosh(); x.hud.pop('吵醒蝙蝠了，灯灭了 −1', false); } } else if (!b.wake) b.lit = Math.max(0, b.lit - dt);
        b.i.visible = here && b.wake < 2.4; if (!b.i.visible) continue; if (b.wake) { b.wake += dt; const k = Math.min(1, b.wake * 1.4), h = Math.max(0, b.wake - 0.7); b.i.setMatrix(shift(...W(mix(b.p[0], f.p[0] + f.t[0] * 2, k) + Math.sin(b.wake * 9) * 0.4, mix(b.p[1], 2.6, k) + h * 2.4, mix(b.p[2], f.p[2] + f.t[2] * 2, k)), b.wake * 5, 0, Math.sin(b.wake * 30) * 0.5)); }
        else b.i.setMatrix(chain(shift(...W(...b.p), Math.atan2(f.p[0] - b.p[0], f.p[2] - b.p[2]), 0, Math.sin(x.now() * 1.1 + b.s) * 0.12 + (b.lit > 0 ? Math.sin(x.now() * 40) * 0.08 : 0)), Float32Array.of(1.35, 0, 0, 0, 0, 1.35, 0, 0, 0, 0, 1.35, 0, 0, 0, 0, 1)));
      }
      // 书房里自己飘的书
      q.books.forEach((b, i) => { b.visible = room === 1 || (room === 0 && s > S0 + 9); if (b.visible) { const a = x.now() * 0.35 + i * 1.6; b.setMatrix(shift(...W(Math.sin(a) * (2.6 + i * 0.5), 3.7 + Math.sin(x.now() + i * 2) * 0.35 + i * 0.25, 25 + Math.cos(a) * 4), a * 2, 0.5, Math.sin(x.now() * 1.3 + i) * 0.4)); } });
      // 门：到跟前自己开，过去了再关
      DOORS.forEach(([dx, dz], i) => { const sd = near(dx, dz), k = i === 0 ? 0 : clamp(Math.min((s - sd + 4.6) / 1.9, (sd + 4.6 - s) / 1.2)), a = k * k * (3 - 2 * k) * 1.8, vis = Math.abs(s - sd) < 26 || (i === 5 && room === 4), h = PATH.at(sd), dm = pose(W(dx, 0, dz), i === 0 ? 0 : Math.round(Math.atan2(h.t[0], h.t[2]) / (Math.PI / 2)) * (Math.PI / 2)); q.doors[i]!.forEach((l, j) => { l.visible = vis; if (vis) l.setMatrix(chain(dm, shift(j ? 1.45 : -1.45, 0, 0, j ? Math.PI + a : -a))); }); });
      ROOMS.forEach((_, i) => { const next = PATH.at(Math.min(S1, s + 5)), back = PATH.at(Math.max(0, s - 6)); q.rooms[i]!.visible = i === room || i === roomAt(next.p[0], next.p[2]) || i === roomAt(back.p[0], back.p[2]); }); for (const i of q.rails) i.visible = true;
      // 灯：手里一盏、照着的地方一盏、这间两盏、下一间两盏
      const flick = 0.93 + 0.07 * Math.sin(x.now() * 13) * Math.sin(x.now() * 7.3), lv = on ? 1 : Math.random() < 0.12 ? 0.35 : 0.04, near0 = Math.max(0.6, reach - 1.1);
      [room, Math.min(4, room + 1)].forEach((ri, j) => ROOMS[ri]!.lamps.forEach(([lx, ly, lz, col, pw, rad], k) => { const l = q.lights[j * 2 + k]!; [l.x, l.y, l.z] = W(lx, ly, lz); l.color = col; l.radius = rad; l.intensity = j && ri === room ? 0 : pw * (giant && ri === 4 ? 1.5 : 1) * (k ? 1 : flick); }));
      [q.hand.x, q.hand.y, q.hand.z] = [from[0] + dir[0] * near0, from[1] + dir[1] * near0, from[2] + dir[2] * near0]; q.hand.intensity = 2.6 * lv; q.hand.radius = 3.4 + reach * 0.22;
      [q.fill.x, q.fill.y, q.fill.z] = apply(m, [0, 2.4, -1.4]); q.fill.color = [0.85, 0.66, 0.9]; q.fill.intensity = 0.55;
      const long = Math.min(reach, hit ? Math.hypot(...W(...hit.p).map((v, i) => v - from[i]!)) + 0.6 : 99), wide = long * 0.15; q.cone.position[0] = from[0]; q.cone.position[1] = from[1]; q.cone.position[2] = from[2]; q.cone.scale = [wide, long, wide]; q.cone.yaw = Math.atan2(dir[0], dir[2]); q.cone.pitch = Math.PI / 2 - Math.asin(dir[1]); q.cone.opacity = lv * (hit ? 1.5 : 1);
      q.halo.position[0] = from[0] + dir[0] * 0.18; q.halo.position[1] = from[1] + dir[1] * 0.18; q.halo.position[2] = from[2] + dir[2] * 0.18; q.halo.scale = [0.13, 0.13, 0.13]; q.halo.opacity = lv;
      x.hud.score(`逗笑 ${score} / ${FULL}`);
      if (s >= S1) {
        riding = false; const md = medal(score, 12, 19, 25);
        x.hud.result({ ride: 'manor', name: '洋葱公馆', medal: md, lines: [`逗笑 ${won} 只，得 ${score} 分`, giant ? '舞厅里的大个子也笑了' : '舞厅里的大个子还在害羞', bad ? `吵醒 ${bad} 只蝙蝠` : '一只蝙蝠都没吵醒'] }); return null;
      }
      camYaw += wrap(yaw - camYaw) * (1 - Math.exp(-dt * 3.2)); const cy = camYaw - aim * 0.44, cp = pit * 0.3; x.player.puppet.inst.visible = view === 0;
      if (view === 1) { const e = apply(m, [-0.4, 1.75, 0.15]); return { eye: e, look: [e[0] + Math.sin(cy) * 6, e[1] + Math.tan(cp) * 6 - 0.1, e[2] + Math.cos(cy) * 6], fov: 64, stiff: 0, far: 90 }; }
      const c0 = apply(m, [0, 0, 0]), e: V3 = [c0[0] - Math.sin(cy) * 3.3, c0[1] + 2.55 - cp * 0.8, c0[2] - Math.cos(cy) * 3.3];
      for (const [i, w] of [[0, 0.35], [2, 0.35]] as const) { const inDoor = DOORS.some(([dx, dz]) => Math.hypot(W(dx, 0, dz)[0] - e[0], W(dx, 0, dz)[2] - e[2]) < 1.5); if (!inDoor) e[i] = clamp(e[i]!, (i ? lo[2] : lo[0]) + w - (roomAt(e[0] - AWAY[0], e[2] - AWAY[2]) !== room ? 99 : 0), (i ? hi[2] : hi[0]) - w + (roomAt(e[0] - AWAY[0], e[2] - AWAY[2]) !== room ? 99 : 0)); }
      return { eye: e, look: [c0[0] + Math.sin(cy) * 5, c0[1] + 1.5 + Math.tan(cp) * 7, c0[2] + Math.cos(cy) * 5], fov: 61, stiff: 12, far: 90 };
    },
  };
  /** 从灯到那一点：相对车头偏多少（右为正）、抬多少 */
  function aimAt(p: V3): [number, number] { const f = PATH.at(s), yaw = Math.atan2(f.t[0], f.t[2]), a = [f.p[0] + Math.sin(yaw), 1.35, f.p[2] + Math.cos(yaw)], d = [p[0] - a[0]!, p[1] - a[1]!, p[2] - a[2]!]; return [wrap(yaw - Math.atan2(d[0]!, d[2]!)), Math.atan2(d[1]!, Math.hypot(d[0]!, d[2]!))]; }
}
/** 车头朝 yaw，灯往右偏 a、往上抬 p：照向哪 */
const heading = (yaw: number, a: number, p: number): V3 => [Math.sin(yaw - a) * Math.cos(p), Math.sin(p), Math.cos(yaw - a) * Math.cos(p)];
