// 时间一直在走，天空贴图每十来秒要换一张。引擎的 sky.apply 在主线程上烤，一次卡两百毫秒；
// 这里挪到后台线程，烤好后每帧传一面，传齐了再换上。开场和一下子跳很远的钟点还是当场烤。
import type { EnvMapData, Renderer } from '@dream/engine';
import type { Sky, SkyOptions } from '@dream/nature';
import type { SkyAsk, SkyDone } from './skyworker';

/** 渲染器里换环境贴图要动的几样（setEnvironment 做的就是这些，只是它一次传完） */
interface EnvSlot { device: GPUDevice; envTexture: GPUTexture; envView: GPUTextureView; envMips: number; bindFrameMain(): void }

export function createSkyBaker(r: Renderer, o: SkyOptions, size: number): { apply(sky: Sky): void; update(): void } {
  const slot = r as unknown as EnvSlot, real = r.setEnvironment.bind(r);
  let worker: Worker | null = null, id = 0, busy = false, key = '', last = NaN, wait: SkyAsk | null = null, job: { done: SkyDone; tex: GPUTexture; at: number } | null = null;
  try { worker = new Worker(new URL('./skyworker.ts', import.meta.url), { type: 'module' }); } catch { /* 开不了线程：照旧当场烤 */ }
  const drop = (): void => { job?.tex.destroy(); job = null; };
  const send = (): void => { if (worker && wait && !busy) { busy = true; worker.postMessage(wait); wait = null; } };
  worker?.addEventListener('error', () => { worker = null; busy = false; });
  worker?.addEventListener('message', (e: MessageEvent<SkyDone>) => {
    busy = false; send();
    if (e.data.id !== id) return; // 等的时候又换了钟点
    drop();
    job = { done: e.data, at: 0, tex: slot.device.createTexture({ label: 'env', size: [size, size, 6], format: 'rgba16float', mipLevelCount: e.data.levels.length, usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST }) };
  });
  r.setEnvironment = (m: EnvMapData | null): void => { if (m?.size !== 1) real(m); }; // 1 = 下面故意让 apply 别烤
  return {
    apply(sky) {
      const near = worker !== null && Math.abs(sky.hour - last) < 0.5, k = `${Math.round(sky.hour * 6)}|${sky.weather}`;
      last = sky.hour; o.envSize = near ? 1 : size; sky.apply();
      if (k === key) return;
      key = k; id++; drop(); wait = null;
      if (near) { wait = { id, size, hour: sky.hour, weather: sky.weather }; send(); }
    },
    update() {
      if (!job) return;
      const { done, tex } = job, put = (level: number, face: number): void => { const s = done.size >> level; slot.device.queue.writeTexture({ texture: tex, mipLevel: level, origin: [0, 0, face] }, done.levels[level]![face]!, { bytesPerRow: s * 8, rowsPerImage: s }, [s, s, 1]); };
      if (job.at < 6) put(0, job.at);
      else {
        for (let l = 1; l < done.levels.length; l++) for (let f = 0; f < 6; f++) put(l, f);
        slot.envTexture.destroy(); slot.envTexture = tex; slot.envMips = done.levels.length; slot.envView = tex.createView({ dimension: 'cube' }); slot.bindFrameMain(); job = null; return;
      }
      job.at++;
    },
  };
}
