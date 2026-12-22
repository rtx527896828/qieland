// 烘地面：每米一个高度、每半米八种料的量（算一遍要好几秒，不放在进游戏时做）。改了 packages/park 的布局或地形后跑一次。
//   pnpm ground     写 apps/web/public/ground.bin（gzip：高度 Int16 厘米，然后两张 RGBA 控制图）
import { mkdirSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { gzipSync } from 'node:zlib';
import { NX, NZ, X0, Z0, buildGround, cover, heights } from '../packages/park/src/index';

const h = heights(), g = buildGround(h), S = 2, W = NX * S, H = NZ * S;
const cm = new Int16Array(h.length + (h.length & 1));
h.forEach((v, i) => (cm[i] = Math.round(v * 100)));
const a = new Uint8Array(W * H * 4), b = new Uint8Array(W * H * 4), o = new Float32Array(8);
for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
  const x = X0 + (i + 0.5) / S, z = Z0 + (j + 0.5) / S, y = g.at(x, z), k = (j * W + i) * 4;
  if (y < -2.5) { a[k + 2] = 255; continue; }
  cover(x, z, y, g.normal(x, z)[1], o);
  for (let q = 0; q < 4; q++) { a[k + q] = Math.round(o[q]! * 255); b[k + q] = Math.round(o[q + 4]! * 255); }
}
const out = join(resolve(import.meta.dirname, '..'), 'apps', 'web', 'public');
mkdirSync(out, { recursive: true });
const z = gzipSync(Buffer.concat([Buffer.from(cm.buffer), a, b]), { level: 9 });
writeFileSync(join(out, 'ground.bin'), z);
console.log(`ground.bin ${(z.length / 1024).toFixed(0)} KB，最高 ${h.reduce((m, v) => Math.max(m, v), 0).toFixed(1)} 米`);
