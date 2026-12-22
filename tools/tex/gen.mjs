// 平铺贴图的原图：素材机上的 ComfyUI 出（没有规则图案的那几种）。有规则图案的（鱼鳞瓦、石块、铺石、木板、灯芯绒、帆布）由 make.py 直接算。
//   COMFYUI_URL=… node tools/tex/gen.mjs [名字 …]   → .cache/tex/<名字>.png      然后 python tools/tex/make.py
import { existsSync, mkdirSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { createComfy } from '../../engine/tools/comfy/index.mjs';
const out = resolve(import.meta.dirname, '..', '..', '.cache', 'tex');
mkdirSync(out, { recursive: true });
const STYLE = 'flat texture scan photographed straight on, filling the whole frame edge to edge, uniform scale, perfectly even diffuse lighting, no shadows, no perspective, no border, high detail material photo for a game texture';
const SET = {
  plaster: 'smooth hand-trowelled lime stucco wall, light neutral grey, soft subtle trowel marks and very faint mottling, clean and well kept',
  plush: 'extreme macro of short soft minky plush toy fabric, dense tiny velvety pile fibres brushed in slightly different directions, light neutral grey, soft and cuddly',
  grass: 'a lush well kept park lawn seen from directly above, dense short fine blades of fresh green grass, a few tiny clover leaves',
  rock: 'a clean natural cliff rock face, light warm grey stone, layered facets and cracks, stylized storybook look',
  soil: 'dark rich garden soil with small crumbs and a few bits of bark mulch, seen from directly above',
  sand: 'fine pale golden beach sand with gentle wind ripples and a few tiny shell fragments, seen from directly above',
  hedge: 'a dense clipped boxwood hedge surface, thousands of tiny rounded overlapping green leaves filling the frame, straight on',
  blossom: 'a dense carpet of small five-petalled flowers packed tightly together, light grey-white petals, tiny gaps with dark green leaves, seen from directly above',
  crystal: 'the inside of a pale amethyst crystal, soft cloudy veils, fine straight internal fractures and facets, light neutral lilac grey',
  gravel: 'compacted fine pale beige park path gravel, tiny rounded stones pressed into sandy ground, seen from directly above',
};
const names = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(SET).filter((n) => !existsSync(join(out, `${n}.png`)));
const comfy = createComfy();
await Promise.all(names.map(async (n) => {
  await comfy.textToImage({ preset: 'qwen-image-2.1@1', prompt: `${SET[n]}. ${STYLE}`, negative: 'perspective, shadow, vignette, frame, object, text, watermark, blurry, depth of field', width: 1024, height: 1024, seed: 5150, out: join(out, `${n}.png`) });
  console.log(n);
}));
