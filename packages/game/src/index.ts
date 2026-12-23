// 茄子乐园：把地、树、房子、设施、人放到一起，一帧帧往前走。界面（DOM）在 apps/web，两边只靠 Hud 接口说话。
import { Renderer, createGpuContext, type QualityController } from '@dream/engine';
import { createSky, type Sky, type SkyOptions } from '@dream/nature';
import { SPAWN, World, coast, inland, wrap, type V3 } from '@qie/park';
import { Camera, type View } from './camera';
import { Crowd } from './crowd';
import { hideGold } from './gold';
import type { Hud } from './hud';
import { applyLook } from './look';
import { createModels, type Models } from './models';
import { createPalette, type Palette } from './palette';
import { Player, idle, type Controls } from './player';
import { Puppet, TRIO, isKin, pose, type Kin } from './puppet';
import { beanstalk } from './rides/beanstalk';
import { claw, ringToss, whack } from './rides/booths';
import { bumper } from './rides/bumper';
import { carousel } from './rides/carousel';
import { coaster } from './rides/coaster';
import { comet } from './rides/comet';
import { ferris } from './rides/ferris';
import { flume } from './rides/flume';
import { glide } from './rides/glide';
import { kart } from './rides/kart';
import { manor } from './rides/manor';
import type { Ctx, Ride } from './rides/ride';
import { ship } from './rides/ship';
import { teacups } from './rides/teacups';
import { loadSave, store, type SaveData } from './save';
import { createShow } from './show';
import { createSound, type Sound } from './sound';
import { train } from './train';
import { buildPark, type Built } from './world/build';
import { createCurbs } from './world/curbs';
import { indoor } from './world/indoor';
import { createNature, trunks } from './world/nature';
import { createNear } from './world/near';
import { createSkyBaker } from './world/skybake';
import { createTerrain, createWater, loadGround } from './world/terrain';
import { createCoasterTrack, createRailway } from './world/tracks';

export interface GameOptions { base: string; hour?: number; onStage?: (label: string, k: number) => void; onError?: (m: string) => void; phone?: boolean; hud: Hud; /** 画质档和动态分辨率；不给 = 全开、不调 */ quality?: QualityController; /** 逛园子的客人有多少 */ guests?: number; input: () => Controls }
export interface Game { r: Renderer; sky: Sky; pal: Palette; models: Models; built: Built; world: World; player: Player; cam: Camera; save: SaveData; sound: Sound; rides: Ride[]; /** 种下的树（画地图用） */ trees: readonly { x: number; z: number; k: number; kind: string }[]; readonly riding: Ride | null; /** 现在是大中小哪一只 */ readonly who: Kin; become(k: Kin): Promise<void>; board(id: string): void; leave(): void; wear(hat: string | null): Promise<void>; /** 时间走不走 */ flow: boolean; /** 固定机位（截图用）；null = 跟着主角 */ fixed: View | null; setHour(h: number): void; frame(dt: number): void; stats(): Record<string, unknown> }

