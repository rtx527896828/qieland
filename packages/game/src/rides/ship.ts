// 海盗船：荡到最低点的那一下使劲，一次次荡得更高。
import { RIDES, clamp, type V3 } from '@qie/park';
import { apply, type Puppet } from '../puppet';
import { chain, frameOf, medal, put, seat, spin, type Ctx, type Ride } from './ride';
import { shift } from '../puppet';

export async function ship(x: Ctx): Promise<Ride> {
  const item = RIDES.ship, base = chain(frameOf(x, item), shift(0, 11, 0)), hull = await x.models.load('rides/ship_hull'), body = put(x, hull);
  const riders: Puppet[] = await Promise.all([4, 5, 6, 7, 3].map(() => x.crowd.doll())), seats = [4, 5, 6, 7, 3], K = 9.81 / 11;
  let view = 0, a = 0.5, w = 0, riding = false, t = 0, top = 0, last = 0, hit = 0, combo = 0;
  const gx = item.x + Math.sin(item.yaw) * 6.4, gz = item.z + Math.cos(item.yaw) * 6.4;
  return {
    id: 'ship', name: '茄子海盗船', verb: '上船', at: [{ x: gx, z: gz, r: 3.4 }], help: '船荡到最低的那一下按 E / 空格 使劲', exit: { x: gx + Math.sin(item.yaw) * 1.9, z: gz + Math.cos(item.yaw) * 1.9, yaw: item.yaw }, views: true,
    tick(dt) {
      const n = 4, h = dt / n;
      for (let i = 0; i < n; i++) { w += -K * Math.sin(a) * h; if (riding) w -= w * 0.05 * h; else { const e = (w * w) / 2 + K * (1 - Math.cos(a)); w += Math.sign(w || 1) * (K * (1 - Math.cos(0.85)) - e) * 0.25 * h; } a += w * h; }
      const m = chain(base, spin('z', a)); body.setMatrix(m);
      riders.forEach((p, i) => { p.act = 'sit'; p.update(dt, chain(m, seat(hull, `rider${seats[i]}`)), { lean: Math.sin(a) * 0.3 }); });
      if (Math.sign(a) !== Math.sign(last) && Math.abs(w) > 0.6 && Math.hypot(x.player.p[0] - item.x, x.player.p[2] - item.z) < 40) x.sound.whoosh();
      last = a;
    },
    stop() { riding = false; x.sound.song(null); },
    enter() { riding = true; t = top = combo = 0; a = 0.35; w = 0; x.hud.title('茄子海盗船', '荡到最低点时使劲'); x.sound.song('coaster'); },
    step(dt, c) {
      t += dt; hit = Math.max(0, hit - dt); top = Math.max(top, Math.abs(a));
      if ((c.act || c.jump || c.click) && hit === 0) {
        hit = 0.5; const off = Math.abs(a) / Math.max(0.3, Math.min(1.4, top));
        if (off < 0.3) { combo++; w += Math.sign(w) * (0.17 - off * 0.2); x.hud.pop(off < 0.12 ? `正好！×${combo}` : `使上劲了 ×${combo}`); x.sound.chime(combo); } else { combo = 0; w *= 0.9; x.hud.pop('劲使反了', false); x.sound.bad(); }
      }
      w = clamp(w, -1.72, 1.72); // 不翻过去
      const m = chain(base, spin('z', a)), s = chain(m, seat(hull, 'rider2')); x.player.puppet.act = 'sit'; x.player.puppet.update(dt, s, { lean: Math.sin(a) * 0.3 });
      x.hud.meter('船身', clamp(0.5 + a / 2.8), [0.42, 0.58]); x.hud.score(`最高 ${Math.round((top * 180) / Math.PI)}°　${Math.max(0, Math.ceil(48 - t))} 秒`);
      if (t > 48) { riding = false; x.sound.song(null); const deg = Math.round((top * 180) / Math.PI); x.hud.result({ ride: 'ship', name: '茄子海盗船', medal: medal(deg, 45, 65, 85), lines: [`最高荡到 ${deg}°`] }); return null; }
      if (c.view) view = 1 - view;
      if (view === 0) { const u = apply(m, [0, 1, 0]), o = apply(m, [0, 0, 0]); return { eye: apply(s, [0.75, 2.15, -3]) as V3, look: apply(s, [-0.3, 1.0, 3]) as V3, fov: 66, up: [(u[0] - o[0]) * 0.75, u[1] - o[1], (u[2] - o[2]) * 0.75], stiff: 0 }; }
      const e = apply(base, [2 * Math.sin(a) * 0.6, -7.2 + Math.abs(a) * 1.6, 13.5]) as V3, l = apply(m, [0, -7, 0]) as V3;
      return { eye: e, look: [l[0], l[1], l[2]], fov: 58, stiff: 6 };
    },
  };
}
