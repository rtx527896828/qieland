// 光和后处理的底子：故事书一样暖、干净的写实。游戏和看模型的页都用这一份，看到的颜色才一样。
import type { Renderer } from '@dream/engine';

export function applyLook(r: Renderer): void {
  r.outline.mode = 'none';
  Object.assign(r.post, { tonemap: 'agx', palette: 0, paper: 0, contrast: 1.16, saturation: 1.17, vignette: 0.16, ao: 0.75, aoRadius: 0.9, aoDistance: 140, aoFine: 0.45, aoFineRadius: 0.16, contact: 0.55, sky: 1, localShadows: 0.32, localHighlights: 0.2, localMax: 1.6 });
  r.env.conserve = true;
  r.env.diffuse = 0.55;
  Object.assign(r.shadow, { resolution: 2048, cascades: 4, cascadeLambda: 0.82, maxDistance: 420, casterHeight: 70, backExtend: 140, softRadius: 1.8, refresh: [1, 1, 2, 4], minCasterTexels: 2 });
  r.bloom.strength = 0.35;
  r.bloom.threshold = 1.4;
}
