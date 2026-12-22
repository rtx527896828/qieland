// 模型：public/models/index.json 是清单（面数、包围盒、灯、挂点），<组>/<id>.wxm 是网格。读过的留着，同一件只读一次。
import type { Mesh, Renderer } from '@dream/engine';
import type { ModelData, Vec3 } from '@dream/format';
import { readModel } from './pack';
import type { Palette } from './palette';

export interface Socket { p: Vec3; yaw: number }
export interface Meta {
  tris: number;
  min: Vec3;
  max: Vec3;
  moving?: boolean;
  lights?: { p: Vec3; color: string; radius: number; power: number }[];
  sockets?: Record<string, Socket>;
}
export interface Loaded { id: string; mesh: Mesh; meta: Meta; data: ModelData }
export interface Models {
  readonly index: Record<string, Meta>;
  has(id: string): boolean;
  load(id: string): Promise<Loaded>;
}
export async function createModels(r: Renderer, pal: Palette, base: string, lite = false): Promise<Models> {
  const index = (await (await fetch(`${base}models/index.json`)).json()) as Record<string, Meta>;
  const cache = new Map<string, Promise<Loaded>>();
  return {
    index,
    has: (id) => id in index,
    load(id) {
      let p = cache.get(id);
      if (!p) {
        p = (async () => {
          const meta = index[id];
          if (!meta) throw new Error(`没有模型 ${id}`);
          const data = await readModel(`${base}models/${id}.wxm`, lite);
          // 素材机出的摆件自带贴图；我们自己建的只有材质名，按材质表配
          return { id, meta, data, mesh: data.textures.length ? (await r.uploadModel(data)).meshes[0]! : pal.mesh(data, meta.moving) };
        })();
        cache.set(id, p);
      }
      return p;
    },
  };
}
