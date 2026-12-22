// 看模型：/look.html?ids=组/id,组/id   摆成一排（按各自的大小留空），铺石地面，下午的光；night=1 夜里。
// 镜头由 tools/shots/look.mjs 用 window.__look.aim(yaw 度, pitch 度, 放大) 来摆；page.solo(i) 只看第 i 件。
import { Renderer, createGpuContext } from '@dream/engine';
import { createSky } from '@dream/nature';
import { applyLook } from '@qie/game/look';
import { createModels } from '@qie/game/models';
import { createPalette } from '@qie/game/palette';

const q = new URLSearchParams(location.search);
const w = window as unknown as Record<string, unknown>;
const fail = (m: string): void => { console.error(m); w['__error'] = m; };
try {
  const canvas = document.getElementById('c') as HTMLCanvasElement;
  const r = await Renderer.create(await createGpuContext(canvas), { onError: fail });
  applyLook(r);
  const pal = await createPalette(r, './'), models = await createModels(r, pal, './');
  const ids = (q.get('ids') ?? '').split(',').filter(Boolean);
  const list = await Promise.all(ids.map((id) => models.load(id)));
  const S = 400;
  const g = r.createMesh({ name: 'g', positions: new Float32Array([-S, 0, -S, -S, 0, S, S, 0, S, S, 0, -S]), normals: new Float32Array([0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0]), uvs: new Float32Array(8), indices: new Uint32Array([0, 1, 2, 0, 2, 3]), submeshes: [{ material: 0, start: 0, count: 6 }], bounds: { min: [-S, 0, -S], max: [S, 0, S] } }, [pal.get('paver_cream')]);
  r.addStatic(g, { castShadow: false });
  let x = 0;
  const spots = list.map((l) => {
    const width = l.meta.max[0] - l.meta.min[0], at = x - l.meta.min[0];
    x += width * 1.12 + 0.15;
    return at;
  });
  const mid = x / 2;
  const y = list.map((l) => (l.meta.min[1] < 0 ? -l.meta.min[1] : 0));
  const insts = list.map((l, i) => (l.mesh.skinned ? r.addSkinned(l.mesh) : r.addStatic(l.mesh, { matrix: [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, spots[i]! - mid, y[i]!, 0, 1] })));
  insts.forEach((inst, i) => {
    inst.setMatrix([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, spots[i]! - mid, y[i]!, 0, 1]);
    const s = list[i]!.data.skeleton;
    if (s) {
      const pal16 = new Float32Array(s.joints.length * 16);
      for (let j = 0; j < s.joints.length; j++) pal16.set([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1], j * 16);
      (inst as ReturnType<Renderer['addSkinned']>).setPalette(pal16);
    }
  });
  const sky = createSky(r, { envSize: 256 });
  sky.hour = q.get('night') === '1' ? 20.5 : 15.2;
  sky.weather = 'clear';
  sky.apply();
  if (q.get('night') === '1') {
    pal.night(1);
    list.forEach((l, i) => l.meta.lights?.slice(0, 40).forEach((t) => r.lights.add({ position: [t.p[0] + spots[i]! - mid, t.p[1] + y[i]!, t.p[2]], color: [1, 0.7, 0.4], intensity: 3 * t.power, radius: t.radius })));
  }
  const all = { min: [-mid, 0, Math.min(...list.map((l) => l.meta.min[2]))], max: [x - mid, Math.max(...list.map((l, i) => l.meta.max[1] + y[i]!)), Math.max(...list.map((l) => l.meta.max[2]))] };
  const aim = (yaw: number, pitch: number, zoom = 1, i = -1): void => {
    const b = i < 0 ? all : { min: [spots[i]! - mid + list[i]!.meta.min[0], y[i]! + list[i]!.meta.min[1], list[i]!.meta.min[2]], max: [spots[i]! - mid + list[i]!.meta.max[0], y[i]! + list[i]!.meta.max[1], list[i]!.meta.max[2]] };
    const c = [0, 1, 2].map((k) => (b.min[k]! + b.max[k]!) / 2) as [number, number, number], d = [0, 1, 2].map((k) => b.max[k]! - b.min[k]!);
    const yw = (yaw * Math.PI) / 180, wide = Math.abs(Math.cos(yw)) * d[0]! + Math.abs(Math.sin(yw)) * d[2]!;
    r.camera.fov = (32 * Math.PI) / 180;
    const t = Math.tan(r.camera.fov / 2);
    r.camera.target = c;
    r.camera.yaw = yw;
    r.camera.pitch = (pitch * Math.PI) / 180;
    r.camera.distance = (Math.max((d[1]! * 1.12) / 2 / t, (wide * 1.1) / 2 / t / (canvas.clientWidth / canvas.clientHeight)) + (Math.abs(Math.sin(yw)) * d[0]! + Math.abs(Math.cos(yw)) * d[2]!) / 2) / zoom;
    r.camera.near = Math.max(0.02, r.camera.distance / 200);
    r.camera.far = 3000;
  };
  aim(25, 14);
  w['__look'] = { aim, r, n: list.length };
  await r.ready();
  let n = 0;
  const loop = (): void => { sky.update(1 / 60, r.camera.position as unknown as [number, number, number], [0, 0, -1]); r.render(1); if (++n === 6) w['__ready'] = true; requestAnimationFrame(loop); };
  loop();
} catch (e) { fail(String(e instanceof Error ? e.stack : e)); }
