// 热闹：喷泉的水、火车和烟囱的烟、傍晚的花车巡游、入夜的烟花。
import { createFireworks } from './fireworks';
import { HUB, clamp, rng, wrap, type Soft, type V3 } from '@qie/park';
import { Puppet, pose } from './puppet';
import { chain, put, seat, spin, type Ctx } from './rides/ride';
import { onSmoke } from './train';
import type { Item } from '@qie/park';
import { local } from './world/build';
import type { Loaded, Meta } from './models';

/** 巡游的路：城堡门口 → 下坡过桥 → 绕喷泉半圈 → 大街到大门，再原路回 */
const WAY: readonly [number, number][] = [[0, -58], [0, -30], [0, -13], [0, 23], [0, 34], [9, 39], [14.5, 48], [14.5, 57], [9, 66], [0, 71], [0, 77.5], [2.6, 80.5], [0, 84], [0, 108.5], [-2.4, 112], [0, 115.5], [0, 146]];
export const PARADE = { from: 18.7, to: 20 }, FIRE = { from: 20, to: 21.4 };

export async function createShow(x: Ctx, items: { item: Item; y: number; meta: Meta }[]): Promise<{ update(dt: number, hour: number): void; readonly marching: boolean; readonly softs: Soft[] }> {
  const L = [0]; for (let i = 1; i < WAY.length; i++) L.push(L[i - 1]! + Math.hypot(WAY[i]![0] - WAY[i - 1]![0], WAY[i]![1] - WAY[i - 1]![1]));
  const len = L.at(-1)!, rnd = rng(5), at = (s: number): { x: number; z: number; yaw: number } => { let i = 1; while (i < L.length - 1 && L[i]! < s) i++; const a = WAY[i - 1]!, b = WAY[i]!, t = clamp((s - L[i - 1]!) / (L[i]! - L[i - 1]!)); return { x: a[0] + (b[0] - a[0]) * t, z: a[1] + (b[1] - a[1]) * t, yaw: Math.atan2(b[0] - a[0], b[1] - a[1]) }; };
  // 队伍：两只领头、大茄子、后面三排跟着跳的
  const troupe: { d: Puppet; back: number; side: number; p: V3; yaw: number }[] = [];
  const join = async (kind: string, back: number, side: number, hat?: string): Promise<void> => { const d = new Puppet(x.r, await x.models.load(`cast/${kind}`)); if (hat && x.models.has(`hats/${hat}`)) d.wear(await x.models.load(`hats/${hat}`)); troupe.push({ d, back, side, p: [0, 0, 0], yaw: 0 }); };
  await Promise.all([join('eggplant', 0, 0, 'hat_captain'), join('eggplant_giant', 6.5, 0), join('tomato', 3, -1.8, 'hat_party'), join('carrot', 3, 1.8, 'hat_crown'), join('mushroom', 11, -1.7), join('pumpkin', 11, 0), join('avocado', 11, 1.7), join('chili', 13.6, -1.7, 'hat_wizard'), join('onion', 13.6, 0), join('croissant', 13.6, 1.7, 'hat_chef'), join('broccoli', 16.2, -1.2), join('pea', 16.2, 1.2, 'hat_flower')]);
  const castle = items.find((i) => i.item.id === 'arch/castle'), tips: V3[] = Object.entries(castle?.meta.sockets ?? {}).filter(([k]) => k.startsWith('fire')).map(([, s]) => local(castle!.item, castle!.y, s.p));
  const fire = createFireworks(x.r, rnd, (d) => x.sound.bang(d));
  const fountain = items.find((i) => i.item.id === 'arch/fountain'), fs = fountain?.meta.sockets ?? {}, stacks = items.filter((i) => /shop_[148]$/.test(i.item.id)).map((i): V3 => [i.item.x + (i.item.x > 0 ? 6 : -6), i.y + i.meta.max[1] - 0.3, i.item.z + 3]);
  const emit = x.r.particles.emit.bind(x.r.particles), lum = (): number => 0.12 + 0.88 * (1 - x.dark());
  onSmoke((p, v) => { const k = lum(); for (let i = 0; i < 3; i++) emit({ position: [p[0], p[1] + i * 0.1, p[2]], velocity: [(rnd() - 0.5) * 0.4, 1.4 + rnd(), (rnd() - 0.5) * 0.4], life: 2.6 + rnd(), size: 0.22, sizeEnd: 1 + v * 0.05, color: [0.95 * k, 0.93 * k, 0.97 * k, 0.55], colorEnd: [k, k, k, 0], gravity: -0.3, drag: 0.7, shape: 'dot', rotation: rnd() * 6 }); });
  // 风车的叶片
  const mill = items.find((i) => i.item.id === 'arch/windmill'), sails = mill && x.models.has('arch/windmill_sails') ? put(x, await x.models.load('arch/windmill_sails')) : null, hub = mill ? chain(pose([mill.item.x, mill.y, mill.item.z], mill.item.yaw), seat({ meta: mill.meta } as Loaded, 'axle')) : null; let turn = 0;
  let s = -1, wet = 0, puff = 0, confetti = 0, clap = 0, firing = false;
  return {
    get marching() { return s >= 0; },
    get softs() { return s < 0 ? [] : troupe.map((t) => ({ x: t.p[0], y: t.p[1], z: t.p[2], r: t.d.radius })); },
    update(dt, hour) {
      const p = x.player.p;
      if (sails && hub) { turn += dt * 0.42; sails.setMatrix(chain(hub, spin('z', turn))); }
      if (fountain && Math.hypot(x.cam.eye[0] - HUB.x, x.cam.eye[2] - HUB.z) < 70) {
        const k = lum(); wet += dt * 260; const drop = (o: V3, v: V3, life: number, size = 0.035): void => emit({ position: o, velocity: v, life, size, color: [0.8 * k, 0.9 * k, k, 0.62], colorEnd: [0.8 * k, 0.9 * k, k, 0.1], gravity: 9.81, stretch: 0.05, shape: 'dot' });
        for (; wet > 1; wet--) {
          const a = rnd() * Math.PI * 2, c = Math.cos(a), n = Math.sin(a), roll = rnd();
          if (roll < 0.34) { const j = fs['jet']?.p ?? [0, 6, 0]; drop([HUB.x, fountain.y + j[1]!, HUB.z], [c * (0.5 + rnd() * 0.5), 3.2 + rnd() * 1.3, n * (0.5 + rnd() * 0.5)], 1, 0.04); }
          else { const r = fs[roll < 0.6 ? 'rim2' : 'rim1']?.p ?? [2, 3, 0], q = Math.abs(r[0]!) || 2, h = r[1]!; drop([HUB.x + c * q, fountain.y + h, HUB.z + n * q], [c * 0.55, -0.2, n * 0.55], Math.sqrt((2 * Math.max(0.3, roll < 0.6 ? h - (fs['rim1']?.p[1] ?? 2) : h - 0.6)) / 9.81), 0.03); }
        }
      }
      puff -= dt; if (puff < 0 && stacks.length) { puff = 0.5; const q = stacks[Math.floor(rnd() * stacks.length)]!, k = lum(); if (Math.hypot(q[0] - x.cam.eye[0], q[2] - x.cam.eye[2]) < 120) emit({ position: q, velocity: [0.3, 0.8, 0.1], life: 5, size: 0.2, sizeEnd: 1.1, color: [0.9 * k, 0.9 * k, 0.93 * k, 0.3], colorEnd: [k, k, k, 0], drag: 0.2, shape: 'dot' }); }
      // 巡游：走到头转身回去
      const on = hour >= PARADE.from && hour < PARADE.to;
      if (on && s < 0) { s = 0; x.hud.title('茄子大巡游', '队伍从城堡出发，往大街来了'); } if (!on && s >= 0) { s = -1; x.sound.street(null); }
      if (s >= 0) {
        s += dt * 2.1; const span = len + 17, u = s % (span * 2), out = u < span, lead = out ? u : span * 2 - u, d = at(clamp(lead - 7, 0, len)), near = Math.hypot(d.x - p[0], d.z - p[2]);
        if (near < 40) x.sound.street('parade'); else if (near > 55) x.sound.street(null);
        if (near < 14 && (clap -= dt) < 0) { clap = 6; x.sound.cheer(); }
        confetti += near < 60 ? dt * 60 : 0;
        for (; confetti > 1; confetti--) { const c = [[1, 0.3, 0.5], [1, 0.8, 0.2], [0.4, 0.8, 1], [0.6, 0.4, 1], [0.4, 0.9, 0.5]][Math.floor(rnd() * 5)]!, k = 0.35 + 0.65 * lum(); emit({ position: [d.x + (rnd() - 0.5) * 12, d.z > 24 && d.z < 170 ? 8 + rnd() * 3 : 18, d.z + (rnd() - 0.5) * 16], velocity: [(rnd() - 0.5) * 0.8, -1, (rnd() - 0.5) * 0.8], life: 5, size: 0.055, color: [c[0]! * k, c[1]! * k, c[2]! * k, 1], shape: 'leaf', spin: 6, rotation: rnd() * 6, drag: 0.3, gravity: 0.6 }); }
        for (const t of troupe) {
          const q = at(clamp(out ? lead - t.back : lead - 17 + t.back, 0, len)), yaw = q.yaw + (out ? 0 : Math.PI), c = Math.cos(yaw), n = Math.sin(yaw), tx = q.x + c * t.side, tz = q.z - n * t.side, fresh = t.p[1] === 0 || Math.hypot(tx - t.p[0], tz - t.p[2]) > 12, f = fresh ? 1 : 1 - Math.exp(-dt * 5);
          t.p[0] += (tx - t.p[0]) * f; t.p[2] += (tz - t.p[2]) * f; t.yaw += wrap(yaw - t.yaw) * f; t.p[1] = x.world.floor(t.p[0], t.p[2], fresh ? 99 : t.p[1] + 0.4);
          t.d.act = t.d.model.id === 'cast/eggplant_giant' ? 'walk' : Math.floor(s / 6) % 3 === 2 ? 'dance' : 'walk'; t.d.update(dt, pose(t.p, t.yaw + (t.d.act === 'dance' ? Math.sin(s * 3) * 0.6 : 0)), { speed: 2.1 });
        }
      }
      for (const t of troupe) { t.d.inst.visible = s >= 0; if (t.d.hat) t.d.hat.inst.visible = s >= 0; }
      if (hour >= FIRE.from && hour < FIRE.to) { if (!firing) { firing = true; fire.reset(); x.hud.title('夜空烟花', '往城堡那边看'); } fire.update(dt, x.cam.eye); for (const t of tips) if (rnd() < dt * 26) emit({ position: t, velocity: [(rnd() - 0.5) * 3, 5 + rnd() * 5, (rnd() - 0.5) * 3], life: 1.2, size: 0.12, color: [2.4, 1.6, 0.7, 1], colorEnd: [1, 0.3, 0.1, 0], gravity: 6, additive: 1, stretch: 0.06, shape: 'spark' }); } else firing = false;
    },
  };
}
