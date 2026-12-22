// 在后台线程里烤天空贴图：用同一个 createSky，只把它要交给渲染器的那张图截下来，压成半精度传回去。
import { packHalfRgba, type EnvMapData, type Renderer } from '@dream/engine';
import { createSky, type Weather } from '@dream/nature';

export interface SkyAsk { id: number; size: number; hour: number; weather: Weather }
export interface SkyDone { id: number; size: number; levels: Uint16Array<ArrayBuffer>[][] }
addEventListener('message', (e: MessageEvent<SkyAsk>) => {
  const { id, size, hour, weather } = e.data;
  let map: EnvMapData | null = null;
  const stub = { light: {}, fog: {}, bloom: {}, post: {}, weather: {}, setEnvironment: (m: EnvMapData | null) => { map = m; } } as unknown as Renderer;
  Object.assign(createSky(stub, { envSize: size }), { hour, weather }).apply();
  const levels = map!['levels' as never] as Float32Array[][], out = levels.map((f) => f.map((q) => packHalfRgba(q) as Uint16Array<ArrayBuffer>));
  (self as unknown as { postMessage(m: SkyDone, t: Transferable[]): void }).postMessage({ id, size, levels: out }, out.flat().map((q) => q.buffer));
});