export async function createGame(canvas: HTMLCanvasElement, o: GameOptions): Promise<Game> {
  const stage = o.onStage ?? (() => {}), t0 = performance.now(), took: Record<string, number> = {}, mark = (n: string): void => { took[n] = Math.round(performance.now() - t0); };
  stage('点灯', 0.05);
  const r = await Renderer.create(await createGpuContext(canvas), { onError: o.onError ?? console.error, maxParticles: o.phone ? 5000 : 14000,
    // 园子里不下雪不下雨，也没有这几样料子：不编进着色器，平板上一帧省两三毫秒
    omit: ['weather', 'layers', 'detail', 'hair', 'skin', ...(o.phone ? (['mirror'] as const) : [])], ...o.quality?.options });
  applyLook(r, o.phone);
  const [pal, { ground, control }] = await Promise.all([createPalette(r, o.base), loadGround(o.base)]);
  mark('palette');
  const models = await createModels(r, pal, o.base, o.phone), world = new World(ground);
  stage('铺路', 0.25);
  await createTerrain(r, o.base, ground, control, o.phone ? 512 : 1024, o.phone);
  createWater(r, ground);
  createCurbs(r, pal, ground);
  mark('terrain');
  stage('盖房子', 0.4);
  const small = createNear(o.phone ? 0.6 : 1);
  const built = await buildPark(r, pal, models, world, small, o.phone);
  for (const q of createCoasterTrack(r, pal, ground, o.phone).posts) world.add({ x: q.x, z: q.z, r: 0.45, y0: -2, y1: q.y, cam: false });
  const rails = createRailway(r, pal, ground, o.phone);
  // 铁路过河的木架桥：走得上去，桥下的水边穿不过去
  const high = rails.frames.filter((f) => f.p[1] - ground.at(f.p[0], f.p[2]) > 0.55);
  for (const f of high) world.decks.push({ x0: f.p[0] - 1.5, x1: f.p[0] + 1.5, z0: f.p[2] - 1.5, z1: f.p[2] + 1.5, y: (x, z) => (Math.abs((x - f.p[0]) * f.r[0] + (z - f.p[2]) * f.r[2]) < 1.15 && Math.abs((x - f.p[0]) * f.t[0] + (z - f.p[2]) * f.t[2]) < 0.6 ? f.p[1] - 0.1 : null) });
  mark('build');
  stage('种树', 0.65);
  const nature = await createNature(r, o.base, ground, pal.get('timber_dark'), o.phone);
  for (const t of trunks(nature.spots)) world.add({ x: t.x, z: t.z, r: t.r, y0: -2, y1: 40, cam: false });
  mark('nature');
  const envSize = o.phone ? 256 : 512, skyLook: SkyOptions = { ground: ground.at, envSize, onApply: (d) => {
    const dark = 1 - d.day;
    pal.night(dark < 0.25 ? 0 : (dark - 0.25) / 0.75);
    for (const l of built.lamps) l.light.intensity = dark < 0.3 ? 0 : l.power * 2.4 * Math.min(1, (dark - 0.3) * 2);
    // 太阳暖一点、天光收一点：晒着的一面发金，影子里才有颜色
    const { light } = r, warm = d.day * (1 - d.low), sun = [1.16, 1, 0.76];
    light.color = light.color.map((v, i) => v * (1 + (sun[i]! - 1) * warm)) as V3;
    light.ambientSky = light.ambientSky.map((v, i) => v * [0.82, 0.86, 0.98][i]!) as V3;
    Object.assign(r.fog, { start: 160, end: 1500, opacity: Math.min(r.fog.opacity, 0.72) });
  } }, sky = createSky(r, skyLook), baker = createSkyBaker(r, skyLook, envSize);
  sky.weather = 'clear';
  const setHour = (h: number): void => { sky.hour = h; baker.apply(sky); };
  setHour(o.hour ?? 16);
  stage('叫醒玩偶', 0.85);
  const save = loadSave();
  // 大中小三只都在园子里：一只是你，另外两只等在大门口，走过去可以换
  const kin = Object.fromEntries(await Promise.all((Object.keys(TRIO) as Kin[]).map(async (k) => [k, new Puppet(r, await models.load(`cast/${k}`))] as const))) as Record<Kin, Puppet>;
  let who: Kin = isKin(save.who) ? save.who : 'eggplant'; const waiting = new Map<Kin, { p: V3; yaw: number }>();
  const player = new Player(kin[who], world, SPAWN), cam = new Camera(r, canvas, (x, z) => ground.at(x, z));
  mark('hero');
  let time = 0, riding: Ride | null = null, near: Ride | null = null, gate = 0, zone = '', shots: string[] = [], calm = 0, lastAt = performance.now(), hourAt = sky.hour;
  const sound = createSound(o.base), crowd = new Crowd(r, models, world, o.phone ? 85 : 150);
  // 拍照：等这一帧画完再从画布上取
  const hud: Hud = { ...o.hud, photo: (_u, caption) => void shots.push(caption), result: (q) => {
    const old = save.medals[q.ride] ?? 0; if (q.medal > old) save.medals[q.ride] = q.medal; store(save); if (q.medal) sound.fanfare(q.medal); player.busy = q.medal ? 'cheer' : null; o.hud.result(q);
  } };
  const x: Ctx = { r, pal, models, world, player, cam, hud, sound, crowd, near: small, now: () => time, dark: () => 1 - sky.day };
  const need: [string, (c: Ctx) => Promise<Ride>][] = [['rides/coaster_lead', coaster], ['rides/ferris_wheel', ferris], ['rides/carousel_rotor', carousel], ['rides/teacups_table', teacups], ['rides/bumper_corn', bumper], ['rides/pod_ring', beanstalk], ['rides/ship_hull', ship], ['rides/flume_boat', flume], ['rides/kart_a', kart], ['rides/glider', glide], ['rides/manor_cart', manor], ['rides/pea_rocket', comet], ['rides/train_coach', (c) => train(c, rails)], ['street/booth_ring', ringToss], ['street/whack_radish', whack], ['street/claw_head', (c) => claw(c, save)]];
  const rides = await Promise.all(need.filter(([id]) => models.has(id)).map(([, f]) => f(x)));
  await crowd.fill(o.guests ?? (o.phone ? 26 : 64));
  const show = await createShow(x, built.items), gold = await hideGold(x, save);
  mark('rides');
  player.onStep = (kind, p, v) => { if (kind === 'step') sound.step(v, ground.at(p[0], p[2]) < p[1] - 0.05 || coast(p[0], p[2]) > 20); else if (kind === 'land') sound.squeak(); };
  const wear = async (hat: string | null): Promise<void> => { save.hat = hat; store(save); kin[who].wear(hat ? await models.load(`hats/${hat}`) : null); };
  const fit = (sit: boolean): void => { player.puppet.scale = TRIO[who][sit ? 'sit' : 'walk']; };
  [...(Object.keys(TRIO) as Kin[])].filter((k) => k !== who).forEach((k, i) => { kin[k].scale = TRIO[k].walk; const x0 = SPAWN.x + (i ? 1 : -1) * 2.6, z0 = SPAWN.z - 4.5; waiting.set(k, { p: [x0, ground.at(x0, z0), z0], yaw: (i ? -1 : 1) * 0.35 }); });
  fit(false);
  /** 换一只茄子：换下来的那只留在对方站的地方 */
  const become = async (k: Kin): Promise<void> => {
    if (k === who || riding) return;
    const old = who, spot = waiting.get(k)!; kin[old].wear(null); waiting.delete(k); waiting.set(old, { p: [...spot.p], yaw: spot.yaw });
    who = k; save.who = k; player.puppet = kin[k]; fit(false); player.busy = 'cheer'; setTimeout(() => { if (player.busy === 'cheer') player.busy = null; }, 1200); sound.squeak(); await wear(save.hat);
  };
  if (save.hat && models.has(`hats/${save.hat}`)) await wear(save.hat);
  const ZONES: [string, string, number, number, number][] = [['茄子大街', '往前走就是城堡', 0, 120, 26], ['喷泉广场', '每条路都通向一个地标', 0, 52, 26], ['茄子城堡', '', 0, -66, 30], ['水晶矿山', '过山车从山里穿过去', 92, -44, 40], ['海风码头', '摩天轮在栈桥尽头', 216, 50, 34], ['甜品园', '', 82, 108, 36], ['收成林', '风车和谷仓', -116, 46, 34], ['魔豆山坡', '', -108, -64, 28], ['椒火岛', '火山里漂出来的船', -224, 84, 40], ['糖霜赛道', '蛋糕底下跑两圈', 172, 134, 26], ['蒲公英崖', '塔顶上能看见整座岛', -166, 146, 24], ['月光湾', '老宅里有动静，天文台要发射', 4, -188, 30], ['海盗湾', '', -74, 100, 20], ['欢迎来到茄子乐园', '穿过大门，沿着大街往前走', 0, 172, 24]];
  const enter = (q: Ride, g = 0): void => { riding = q; near = null; hud.prompt(null); hud.riding(q.help, q.views); fit(true); cam.cut(1.2); calm = 0.4; q.enter(g); player.dizzy = 0; };
  const quit = (): void => { if (!riding) return; riding.stop(); sound.song(null); const e = riding.exit; riding = null; fit(false); hud.riding(null); hud.meter(null); hud.score(null); hud.frame(false); cam.cut(1.2); calm = 0.8; const d = player.dizzy; player.teleport(e.x, e.z, e.yaw); player.dizzy = d; };
  const game: Game = {
    r, sky, pal, models, built, world, player, cam, save, sound, rides, trees: nature.spots, fixed: null, flow: true, setHour(h) { hourAt = h; setHour(h); }, wear,
    get riding() { return riding; }, get who() { return who; }, become,
    board(id) { const q = rides.find((k) => k.id === id); if (q) { if (riding) quit(); player.teleport(q.at[0]!.x, q.at[0]!.z, 0); enter(q); } },
    leave: quit,
    frame(dt) {
      time += dt; calm -= dt;
      if (game.flow) { hourAt = (hourAt + dt / 75) % 24; if (hourAt > 23.2 || hourAt < 6.6) hourAt = 7; if (!indoor.on && Math.abs(hourAt - sky.hour) > 0.12) setHour(hourAt); }
      const c = game.fixed ? idle() : o.input();
      if (calm > 0) { c.act = c.jump = c.click = false; if (riding) c.hold = false; }
      for (const q of rides) q.tick(dt);
      let v: View | null = null;
      if (riding) { v = riding.step(dt, c); if (!v) quit(); else v.eye[1] = Math.max(v.eye[1], ground.at(v.eye[0], v.eye[2]) + 0.35); }
      else {
        near = null; let best = 1e9;
        for (const q of rides) q.at.forEach((g, i) => { const d = Math.hypot(player.p[0] - g.x, player.p[2] - g.z); if (d < g.r && d < best && (q.id !== 'train' || (q as Ride & { inTown(): boolean }).inTown())) { best = d; near = q; gate = i; } });
        const q = near as Ride | null;
        const pal2 = q ? undefined : [...waiting].find(([, s]) => Math.hypot(player.p[0] - s.p[0], player.p[2] - s.p[2]) < 1.9)?.[0];
        hud.prompt(q ? `${q.verb} · ${q.name}` : pal2 ? `换成 · ${TRIO[pal2].name}` : null);
        const z = ZONES.find((k) => Math.hypot(player.p[0] - k[2], player.p[2] - k[3]) < k[4])?.[0] ?? '';
        if (z && z !== zone) { zone = z; const k = ZONES.find((n) => n[0] === z)!; hud.title(k[0], k[1]); }
        if (q && c.act) { player.update(dt, idle()); enter(q, gate); } else { if (pal2 && c.act) void become(pal2); player.update(dt, c); }
      }
      for (const [k, s] of waiting) { const d = Math.hypot(player.p[0] - s.p[0], player.p[2] - s.p[2]), b = kin[k]; b.inst.visible = Math.hypot(cam.eye[0] - s.p[0], cam.eye[2] - s.p[2]) < 150; if (!b.inst.visible) continue; if (d < 9 && !riding) s.yaw += wrap(Math.atan2(player.p[0] - s.p[0], player.p[2] - s.p[2]) - s.yaw) * Math.min(1, dt * 3); b.act = d < 5 && !riding ? 'wave' : 'idle'; b.update(dt, pose(s.p, s.yaw)); }
      cam.apply(dt, game.fixed ?? v ?? player.view(dt, c));
      crowd.update(dt, cam.eye, riding ? [0, -99, 0] : player.p, player.puppet.radius); show.update(dt, hourAt); baker.update();
      world.people = [...crowd.softs, ...show.softs, ...[...waiting].map(([k, s]) => ({ x: s.p[0], y: s.p[1], z: s.p[2], r: kin[k].radius }))]; gold.update(dt);
      nature.update(cam.eye); built.cull(cam.eye); small.update(cam.eye);
      r.pusher.position = [...player.p] as V3; r.pusher.radius = 0.7; r.wind.strength = 0.5;
      sky.update(dt, cam.eye, cam.forward);
      sound.update(dt, () => ({ hour: hourAt, weather: 'clear', festival: false, town: 0.25, trees: 0.5, water: Math.max(0, 1 - Math.max(0, Math.min(coast(player.p[0], player.p[2]) - 6, -inland(player.p[0], player.p[2]))) / 24), people: crowd.near(player.p, 22) * 1.5, indoors: 0, height: Math.max(0, cam.eye[1] - 4) }));
      r.updateFx(dt);
      o.quality?.frame(r, canvas.clientWidth, canvas.clientHeight, performance.now() - lastAt); lastAt = performance.now();
      indoor.frame(r, pal, () => setHour(hourAt));
      r.render(time);
      o.quality?.rendered(r);
      if (shots.length) { const list = shots; shots = []; canvas.toBlob((b) => { if (b) for (const k of list) o.hud.photo(URL.createObjectURL(b), k); }, 'image/jpeg', 0.86); }
    },
    stats: () => ({ took, missing: built.missing, lamps: built.lamps.length, trees: nature.spots.length, rides: rides.length, tris: r.stats.triangles, draws: r.stats.drawCalls, p: player.p.map((v) => Math.round(v * 10) / 10) }),
  };
  cam.apply(1, { ...player.view(0.1, idle()), stiff: 0 });
  crowd.update(0.1, cam.eye, player.p);
  await r.ready();
  mark('ready');
  return game;
}
