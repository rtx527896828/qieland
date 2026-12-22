// 旋转木马：坐在外圈的绒布坐骑上，每转过一次架子就探身去够铜环。早了晚了都抓空；探着身子撑不久。
import { RIDES, clamp, mix, type V3 } from '@qie/park';
import type { Puppet } from '../puppet';
import { apply } from '../puppet';
import { chain, ease, frameOf, medal, put, seat, spin, type Ctx, type Ride } from './ride';
import { shift } from '../puppet';

const LAPS = 9, ARM = 0.35; // 架子在底座坐标系里的角度（正面偏一点）
export async function carousel(x: Ctx): Promise<Ride> {
  const { models } = x, item = RIDES.carousel, base = frameOf(x, item);
  const [rotor, arm, ring, ...mounts] = await Promise.all(['carousel_rotor', 'ring_arm', 'brass_ring', 'mount_eggplant', 'mount_croissant', 'mount_carrot', 'mount_snail'].map((n) => models.load(`rides/${n}`)));
  const body = put(x, rotor!), seats = Array.from({ length: 16 }, (_, i) => seat(rotor!, `seat${i}`)), kinds = seats.map((_, i) => mounts[i % 4]!), beasts = kinds.map((l) => put(x, l));
  // 架子立在台基外面，臂往里伸
  const armAt = chain(base, spin('y', ARM), shift(0, 0, 9.95, Math.PI)), hook = chain(armAt, seat(arm!, 'ring'));
  put(x, arm!).setMatrix(armAt); x.world.add({ x: armAt[12]!, z: armAt[14]!, r: 0.36, y0: armAt[13]! - 1, y1: armAt[13]! + 3.5, cam: false });
  const hoop = put(x, ring!);
  const riders: (Puppet | null)[] = await Promise.all(seats.map(async (_, i) => (i === 0 || i % 3 === 1 ? null : x.crowd.doll(undefined))));
  let a = 0, w = 0.36, lean = 0, tired = 0, laps = 0, got = 0, t = 0, armed = true, taken = 0, riding = false, last = 0;
  const bob = (i: number): number => Math.sin(a * 5 + i * 2.1) * 0.22, at = (i: number) => chain(base, spin('y', a), seats[i]!, shift(0, bob(i), 0));
  const px = item.x + Math.sin(item.yaw) * 11.6, pz = item.z + Math.cos(item.yaw) * 11.6;
  return {
    id: 'carousel', name: '绒绒旋转木马', verb: '骑上去', at: [{ x: px, z: pz, r: 3 }], help: '按住 E / 空格 探身，经过铜环架时松不开手就抓住了 · 探久了会累', exit: { x: px, z: pz, yaw: item.yaw },
    tick(dt) {
      w = ease(w, riding ? 0.62 : 0.36, dt, 0.5); a += w * dt; taken = Math.max(0, taken - dt);
      body.setMatrix(chain(base, spin('y', a)));
      seats.forEach((_, i) => { const m = at(i); beasts[i]!.setMatrix(m); const p = riders[i]; if (p) { p.act = 'sit'; p.update(dt, chain(m, seat(kinds[i]!, 'rider'))); } });
      // 抓到的环先套在头上，过一会儿架子上再挂出新的
      hoop.setMatrix(taken > 0.3 && riding ? chain(x.player.puppet.socket('hat'), shift(0, 0.06, 0, x.now() * 3, 0, Math.PI / 2 + 0.12), Float32Array.of(1.5, 0, 0, 0, 0, 1.5, 0, 0, 0, 0, 1.5, 0, 0, 0, 0, 1)) : chain(hook, shift(0, 0, 0, 0, 0, Math.sin(x.now() * 2) * 0.08)));
    },
    stop() { riding = false; x.sound.song(null); },
    enter() { riding = true; lean = tired = laps = got = t = 0; last = a; armed = false; x.hud.title('绒绒旋转木马', '探身去够铜环'); x.sound.song('carousel'); },
    step(dt, c) {
      t += dt;
      // 探身：半秒探满；撑过一秒八就得缩回来歇一下
      tired = clamp(tired + (c.hold ? dt / 1.8 : -dt / 0.9)); const want = c.hold && tired < 1 ? 1 : 0;
      lean = ease(lean, want, dt, 7);
      const m = chain(at(0), seat(kinds[0]!, 'rider'), shift(0, 0, x.player.puppet.legless ? -0.1 : 0)); // 圆滚滚的往后坐一点，不顶着杆子
      x.player.puppet.act = 'sit'; x.player.puppet.update(dt, m, { tilt: lean * 0.62, look: -lean * 0.5 }); // 往圈外歪（坐骑的 −x 是圈外）
      const me = Math.atan2(seats[0]![12]!, seats[0]![14]!) + a, gap = ((((me - ARM + Math.PI) % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2)) - Math.PI; // 过架子时为 0
      if (gap < -1) armed = true;
      if (armed && gap > -0.09 && gap < 0.1 && lean > 0.75) { armed = false; got++; taken = 1.6; x.sound.coin(); x.hud.pop(got % 3 === 0 ? '三连铜环！' : '抓到铜环！'); }
      if (armed && gap >= 0.1 && gap < 1) { armed = false; x.sound.chime(0); x.hud.pop(lean > 0.2 ? '差一点' : '错过了', false); }
      if (a - last > Math.PI * 2) { last += Math.PI * 2; laps++; }
      x.hud.score(`铜环 ${got}　还剩 ${Math.max(0, LAPS - laps)} 圈`); x.hud.meter('力气', 1 - tired);
      if (laps >= LAPS) {
        riding = false; x.sound.song(null);
        x.hud.result({ ride: 'carousel', name: '绒绒旋转木马', medal: medal(got, 3, 5, 8), lines: [`抓到 ${got} 枚铜环`] });
        return null;
      }
      // 镜头跟在坐骑后外侧，看得见前面的架子转过来
      const e = apply(chain(base, spin('y', a), seats[0]!), [mix(-1.7, -2.3, lean), 2.4, -3.6]), l = apply(chain(base, spin('y', a), seats[0]!), [-0.7, 0.65, 3.2]);
      return { eye: e as V3, look: l as V3, fov: 60, stiff: 14 };
    },
  };
}
