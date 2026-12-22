// 构建的最后一步：把 dist 里的 .wxm 压成 .qwz（packages/game/src/pack.ts），原来的删掉。
//   tsx tools/pack.ts <dist 目录>
import { existsSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { gzipSync } from 'node:zlib';
import { decodeModel } from '../engine/packages/format/src/index';
import { encodePack } from '../packages/game/src/pack';

export function packDir(dir: string): { files: number; from: number; to: number } {
  const sum = { files: 0, from: 0, to: 0 };
  if (!existsSync(dir)) return sum;
  for (const n of readdirSync(dir, { recursive: true, encoding: 'utf8' }).filter((f) => f.endsWith('.wxm'))) {
    const f = join(dir, n), raw = readFileSync(f), out = gzipSync(encodePack(decodeModel(new Uint8Array(raw))), { level: 9 });
    writeFileSync(f.replace(/\.wxm$/, '.qwz'), out); rmSync(f); sum.files++; sum.from += raw.length; sum.to += out.length;
  }
  return sum;
}
for (const d of ['models', 'nature']) { const s = packDir(join(resolve(process.argv[2]!), d)); console.log(`${d}：${s.files} 件，${(s.from / 1e6).toFixed(1)} → ${(s.to / 1e6).toFixed(1)} MB`); }
