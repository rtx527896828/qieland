// 跑 tools/blender/ 下的建模脚本：Blender 出 .qmesh → 转成 .wxm，放进 apps/web/public/models/<组>/，并更新 models/index.json。
//   node tools/blender/run.mjs <脚本.py> [id …]        不写 id = 脚本里全部
// 全部资产在一个 Blender 进程里依次建（几秒一件），转换并行。Blender 不在默认位置时设环境变量 BLENDER。
import { spawn } from 'node:child_process';
import { mkdirSync } from 'node:fs';
import { join, resolve } from 'node:path';

const root = resolve(import.meta.dirname, '..', '..');
const blender = process.env.BLENDER ?? 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe';
const [script, ...only] = process.argv.slice(2);
if (!script) throw new Error('用法：node tools/blender/run.mjs <脚本.py> [id …]');
const out = join(root, '.cache', 'qmesh');
mkdirSync(out, { recursive: true });
const run = (cmd, args, o = {}) => new Promise((ok, no) => {
  const p = spawn(cmd, args, { cwd: root, ...o });
  let s = '';
  p.stdout.on('data', (d) => (s += d));
  p.stderr.on('data', (d) => (s += d));
  p.on('error', no);
  p.on('close', (code) => ok({ code, s }));
});
const py = (...a) => run(blender, ['-b', '--factory-startup', '--python-exit-code', '3', '-P', join(root, 'tools', 'blender', script), '--', ...a], { env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1' } });
let ids = only;
if (!ids.length) {
  const l = await py('--list');
  const line = l.s.split('\n').find((x) => x.startsWith('ASSETS '));
  if (!line) throw new Error(`脚本没有列出资产：\n${l.s.slice(-3000)}`);
  ids = Object.keys(JSON.parse(line.slice(7)));
}
const b = await py(out, ...ids);
const done = b.s.split('\n').filter((l) => l.startsWith('DONE '));
if (b.code !== 0) console.log(b.s.split('\n').filter((l) => !/^(Blender|DONE|\s*$)/.test(l)).join('\n').slice(-3000));
if (done.length) {
  const c = await run('node', ['--import', 'tsx', join(root, 'tools', 'convert.ts'), ...done.map((l) => l.split(' ')[1])]);
  console.log(done.map((l) => l.slice(5).trim()).join('\n'));
  console.log(c.s.trim());
  if (c.code !== 0) process.exit(1);
}
process.exit(b.code === 0 ? 0 : 1);
