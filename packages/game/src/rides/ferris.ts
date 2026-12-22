// 摩天轮：转一圈看全园，手里一台相机。每次给一个题目，框住它按快门：越居中、大小越合适分越高。
import { RIDES, clamp, sub, unit, dot, wrap, type V3 } from '@qie/park';
import { apply, shift, type Puppet } from '../puppet';
import { chain, frameOf, medal, posOf, put, seat, spin, type Ctx, type Ride } from './ride';

const TARGETS: { name: string; p: V3; size: number }[] = [
  { name: '茄子城堡', p: [0, 38, -80], size: 52 }, { name: '水晶山的山顶', p: [122, 38, -88], size: 36 }, { name: '豆藤顶上的大茄花', p: [-112, 52, -72], size: 20 }, { name: '旋转木马的伞顶', p: [58, 10, 110], size: 20 }, { name: '收成林的风车', p: [-128, 14, 66], size: 22 }, { name: '过山车的大竖圈', p: [64, 14, -92], size: 20 }, { name: '进园的大门', p: [0, 10, 154], size: 32 },
];
const SHOTS = 4;
export async function ferris(x: Ctx): Promise<Ride> {
  const item = RIDES.ferris, base = chain(frameOf(x, item), shift(0, 27, 0));
  const [wheel, ca, cb] = await Promise.all(['ferris_wheel', 'ferris_cabin_a', 'ferris_cabin_b'].map((n) => x.models.load(`rides/${n}`)));
  const rim = put(x, wheel!), pods = Array.from({ length: 16 }, (_, i) => ({ l: i % 2 ? cb! : ca!, inst: put(x, i % 2 ? cb! : ca!), at: seat(wheel!, `cabin${i}`), rider: null as Puppet | null }));
  await Promise.all(pods.map(async (p, i) => { if (i && i % 2 === 0) p.rider = await x.crowd.doll(); }));
  let a = 0, riding = false, mine = 0, t = 0, yaw = 0, pitch = 0, zoom = 1, order: number[] = [], done: number[] = [], shoot = 0, from = 0;
  const cabin = (i: number) => { const m = chain(base, spin('z', -a), pods[i]!.at), p = posOf(m), f = frameOf(x, item); f[12] = p[0]; f[13] = p[1]; f[14] = p[2]; return chain(f, spin('z', Math.sin(x.now() * 0.9 + i) * 0.025)); };
  const gx = item.x + Math.sin(item.yaw) * 9, gz = item.z + Math.cos(item.yaw) * 9;
  return {
    id: 'ferris', name: '海风摩天轮', verb: '坐进吊舱', at: [{ x: gx, z: gz, r: 3.4 }], help: '拖动转镜头 · 滚轮变焦 · E / 空格 按快门', exit: { x: gx, z: gz, yaw: item.yaw },
    tick(dt) {
      a += dt * (riding ? (Math.PI * 2) / 96 : 0.05);
      rim.setMatrix(chain(base, spin('z', -a)));
      pods.forEach((p, i) => { const m = cabin(i); p.inst.setMatrix(m); if (p.rider) { p.rider.act = 'sit'; p.rider.update(dt, chain(m, seat(p.l, 'rider1')), { look: Math.sin(x.now() * 0.5 + i) * 0.6 }); } });
    },
    stop() { riding = false; x.sound.song(null); },
    aid() {
      const q = TARGETS[order[done.length] ?? -1]; if (!q) return [0, 0, 1, 1];
      const m = cabin(mine), e = apply(m, [0, -1.12, 0]), v = sub(q.p, [e[0] + Math.sin(yaw) * 1.45, e[1], e[2] + Math.cos(yaw) * 1.45]), L = Math.hypot(...v);
      return [wrap(Math.atan2(v[0], v[2]) - yaw), Math.asin(v[1] / L) - pitch, (58 * Math.PI) / 360 / (Math.atan(q.size / 2 / L) / 0.62) / zoom, zoom];
    },
    enter() {
      riding = true; t = 0; zoom = 1; pitch = 0.1; done = []; from = a; shoot = 0;
      // 离登车台最近的那一舱
      let low = 1e9; pods.forEach((_, i) => { const y = posOf(cabin(i))[1]; if (y < low && !pods[i]!.rider) { low = y; mine = i; } });
      yaw = Math.atan2(-item.x, 20 - item.z);
      order = TARGETS.map((_, i) => i).sort(() => Math.random() - 0.5).slice(0, SHOTS);
      x.hud.title('海风摩天轮', '转一圈，拍四张');
    },
    step(dt, c) {
      t += dt; shoot = Math.max(0, shoot - dt);
      const m = cabin(mine), k = 1 / zoom;
      yaw -= c.lookX * k; pitch = clamp(pitch - c.lookY * k, -0.9, 0.8); zoom = clamp(zoom * (1 - c.zoom * 0.12), 1, 9);
      yaw -= c.mx * dt * k; pitch = clamp(pitch + c.mz * dt * k * 0.7, -0.9, 0.8);
      x.player.puppet.act = 'sit'; x.player.puppet.update(dt, chain(m, seat(pods[mine]!.l, 'rider0')));
      const eye = apply(m, [0, -1.12, 0]), dir: V3 = [Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)];
      // 眼睛挪到窗边：不隔着舱壁拍
      const out: V3 = [eye[0] + Math.sin(yaw) * 1.45, eye[1], eye[2] + Math.cos(yaw) * 1.45], fov = 58 / zoom, left = done.length < SHOTS ? TARGETS[order[done.length]!]! : null;
      const turned = (a - from) / (Math.PI * 2);
      if (left) {
        x.hud.frame(true, `拍下：${left.name}`);
        if ((c.act || c.jump || c.click) && shoot === 0 && t > 1) {
          shoot = 0.8; x.sound.shutter(); x.hud.flash();
          const d = sub(left.p, out), L = Math.hypot(...d), off = Math.acos(clamp(dot(unit(d), dir), -1, 1)), half = ((fov / 2) * Math.PI) / 180, fill = Math.atan(left.size / 2 / L) / half;
          if (off > half * 1.1) { x.hud.pop('没框进来', false); }
          else { const s = Math.round(100 * clamp(1.08 - (off / half) * 1.1) * clamp(1.15 - Math.abs(Math.log2(fill / 0.62)) * 0.42)); done.push(s); x.hud.pop(s > 85 ? `完美！${s} 分` : `${s} 分`, s > 50); x.hud.photo('', left.name); x.sound.coin(); }
        }
      } else x.hud.frame(false);
      x.hud.score(`照片 ${done.length}/${SHOTS}　${Math.max(0, Math.round((1 - turned) * 96))} 秒`);
      if (turned >= 1 || (!left && turned > 0.5 && shoot === 0 && t > 8 && posOf(m)[1] < 8)) {
        riding = false; x.hud.frame(false);
        const sum = done.reduce((s, v) => s + v, 0) / SHOTS;
        x.hud.result({ ride: 'ferris', name: '海风摩天轮', medal: medal(sum, 35, 58, 78), lines: [`平均 ${Math.round(sum)} 分`, ...done.map((s, i) => `${TARGETS[order[i]!]!.name}　${s}`)] });
        return null;
      }
      return { eye: out, look: [out[0] + dir[0] * 10, out[1] + dir[1] * 10, out[2] + dir[2] * 10], fov, stiff: 0 };
    },
  };
}
