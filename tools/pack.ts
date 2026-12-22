// 构建的最后一步：把 dist 里的 .wxm 压成 .qwz（packages/game/src/pack.ts），原来的删掉；再各出一份手机用的省面版 .lo.qwz（lite.ts）。
//   tsx tools/pack.ts <dist 目录>
import { existsSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { gzipSync } from 'node:zlib';
import { decodeModel, type ModelData } from '../engine/packages/format/src/index';
import { encodePack } from '../packages/game/src/pack';
import { PHONE, liteModel } from './lite';

export async function packDir(dir: string): Promise<{ files: number; from: number; to: number; lite: number }> {
  const sum = { files: 0, from: 0, to: 0, lite: 0 };
  if (!existsSync(dir)) return sum;
  for (const n of readdirSync(dir, { recursive: true, encoding: 'utf8' }).filter((f) => f.endsWith('.wxm'))) {
    const f = join(dir, n), raw = readFileSync(f), m = decodeModel(new Uint8Array(raw)), pack = (q: ModelData): Buffer => gzipSync(encodePack(q), { level: 9 }), out = pack(m), lo = pack(await liteModel(m, PHONE));
    writeFileSync(f.replace(/\.wxm$/, '.qwz'), out); writeFileSync(f.replace(/\.wxm$/, '.lo.qwz'), lo); rmSync(f); sum.lite += lo.length; sum.files++; sum.from += raw.length; sum.to += out.length;
  }
  return sum;
}
for (const d of ['models', 'nature']) { const s = await packDir(join(resolve(process.argv[2]!), d)); console.log(`${d}：${s.files} 件，${(s.from / 1e6).toFixed(1)} → ${(s.to / 1e6).toFixed(1)} MB，省面版 ${(s.lite / 1e6).toFixed(1)} MB`); }
