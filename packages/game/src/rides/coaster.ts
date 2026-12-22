// 水晶矿山飞车：提升、大落差、竖圈、浮空坡、晶洞、盘山。浮起来的时候松开把手举高高，压弯的时候抓稳——举错了扣分。
import { CARS, COASTER, MARKS, SPACING, add, clamp, mix, startCoaster, stepCoaster, type CoasterState, type V3 } from '@qie/park';
import { basis, shift, type Puppet } from '../puppet';
import { chain, ease, medal, put, seat, type Ctx, type Ride } from './ride';

export async function coaster(x: Ctx): Promise<Ride> {
  const [lead, car] = await Promise.all(['coaster_lead', 'coaster_car'].map((n) => x.models.load(`rides/${n}`)));
  const cars = Array.from({ length: CARS }, (_, i) => ({ l: i ? car! : lead!, inst: put(x, i ? car! : lead!) }));
  const riders: Puppet[] = await Promise.all(Array.from({ length: 6 }, () => x.crowd.doll()));
  let s: CoasterState = startCoaster(), wait = 6, riding = false, joy = 0, air = 0, bad = 0, up = 0, view = 0, clack = 0, topV = 0, was = 1, snap = false, shot = 0, look = 0, tilt = 0, screamed = false;
  const frame = (i: number) => { const f = COASTER.at(s.s - i * SPACING); return { f, m: basis(f.p, f.r, f.u, f.t) }; };
  return {
    id: 'coaster', name: '水晶矿山飞车', verb: '坐第一排', at: [{ x: 78, z: -30.6, r: 3.6 }], help: '身子发飘时按住 E / 空格欢呼，压弯时松开 · 拖动看四周', exit: { x: 78, z: -30, yaw: 0 }, views: true,
    tick(dt) {
      if (s.done) { s = startCoaster(); wait = 14; riding = false; }
      if (wait > 0) wait -= riding ? 99 : dt; else { stepCoaster(s, dt); }
      let n = 0;
      cars.forEach((c, i) => {
        const { m } = frame(i); c.inst.setMatrix(m);
        for (const k of ['rider0', 'rider1']) { if (i < 2 && k === 'rider0') continue; const d = riders[n++]; if (!d) continue; d.act = 'sit'; const wild = s.g < 0.35 || s.v > 15; d.update(dt, chain(m, seat(c.l, k), shift(0, clamp(0.25 - s.g * 0.25, 0, 0.12), 0)), { tilt: Math.sin(x.now() * 9 + n) * (wild ? 0.16 : 0.02), lean: clamp((1 - s.g) * 0.1, -0.3, 0.2) }); }
      });
      const near = Math.hypot(x.player.p[0] - frame(0).f.p[0], x.player.p[2] - frame(0).f.p[2]) < 60;
      if (!riding && near && was >= 0.3 && s.g < 0.3 && s.v > 12) x.sound.scream();
      was = s.g;
    },
    stop() { riding = false; x.sound.song(null); },
    enter() { s = startCoaster(); wait = 0; riding = true; joy = air = bad = up = topV = look = tilt = 0; snap = screamed = false; shot = 0; x.hud.title('水晶矿山飞车', '身子发飘就举高高'); x.sound.song('coaster'); },
    step(dt, c) {
      topV = Math.max(topV, s.v); up = ease(up, c.hold ? 1 : 0, dt, 9);
      const { f, m } = frame(0), bump = clamp(0.3 - s.g * 0.3, 0, 0.16);
      const d = x.player.puppet; d.act = up > 0.5 ? 'cheer' : 'sit';
      if (up > 0.5) d.update(dt, chain(m, seat(lead!, 'rider0'), shift(0, 0.02 + bump, 0))); else d.update(dt, chain(m, seat(lead!, 'rider0'), shift(0, bump, 0)), { lean: clamp((1 - s.g) * 0.12, -0.35, 0.2) });
      const fly = s.g < 0.4 && s.v > 5, press = s.g > 2.3;
      if (fly) { air += dt; if (up > 0.6) joy += dt; }
      if (press && up > 0.6) { bad += dt; }
      if (fly && !screamed) { screamed = true; x.sound.scream(); } else if (!fly && s.g > 0.8) screamed = false;
      if (s.lift) { clack += dt * s.v; if (clack > 0.8) { clack = 0; x.sound.clack(); } }
      // 大落差半腰自动来一张
      if (!snap && s.s > MARKS.liftTo + 14) { snap = true; x.hud.flash(); x.sound.shutter(); x.hud.photo('', '第一个大落差'); shot = up; if (up > 0.6) x.hud.pop('照片里你在欢呼！'); }
      x.hud.meter(fly ? '浮起来了！' : press ? '压住了，抓稳' : '欢呼', clamp(joy / 2.4)); x.hud.score(`${Math.round(s.v * 3.6)} 公里/时　${s.g.toFixed(1)} g`);
      if (s.done) {
        riding = false; x.sound.song(null); const score = clamp(joy / Math.max(0.5, air)) * 100 - bad * 14 + (shot > 0.6 ? 12 : 0);
        x.hud.result({ ride: 'coaster', name: '水晶矿山飞车', medal: medal(score, 25, 55, 82), lines: [`最快 ${Math.round(topV * 3.6)} 公里/时`, `浮空 ${air.toFixed(1)} 秒，欢呼了 ${joy.toFixed(1)} 秒`, shot > 0.6 ? '落差照片：正在欢呼' : '落差照片：抓得很紧'] });
        return null;
      }
      if (c.view) view = (view + 1) % 2;
      look = clamp(look - c.lookX, -2.6, 2.6); tilt = clamp(tilt + c.lookY, -0.6, 0.6); if (!c.lookX) { look *= Math.exp(-dt * 0.7); tilt *= Math.exp(-dt * 0.7); }
      const g = COASTER.at(s.s + 2 + s.v * 0.22), cs = Math.cos(look), sn = Math.sin(look), fast = clamp(s.v / 25);
      const dir = (k: number): V3 => [f.t[0] * cs * k - f.r[0] * sn * k, f.t[1] * cs * k - f.r[1] * sn * k, f.t[2] * cs * k - f.r[2] * sn * k];
      if (view === 1) { const eye = add(add(f.p, f.u, 1.92 + bump), f.t, 0.25); return { eye, look: add(add(eye, dir(8)), f.u, -tilt * 6 + (g.p[1] - f.p[1]) * 0.0), fov: mix(66, 82, fast), up: f.u, stiff: 0 }; }
      // 车头后上方，越过茄子的头顶看前面的轨道
      const eye = add(add(add(f.p, f.u, 2.75 + tilt), dir(-3.7)), f.t, 0.2), aim = add(add(f.p, f.u, 1.25), dir(5));
      return { eye, look: [mix(aim[0], g.p[0] + g.u[0] * 1.2, 0.35 * cs * cs), mix(aim[1], g.p[1] + g.u[1] * 1.2, 0.35 * cs * cs), mix(aim[2], g.p[2] + g.u[2] * 1.2, 0.35 * cs * cs)], fov: mix(60, 78, fast), up: f.u, stiff: 0 };
    },
  };
}
