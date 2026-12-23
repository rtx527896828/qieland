// 镜头：每帧给出"眼睛在哪、看哪、多宽、哪边是上"，这里平滑过去再写进引擎的相机（引擎的相机只会俯仰偏航，翻跟头时补上"上"的方向）。
import type { Renderer } from '@dream/engine';
import { clamp, cross, dot, lerp3, sub, unit, type V3 } from '@qie/park';

export interface View { eye: V3; look: V3; /** 竖直视角（度） */ fov: number; up?: V3; /** 跟多紧：每秒的收敛速度，缺省 10；0 = 直接到位 */ stiff?: number; near?: number; /** 看多远；室内给小一点，外面的整座园子就不画了 */ far?: number }
export class Camera {
  eye: V3 = [0, 3, 180]; look: V3 = [0, 2, 170]; up: V3 = [0, 1, 0]; fov = 55;
  private from: { eye: V3; look: V3; fov: number } | null = null; private blend = 1; private span = 1;
  constructor(private readonly r: Renderer, private readonly canvas: { width: number; height: number }, private readonly ground: (x: number, z: number) => number = () => -99) {
    // 引擎每帧自己从俯仰偏航重算矩阵：算完以后，"上"不是正上方时按我们的方向再转一下
    const cam = r.camera, base = cam.update.bind(cam);
    cam.update = (aspect?: number) => {
      base(aspect);
      if (this.up[1] > 0.9999) return;
      const f = unit(sub(this.look, this.eye)), x = unit(cross(f, this.up)), y = cross(x, f), e = this.eye;
      cam.view.set([x[0], y[0], -f[0], 0, x[1], y[1], -f[1], 0, x[2], y[2], -f[2], 0, -dot(x, e), -dot(y, e), dot(f, e), 1]);
      cam.invView.set([x[0], x[1], x[2], 0, y[0], y[1], y[2], 0, -f[0], -f[1], -f[2], 0, e[0], e[1], e[2], 1]);
      const mulTo = (a: Float32Array, b: Float32Array, o: Float32Array): void => { for (let c = 0; c < 4; c++) for (let q = 0; q < 4; q++) o[c * 4 + q] = a[q]! * b[c * 4]! + a[4 + q]! * b[c * 4 + 1]! + a[8 + q]! * b[c * 4 + 2]! + a[12 + q]! * b[c * 4 + 3]!; };
      mulTo(cam.proj, cam.view, cam.viewProj);
      const p = cam.proj, ip = new Float32Array(16); // 透视矩阵的逆
      ip[0] = 1 / p[0]!; ip[5] = 1 / p[5]!; ip[11] = 1 / p[14]!; ip[14] = 1 / p[11]!; ip[15] = -p[10]! / (p[11]! * p[14]!); ip[8] = 0;
      mulTo(cam.invView, ip, cam.invViewProj);
    };
  }
  /** 下一个镜头从现在的位置用 span 秒摇过去 */
  cut(span = 1.1): void { this.from = { eye: [...this.eye], look: [...this.look], fov: this.fov }; this.blend = 0; this.span = Math.max(0.01, span); }
  apply(dt: number, v: View): void {
    const k = v.stiff === 0 || this.blend < 1 ? 1 : 1 - Math.exp(-dt * (v.stiff ?? 10));
    let eye = lerp3(this.eye, v.eye, k), look = lerp3(this.look, v.look, k), fov = this.fov + (v.fov - this.fov) * (this.blend < 1 ? 1 : Math.min(1, dt * 6));
    if (this.from && Math.hypot(this.from.eye[0] - v.eye[0], this.from.eye[2] - v.eye[2]) > 60) { this.from = null; this.blend = 1; eye = v.eye; look = v.look; fov = v.fov; } // 太远就直接切，不横穿半个园子
    if (this.blend < 1 && this.from) {
      this.blend = Math.min(1, this.blend + dt / this.span);
      const e = this.blend * this.blend * (3 - 2 * this.blend);
      eye = lerp3(this.from.eye, v.eye, e); look = lerp3(this.from.look, v.look, e); fov = this.from.fov + (v.fov - this.from.fov) * e;
      eye[1] = Math.max(eye[1], this.ground(eye[0], eye[2]) + 0.35);
    }
    this.eye = eye; this.look = look; this.fov = fov;
    this.up = unit(lerp3(this.up, v.up ?? [0, 1, 0], 1 - Math.exp(-dt * 14)));
    const c = this.r.camera, d = sub(eye, look), l = Math.hypot(...d) || 1;
    c.target = look; c.distance = l; c.pitch = Math.asin(clamp(d[1] / l, -0.9999, 0.9999)); c.yaw = Math.atan2(d[0], d[2]); // 竖着拿手机时左右太窄：把视角放宽，横着能看到的不少于方画面的八成半
    const cv = this.canvas, asp = cv.width / Math.max(1, cv.height), half = Math.tan((fov * Math.PI) / 360);
    c.fov = 2 * Math.atan(asp < 0.85 ? half * Math.min(1.75, 0.85 / asp) : half);
    c.near = v.near ?? 0.12; c.far = v.far ?? 2400;
    c.position.set(eye);
  }
  get forward(): V3 { return unit(sub(this.look, this.eye)); }
}
