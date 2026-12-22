// 茶杯：跟着拍子拧方向盘，越准转得越快；转完下来会晕，走路歪歪扭扭。
import { RIDES, clamp, type V3 } from '@qie/park';
import { apply, shift, type Puppet } from '../puppet';
import { chain, ease, frameOf, medal, put, seat, spin, type Ctx, type Ride } from './ride';

const BEAT = 0.75, TIME = 45;
export async function teacups(x: Ctx): Promise<Ride> {
  const item = RIDES.teacups, base = frameOf(x, item);
  const [table, ...cups] = await Promise.all(['teacups_table', 'teacup_a', 'teacup_b', 'teacup_c'].map((n) => x.models.load(`rides/${n}`)));
  const disc = put(x, table!), list = Array.from({ length: 6 }, (_, i) => ({ l: cups[i % 3]!, inst: put(x, cups[i % 3]!), at: seat(table!, `cup${i}`), a: i, w: 0.8 + (i % 3) * 0.3, riders: [] as Puppet[] }));
  await Promise.all(list.map(async (c, i) => { if (i) c.riders = await Promise.all([x.crowd.doll(), ...(i % 2 ? [x.crowd.doll()] : [])]); }));
  let a = 0, riding = false, t = 0, hits = 0, combo = 0, best = 0, top = 0, last = -1;
  const gx = item.x + Math.sin(item.yaw) * 13.4, gz = item.z + Math.cos(item.yaw) * 13.4;
  const cup = (i: number) => chain(base, spin('y', a), list[i]!.at, spin('y', list[i]!.a));
  return {
    id: 'teacups', name: '疯狂下午茶', verb: '坐进茶杯', at: [{ x: gx, z: gz, r: 3 }], help: '圈缩到中间的那一下按 E / 空格，拧方向盘', exit: { x: gx, z: gz, yaw: item.yaw },
    tick(dt) {
      a += dt * 0.34; disc.setMatrix(chain(base, spin('y', a)));
      list.forEach((c, i) => { if (i || !riding) c.w = ease(c.w, i ? 1.1 + Math.sin(x.now() * 0.2 + i) * 0.9 : 0.4, dt, 0.8); c.a -= c.w * dt; const m = cup(i); c.inst.setMatrix(m); c.riders.forEach((p, k) => { p.act = 'sit'; p.update(dt, chain(m, seat(c.l, `rider${k * 2}`)), { tilt: clamp(c.w * 0.06, -0.3, 0.3) }); }); });
    },
    stop() { riding = false; x.sound.song(null); },
    enter() { riding = true; t = hits = combo = best = top = 0; last = -1; list[0]!.w = 0.6; x.hud.title('疯狂下午茶', '跟着拍子拧'); x.sound.song('carousel'); },
    step(dt, c) {
      t += dt; const me = list[0]!, beat = t / BEAT, off = beat - Math.round(beat), n = Math.round(beat);
      if (Math.floor(beat) !== Math.floor((t - dt) / BEAT)) x.sound.chime(Math.floor(beat) % 4 === 0 ? 0 : 2);
      if ((c.act || c.jump || c.click) && n !== last && t > 1) {
        last = n; const e = Math.abs(off) * BEAT;
        if (e < 0.13) { hits++; combo++; best = Math.max(best, combo); me.w += e < 0.06 ? 0.95 : 0.6; x.hud.pop(e < 0.06 ? `正好！×${combo}` : `不错 ×${combo}`); x.sound.chime(combo + 2); }
        else { combo = 0; me.w *= 0.8; x.hud.pop(off < 0 ? '早了' : '晚了', false); }
      }
      me.w = Math.max(0.6, me.w - me.w * dt * 0.16); me.w = Math.min(me.w, 11); top = Math.max(top, me.w);
      const m = cup(0), rpm = (me.w * 60) / (Math.PI * 2);
      x.player.puppet.act = 'sit'; x.player.puppet.update(dt, chain(m, seat(me.l, 'rider0'), shift(0, 0.03, 0.04)), { tilt: clamp(me.w * 0.05, 0, 0.45) });
      x.hud.meter('拍子', 1 - Math.abs(off) * 2, [0.82, 1]); x.hud.score(`每分钟 ${Math.round(rpm)} 圈　${Math.ceil(TIME - t)} 秒`);
      if (t > TIME) {
        riding = false; x.sound.song(null); x.player.dizzy = 3 + top * 0.8;
        x.hud.result({ ride: 'teacups', name: '疯狂下午茶', medal: medal((top * 60) / (Math.PI * 2), 28, 48, 70), lines: [`最快每分钟 ${Math.round((top * 60) / (Math.PI * 2))} 圈`, `最长连着 ${best} 拍`, '下来以后小心脚下'] });
        return null;
      }
      // 镜头不跟着杯子转，只跟着大盘：人自己不晕，看着茄子晕
      const q = chain(base, spin('y', a), me.at), k = clamp(me.w / 9);
      return { eye: apply(q, [0.6, 2.9 + k * 0.5, 4.6 + k * 0.6]) as V3, look: apply(q, [0, 1.15, 0]) as V3, fov: 52 + k * 12, stiff: 9 };
    },
  };
}
