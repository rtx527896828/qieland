import { describe, expect, it } from 'vitest';
import { BOOTHS, BRIDGES, COASTER, HUB, ITEMS, MARKS, PATHS, RAIL, RIDES, SPAWN, STATIONS, World, buildGround, coast, heights, inland, pathGap, railGap, startCoaster, stepCoaster } from './index';

const ground = buildGround(heights());
describe('过山车', () => {
  it('一圈跑得完，不会停在半路', () => {
    const c = startCoaster(); let t = 0, top = 0, low = 9, high = 0;
    for (; !c.done && t < 120; t += 1 / 60) { stepCoaster(c, 1 / 60); top = Math.max(top, c.v); low = Math.min(low, c.g); high = Math.max(high, c.g); }
    expect(c.done).toBe(true); expect(t).toBeGreaterThan(45); expect(t).toBeLessThan(75);
    expect(top).toBeGreaterThan(22); expect(low).toBeLessThan(0.2); expect(high).toBeLessThan(6.01);
  });
  it('轨道不钻地，两段之间过得了车', () => {
    const F = COASTER.frames;
    for (const f of F) expect(f.p[1] - ground.at(f.p[0], f.p[2])).toBeGreaterThan(0.6);
    for (let i = 0; i < F.length; i += 3) for (let j = i + 24; j < F.length; j += 3) { if (F.length - j + i < 24) continue; const a = F[i]!.p, b = F[j]!.p; if (Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) < 3.4) throw new Error(`第 ${i} 和第 ${j} 帧挨得太近`); }
    expect(MARKS.liftTo).toBeGreaterThan(MARKS.liftFrom);
  });
});
describe('园区', () => {
  it('铁路在岛上，不下水；桥那一段除外', () => { for (const [x, z] of RAIL) if (inland(x, z) < -4) { expect(coast(x, z)).toBeGreaterThan(8); expect(ground.at(x, z)).toBeGreaterThan(1); } });
  it('路都在地面上，坡走得上去', () => {
    for (const p of PATHS) for (let i = 0; i + 1 < p.line.length; i++) { const [a, b] = [p.line[i]!, p.line[i + 1]!], n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 2); for (let k = 0; k < n; k++) { const x = a[0] + ((b[0] - a[0]) * k) / n, z = a[1] + ((b[1] - a[1]) * k) / n; if (inland(x, z) > -5 || coast(x, z) < 12) continue; expect(ground.normal(x, z)[1], `${x},${z}`).toBeGreaterThan(0.8); } }
  });
  it('上车的地方都挨着路', () => { for (const r of [...Object.values(RIDES), ...Object.values(BOOTHS)].filter((q) => !/ferris/.test(q.id))) expect(pathGap(r.x, r.z), r.id).toBeLessThan(26); });
  it('摆件不压在铁轨上', () => { const bad = ITEMS.filter((i) => !/castle|bridge|hydrangea|tulips/.test(i.id) && railGap(i.x, i.z) < 1.6).map((i) => `${i.id} ${i.x.toFixed(1)},${i.z.toFixed(1)}`); expect(bad).toEqual([]); });
  it('四个站在铁路边', () => { for (const s of STATIONS) expect(railGap(188 * Math.sin(s.a), 10 + 157 * Math.cos(s.a))).toBeLessThan(1); });
});
describe('走路', () => {
  it('墙挡得住，也能贴着滑过去', () => {
    const w = new World(ground); w.add({ x: SPAWN.x, z: SPAWN.z - 3, hw: 4, hd: 0.5, yaw: 0, y0: -5, y1: 9 }); let p: [number, number, number] = [SPAWN.x, 2.4, SPAWN.z];
    for (let i = 0; i < 100; i++) { const [x, z] = w.move(p, 0.02, -0.1); p = [x, 2.4, z]; }
    expect(p[2]).toBeGreaterThan(SPAWN.z - 2.6); expect(p[0]).toBeGreaterThan(SPAWN.x + 1);
  });
  it('广场是平的', () => { for (let a = 0; a < 6; a += 0.5) expect(ground.at(HUB.x + 20 * Math.sin(a), HUB.z + 20 * Math.cos(a))).toBeCloseTo(ground.at(HUB.x, HUB.z), 1); });
  it('两座桥两头的地面和桥面接得上，路正对着桥', () => {
    for (const b of BRIDGES) for (const s of [-1, 1]) for (const d of [-0.5, 0, 1, 2, 4]) { const z = b.z + s * (b.hd + d); for (const u of [-1, 0, 1]) expect(ground.at(b.x + u * (b.hw - 0.3), z), `${b.x},${z}`).toBeGreaterThan(2.25); expect(pathGap(b.x, z)).toBeLessThan(-1.5); }
  });
  it('人站在格子边上也查得到隔壁格子的障碍；人和人不叠在一起', () => {
    const w = new World(ground); w.add({ x: HUB.x + 0.3, z: HUB.z, r: 0.2, y0: 0, y1: 5 });
    const [x] = w.move([HUB.x - 0.1, 2.4, HUB.z], 0, 0, 0.3); expect(Math.abs(x - HUB.x - 0.3)).toBeGreaterThan(0.49);
    const [a] = new World(ground).move([10.2, 2.4, 60], -0.1, 0, 0.3, 1.2, [{ x: 10, y: 2.4, z: 60, r: 0.3 }]); expect(a).toBeGreaterThan(10.59);
  });
  it('走不进海里', () => {
    const w = new World(ground); let p: [number, number, number] = [SPAWN.x, 2.4, SPAWN.z];
    for (let k = 0; k < 400; k++) { const [x, z] = w.move(p, 0.01, 0.15); p = [x, w.floor(x, z, p[1]), z]; }
    expect(p[1]).toBeGreaterThan(-0.1); expect(p[2]).toBeGreaterThan(184);
  });
});
