// 豆藤跳楼塔：慢慢升到四十多米，停一下，忽然松手。越晚拉闸停得越低、分越高；太晚就由保险闸停，不算分。一共三回。
import { RIDES, clamp, type V3 } from '@qie/park';
import { apply, shift, type Puppet } from '../puppet';
import { chain, ease, frameOf, medal, put, seat, type Ctx, type Ride } from './ride';

const LOW = 1.2, TOP = 42, BRAKE = 24; // 刹车每秒减多少
const G = 9.81 * 1.05, LAST = (G * TOP + BRAKE * LOW) / (G + BRAKE), GOOD: [number, number] = [(LAST + 0.4 - LOW) / (TOP - LOW), (LAST + 4.6 - LOW) / (TOP - LOW)]; // 最晚在多高拉闸还来得及；绿带 = 拉在这一段里过六十分
export async function beanstalk(x: Ctx): Promise<Ride> {
  const item = RIDES.beanstalk, base = frameOf(x, item), pod = await x.models.load('rides/pod_ring'), ring = put(x, pod);
  const riders: Puppet[] = await Promise.all([1, 3, 4, 6].map(() => x.crowd.doll())), seats = [1, 3, 4, 6];
  let y = LOW, v = 0, mode: 'wait' | 'up' | 'hold' | 'fall' | 'brake' | 'down' = 'wait', clock = 3, riding = false, round = 0, marks: number[] = [], spinA = 0, view = 0, auto = false, pitch = 0;
  const gx = item.x + Math.sin(item.yaw) * 8.4, gz = item.z + Math.cos(item.yaw) * 8.4, at = () => chain(base, shift(0, y, 0, spinA));
  return {
    id: 'beanstalk', name: '魔豆跳楼塔', verb: '系好安全带', at: [{ x: gx, z: gz, r: 3.4 }], help: '往下掉到绿带里按 E / 空格 拉闸 · 越靠下分越高，掉过了不算', exit: { x: gx + Math.sin(item.yaw) * 0.9, z: gz + Math.cos(item.yaw) * 0.9, yaw: item.yaw },
    tick(dt) {
      clock -= dt;
      if (mode === 'wait' && clock < 0 ) mode = 'up';
      else if (mode === 'up') { v = ease(v, riding ? 7.5 : 4, dt, 1.4); y += v * dt; spinA += dt * 0.12; if (y > TOP) { y = TOP; v = 0; mode = 'hold'; clock = 1.2 + Math.random() * 2.6; } }
      else if (mode === 'hold' && clock < 0) { mode = 'fall'; v = 0; auto = false; if (riding) x.sound.scream(); }
      else if (mode === 'fall') { v -= G * dt; y += v * dt; const need = (v * v) / (2 * BRAKE); if (y - LOW < need + 0.25 || (!riding && y < 17)) { mode = 'brake'; auto = true; } }
      else if (mode === 'brake') { v = Math.min(0, v + BRAKE * dt); y = Math.max(LOW, y + v * dt); if (v >= -0.01) { mode = 'down'; clock = 1.1; if (riding) { const gap = y - LOW; round++; if (auto) { marks.push(0); x.hud.pop('保险闸！太晚了', false); x.sound.bad(); } else { const p = Math.round(100 * clamp(1 - gap / 16) ** 1.3); marks.push(p); x.hud.pop(`离地 ${gap.toFixed(1)} 米　${p} 分`, p > 50); x.sound.coin(); } } } }
      else if (mode === 'down' && clock < 0) { y = Math.max(LOW, y - dt * 5); if (y <= LOW) { mode = 'wait'; clock = riding ? 0.6 : 7; } }
      const m = at(); ring.setMatrix(m);
      riders.forEach((p, i) => { p.act = 'sit'; p.update(dt, chain(m, seat(pod, `rider${seats[i]}`), shift(0, mode === 'fall' ? 0.07 : 0, 0)), { tilt: mode === 'fall' ? Math.sin(x.now() * 14 + i) * 0.12 : 0 }); });
    },
    stop() { riding = false; x.sound.song(null); },
    aid: () => [mode === 'fall' ? 1 : 0, y + v * 0.05 - LAST],
    enter() { riding = true; round = 0; marks = []; y = LOW; v = 0; mode = 'wait'; clock = 1; pitch = 0; spinA = -0.5; x.hud.title('魔豆跳楼塔', '敢多晚拉闸？'); },
    step(dt, c) {
      const m = at(), s = chain(m, seat(pod, 'rider0')), d = x.player.puppet;
      d.act = 'sit'; d.update(dt, chain(s, shift(0, mode === 'fall' ? 0.08 : 0, 0)), { lean: mode === 'fall' ? -0.4 : 0 });
      if (mode === 'fall' && (c.act || c.jump || c.click)) { mode = 'brake'; auto = false; x.sound.whoosh(); }
      x.hud.meter('高度', clamp((y - LOW) / (TOP - LOW)), GOOD); x.hud.score(`第 ${Math.min(3, round + 1)} / 3 回　${marks.join(' · ')}`);
      if (round >= 3 && mode === 'wait') {
        riding = false; const sum = marks.reduce((a, b) => a + b, 0) / 3;
        x.hud.result({ ride: 'beanstalk', name: '魔豆跳楼塔', medal: medal(sum, 35, 60, 80), lines: marks.map((p, i) => `第 ${i + 1} 回　${p ? `${p} 分` : '保险闸'}`) });
        return null;
      }
      view = ease(view, mode === 'fall' || mode === 'brake' ? 1 : 0, dt, 3); pitch = clamp(pitch + c.lookY, -0.5, 0.5);
      // 升的时候在身后看风景；掉的时候镜头落在外面，看得见脸和地面冲上来
      const e = apply(s, [1.5 + view * 1.3, 1.5 - view * 0.6 + pitch, 2.5 + view * 1.4 * clamp((y - 6) / 8)]) as V3, l = apply(s, [-0.2, 0.75 - view * 0.5, 0]) as V3;
      return { eye: e, look: l, fov: 62 + view * 10, stiff: 0 };
    },
  };
}
