// 摆件（只放着、不近看的）：素材机上的 ComfyUI 出概念图 → Pixal3D 图生三维 → 摆正到真实米制（底面 y = 0、水平居中）→ .wxm（自带贴图）。
// 对称的、会动的、要近看的在 tools/blender/ 里直接建。环境变量 COMFYUI_URL 指向 ComfyUI。
//   node tools/props/build.mjs concept [id …] [--seed 7]    概念图：.cache/pixal/<id>.concept.png
//   node tools/props/build.mjs model   [id …] [--seed 42]   → .cache/pixal/<id>.glb
//   node tools/props/build.mjs import  [id …]               摆正、减面、压贴图 → apps/web/public/models/props/<id>.wxm，并记进 models/index.json
// 只提交工作流、取结果。
import { spawn } from 'node:child_process';
import { mkdirSync, readFileSync, renameSync, rmdirSync, statSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { join, resolve } from 'node:path';
import { buildTextToImage, createClient, resolvePreset, variantFor } from '../../engine/tools/comfy/index.mjs';

const root = resolve(import.meta.dirname, '..', '..');
const req = createRequire(join(root, 'engine/tools/assets/package.json'));
const work = join(root, '.cache', 'pixal');
mkdirSync(work, { recursive: true });

const STYLE =
  'a single isolated 3D game asset, the whole object fully visible and centered with empty space around it, three-quarter view from slightly above, plain flat solid medium gray background, no ground plane, no cast shadow, no other objects, no people, no text, charming storybook theme park prop, chunky rounded simplified shapes, clean readable silhouette, soft warm natural colors, neutral even diffuse studio lighting, true unshaded base colors, no dramatic lighting';
/** span：最长的水平边（max）或高（height）是多少米；sink：底下埋进地里几成；level：'flat' 最薄的方向朝上，'long' 最长的方向放水平 */
const ASSETS = {
  // 甜品园
  macarons: { span: 3.2, axis: 'height', desc: 'a tall tower of seven giant stacked macarons, alternating pistachio green, raspberry pink, lavender and cream, ruffled feet, glossy cream filling, a strawberry on top' },
  cupcake: { span: 3, axis: 'height', desc: 'one giant cupcake with a pleated striped paper cup, tall swirl of lavender buttercream frosting, colorful sprinkles, a cherry on top' },
  donut: { span: 3, axis: 'height', desc: 'one giant donut standing upright on its edge in a chunky wafer stand, thick pink icing dripping, rainbow sprinkles' },
  icecream: { span: 3.6, axis: 'height', desc: 'a giant ice cream sundae in a fluted glass bowl, three scoops strawberry mint vanilla, wafer sticks, chocolate sauce, a cherry' },
  lollipops: { span: 3.4, axis: 'height', desc: 'three giant thick swirl lollipops of different heights planted in a mound of round gumdrops, pink purple and yellow swirls, thick white sticks' },
  cake: { span: 3.4, axis: 'height', desc: 'a giant three tier celebration cake on a scalloped stand, cream frosting with piped shells, berries and small sugar flowers' },
  // 收成林
  pumpkins: { span: 2.6, axis: 'max', sink: 0.05, desc: 'a pile of five plump orange and pale green pumpkins of different sizes with curly stems and a few leaves', largest: false },
  pumpkin_giant: { span: 3.2, axis: 'max', sink: 0.07, desc: 'one enormous ribbed prize pumpkin, warm orange, thick curled green stem with two big leaves' },
  mushroom_red: { span: 5.2, axis: 'height', desc: 'one giant storybook toadstool with a wide domed red cap with raised cream spots, thick cream stem with a ruffled skirt, small moss at the base' },
  mushrooms: { span: 2.8, axis: 'height', desc: 'a cluster of four storybook mushrooms with coral and lilac caps of different heights growing together from a mossy mound' },
  hay: { span: 2.6, axis: 'max', desc: 'three round and square golden hay bales stacked together tied with rope' },
  scarecrow: { span: 2.3, axis: 'height', desc: 'a friendly stuffed scarecrow on a wooden post, burlap head with button eyes and stitched smile, straw hat, patched purple shirt, arms out' },
  veg_cart: { span: 2.4, axis: 'max', desc: 'an old wooden wheelbarrow overflowing with eggplants, tomatoes, corn, carrots and cabbages' },
  veg_crates: { span: 1.9, axis: 'max', desc: 'three wooden market crates stacked in steps filled with shiny eggplants, red tomatoes and green cabbages' },
  // 石头
  rock_a: { span: 2.6, axis: 'max', sink: 0.28, desc: 'one large rounded weathered boulder, warm light grey stone, a little green moss on top' },
  rock_b: { span: 1.8, axis: 'max', sink: 0.16, desc: 'three smooth river boulders of different sizes leaning together, warm grey and tan stone, small ferns at the base' },
  rock_c: { span: 3.8, axis: 'max', sink: 0.2, desc: 'a low wide layered rock outcrop, warm grey and tan strata, moss and tiny flowers in the cracks' },
  // 码头和海滩
  barrels: { span: 1.9, axis: 'max', desc: 'three wooden barrels, one lying on its side, with a coil of thick rope and a small fishing net' },
  rowboat: { span: 3.6, axis: 'max', desc: 'a small clinker built wooden rowing boat painted purple and cream with two oars inside', level: 'long' },
  sandcastle: { span: 1.8, axis: 'max', desc: 'a charming sandcastle with onion dome towers, shells as decoration, a small paper flag, a red bucket and a spade beside it' },
  lifebuoy: { span: 1.9, axis: 'height', desc: 'a white painted wooden post stand with a red and white lifebuoy ring and a coiled rope hanging on it' },
  // 街上
  gifts: { span: 1.7, axis: 'max', desc: 'a pile of five wrapped gift boxes with big satin bows, purple, mint, cream and gold paper' },
  suitcases: { span: 1.4, axis: 'max', desc: 'three vintage leather suitcases stacked with travel stickers and a small teddy bear on top' },
  picnic: { span: 1.6, axis: 'max', desc: 'a wicker picnic basket on a folded red checkered blanket, with a baguette, croissants, grapes and a bottle of juice' },
  milk_churn: { span: 1.3, axis: 'height', desc: 'two old metal milk churns filled with sunflowers and lavender' },
};
const argv = process.argv.slice(2);
const seedArg = argv.includes('--seed') ? Number(argv[argv.indexOf('--seed') + 1]) : null;
const [cmd, ...ids0] = argv.filter((a, i) => !a.startsWith('--') && argv[i - 1] !== '--seed');
const ids = ids0.length ? ids0 : Object.keys(ASSETS);
for (const id of ids) if (!ASSETS[id]) throw new Error(`没有这件：${id}`);
const client = createClient({ url: process.env.COMFYUI_URL });
const secs = (t) => `${((Date.now() - t) / 1000).toFixed(0)} 秒`;

async function fetchOutput(graph, pick, to) {
  const h = await client.wait(await client.queue(graph));
  const f = client.outputsOf(h).find(pick);
  if (!f) throw new Error(`没有拿到输出：${JSON.stringify(h.outputs).slice(0, 500)}`);
  await client.downloadTo(f, to);
}

const run = (cmd, args) => new Promise((ok, no) => {
  const p = spawn(cmd, args, { cwd: root, shell: true });
  let t = '';
  p.stdout.on('data', (d) => (t += d));
  p.stderr.on('data', (d) => (t += d));
  p.on('close', (code) => (code ? no(new Error(t.slice(-1500))) : ok(t)));
});
/** 记进 models/index.json：和建模那边用同一把目录锁 */
function note(id, meta) {
  const lock = join(root, '.cache', 'index.lock'), file = join(root, 'apps/web/public/models/index.json');
  for (let i = 0; ; i++) { try { mkdirSync(lock); break; } catch { if (i > 200) throw new Error(`锁没放：${lock}`); Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 50); } }
  try {
    const all = { ...JSON.parse(readFileSync(file, 'utf8')), [id]: meta };
    writeFileSync(`${file}.tmp`, `{\n${Object.keys(all).sort().map((k) => ` ${JSON.stringify(k)}: ${JSON.stringify(all[k])}`).join(',\n')}\n}\n`);
    renameSync(`${file}.tmp`, file);
  } finally { rmdirSync(lock); }
}

/** 只留最大的一块连着的面（按位置相同的顶点算连着） */
function largest(scene) {
  scene.traverse((n) => n.getMesh()?.listPrimitives().forEach((p) => {
    const x = p.getAttribute('POSITION').getArray();
    const idx = Array.from(p.getIndices().getArray());
    const byPos = new Map(), par = [];
    const id = Array.from({ length: x.length / 3 }, (_, i) => { const k = `${x[i * 3].toFixed(4)},${x[i * 3 + 1].toFixed(4)},${x[i * 3 + 2].toFixed(4)}`; if (!byPos.has(k)) { byPos.set(k, par.length); par.push(par.length); } return byPos.get(k); });
    const find = (i) => { while (par[i] !== i) i = par[i] = par[par[i]]; return i; };
    for (let t = 0; t < idx.length; t += 3) { par[find(id[idx[t + 1]])] = find(id[idx[t]]); par[find(id[idx[t + 2]])] = find(id[idx[t]]); }
    const cnt = new Map();
    for (let t = 0; t < idx.length; t += 3) { const r = find(id[idx[t]]); cnt.set(r, (cnt.get(r) ?? 0) + 1); }
    const best = [...cnt].sort((a, b) => b[1] - a[1])[0][0];
    const keep = [];
    for (let t = 0; t < idx.length; t += 3) if (find(id[idx[t]]) === best) keep.push(idx[t], idx[t + 1], idx[t + 2]);
    // 丢掉的顶点收到留下的那块上，包围盒才对
    const used = new Set(keep), at = p.getAttribute('POSITION'), f = keep[0];
    const arr = Float32Array.from(x);
    for (let i = 0; i < arr.length / 3; i++) if (!used.has(i)) arr.set([x[f * 3], x[f * 3 + 1], x[f * 3 + 2]], i * 3);
    at.setArray(arr);
    p.getIndices().setArray(new Uint32Array(keep));
  }));
}

/** 按顶点的主轴把模型转平（直接改顶点和法线、切线） */
function level(scene, mode) {
  const prims = [];
  scene.traverse((n) => n.getMesh()?.listPrimitives().forEach((p) => prims.push(p)));
  const P = prims.flatMap((p) => { const x = p.getAttribute('POSITION').getArray(); return Array.from({ length: x.length / 3 }, (_, i) => [x[i * 3], x[i * 3 + 1], x[i * 3 + 2]]); });
  const m = [0, 1, 2].map((i) => P.reduce((s, q) => s + q[i], 0) / P.length);
  const C = [0, 1, 2].map((i) => [0, 1, 2].map((j) => P.reduce((s, q) => s + (q[i] - m[i]) * (q[j] - m[j]), 0) / P.length));
  const norm = (v) => { const l = Math.hypot(...v); return v.map((x) => x / l); };
  const cross = (u, v) => [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
  const mul = (M, v) => M.map((r) => r[0] * v[0] + r[1] * v[1] + r[2] * v[2]);
  const power = (M) => { let v = norm([0.7, 0.4, 0.6]); for (let i = 0; i < 500; i++) v = norm(mul(M, v)); return v; };
  const long = power(C);
  const tr = C[0][0] + C[1][1] + C[2][2];
  let up = power(C.map((r, i) => r.map((x, j) => (i === j ? tr : 0) - x)));    // 方差最小的方向
  let x = long;
  if (mode === 'long') { const d = long[1]; up = norm([0 - long[0] * d, 1 - long[1] * d, 0 - long[2] * d]); }
  if (up[1] < 0) up = up.map((v) => -v);
  { const d = x[0] * up[0] + x[1] * up[1] + x[2] * up[2]; x = norm(x.map((v, i) => v - up[i] * d)); }
  const z = cross(x, up);
  turn(scene, [x, up, z]);
}

/** 图生三维把概念图的俯角也做进了模型里：绕横轴转，找底下那一薄层铺得最开的角度，就是放平了 */
function pitchOf(scene) {
  const P = [];
  scene.traverse((n) => { const m = n.getWorldMatrix(); n.getMesh()?.listPrimitives().forEach((p) => { const a = p.getAttribute('POSITION').getArray(); for (let i = 0; i < a.length; i += 3) P.push([0, 1, 2].map((k) => m[k] * a[i] + m[4 + k] * a[i + 1] + m[8 + k] * a[i + 2] + m[12 + k])); }); });
  const score = [];
  for (let t = -34; t <= 34; t++) {
    const c = Math.cos((t * Math.PI) / 180), n = Math.sin((t * Math.PI) / 180), Q = P.map((p) => [p[0], p[1] * c - p[2] * n, p[1] * n + p[2] * c]);
    let y0 = 1e9, y1 = -1e9, a = [1e9, -1e9, 1e9, -1e9];
    for (const q of Q) { y0 = Math.min(y0, q[1]); y1 = Math.max(y1, q[1]); }
    for (const q of Q) if (q[1] < y0 + (y1 - y0) * 0.03) a = [Math.min(a[0], q[0]), Math.max(a[1], q[0]), Math.min(a[2], q[2]), Math.max(a[3], q[2])];
    score.push([t, (a[1] - a[0]) * (a[3] - a[2])]);
  }
  const top = Math.max(...score.map((q) => q[1])), good = score.filter((q) => q[1] > top * 0.97);
  return good.reduce((q, g) => q + g[0], 0) / good.length;
}

function turn(scene, R) {
  const mul = (M, v) => M.map((r) => r[0] * v[0] + r[1] * v[1] + r[2] * v[2]);
  const prims = [];
  scene.traverse((n) => n.getMesh()?.listPrimitives().forEach((p) => prims.push(p)));
  for (const p of prims) for (const [name, n] of [['POSITION', 3], ['NORMAL', 3], ['TANGENT', 4]]) {
    const at = p.getAttribute(name);
    if (!at) continue;
    const arr = Float32Array.from(at.getArray());
    for (let i = 0; i < arr.length; i += n) arr.set(mul(R, [arr[i], arr[i + 1], arr[i + 2]]), i);
    at.setArray(arr);
  }
}

if (cmd === 'concept') {
  const v = variantFor(resolvePreset('t2i', 'qwen-image-2.1@1').preset, '24gb');
  await Promise.all(ids.map(async (id) => {
    const t = Date.now();
    await fetchOutput(buildTextToImage(v, { prompt: `${ASSETS[id].desc}, ${STYLE}`, seed: seedArg ?? 7, prefix: `qie/${id}` }), (f) => /\.png$/.test(f.filename), join(work, `${id}.concept.png`));
    console.log(`概念图 ${id} ${secs(t)}`);
  }));
} else if (cmd === 'model') {
  await Promise.all(ids.map(async (id) => {
    const t = Date.now();
    const g = JSON.parse(readFileSync(join(import.meta.dirname, 'pixal3d.json'), 'utf8'));
    const seed = seedArg ?? 42;
    g['122'].inputs.image = await client.upload(join(work, `${id}.concept.png`), `qie_${id}.png`);
    g['316'].inputs.value = false;
    g['186'].inputs.target_face_count = 12000;
    g['288'].inputs.value = 2048;
    for (const n of ['3', '12', '18', '23']) g[n].inputs.seed = seed + Number(n);
    g['322'].inputs.filename_prefix = `qie/${id}`;
    await fetchOutput(g, (f) => /\.glb$/.test(f.filename), join(work, `${id}.glb`));
    console.log(`模型 ${id} ${secs(t)}  ${(statSync(join(work, `${id}.glb`)).size / 1e6).toFixed(1)} MB`);
  }));
} else if (cmd === 'import') {
  const { NodeIO, getBounds } = req('@gltf-transform/core');
  const { ALL_EXTENSIONS } = req('@gltf-transform/extensions');
  await Promise.all(ids.map(async (id) => {
    const a = ASSETS[id];
    const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
    const doc = await io.read(join(work, `${id}.glb`));
    const scene = doc.getRoot().getDefaultScene() ?? doc.getRoot().listScenes()[0];
    if (a.largest) largest(scene);
    if (a.level) level(scene, a.level);
    if (a.yaw) { const y = (a.yaw * Math.PI) / 180, c = Math.cos(y), n = Math.sin(y); turn(scene, [[c, 0, n], [0, 1, 0], [-n, 0, c]]); }
    const tilt = a.tilt ?? (a.level ? 0 : pitchOf(scene)), h = (tilt * Math.PI) / 360, flat = doc.createNode('flat').setRotation([Math.sin(h), 0, 0, Math.cos(h)]);
    for (const n of scene.listChildren()) { scene.removeChild(n); flat.addChild(n); }
    scene.addChild(flat);
    for (const m of doc.getRoot().listMaterials()) if (!a.metal) m.setMetallicFactor(0); // 都不是金属的东西
    const b = getBounds(scene);
    const d = [0, 1, 2].map((i) => b.max[i] - b.min[i]);
    const s = a.span / (a.axis === 'height' ? d[1] : Math.max(d[0], d[2]));
    const c = [(b.min[0] + b.max[0]) / 2, b.min[1] + d[1] * (a.sink ?? 0), (b.min[2] + b.max[2]) / 2];
    const top = doc.createNode('fit').setScale([s, s, s]).setTranslation(c.map((x) => -x * s));
    for (const n of scene.listChildren()) {
      scene.removeChild(n);
      top.addChild(n);
    }
    scene.addChild(top);
    const fit = join(work, `${id}.fit.glb`);
    await io.write(fit, doc);
    const dir = join(root, 'apps/web/public/models/props');
    mkdirSync(dir, { recursive: true });
    const out = join(dir, `${id}.wxm`);
    const log = await run('pnpm', ['--filter', '@dream/assets-tool', 'exec', 'tsx', 'src/cli.ts', 'prop', `"${fit}"`, `"${out}"`, '--triangles', String(a.tris ?? 2600), '--max-texture', String(a.tex ?? 512), '--pbr', '--ktx2', '--name', id]);
    const g = getBounds(scene), r = (v) => v.map((x) => Math.round(x * 1000) / 1000);
    note(`props/${id}`, { tris: a.tris ?? 2600, min: r(g.min), max: r(g.max) });
    console.log(id, `转正 ${tilt.toFixed(0)}°`, r(g.max.map((x, i) => x - g.min[i])).join(' × '), `${(statSync(out).size / 1024).toFixed(0)} KB`, /error/i.test(log) ? log.slice(-400) : '');
  }));
} else throw new Error('用法见文件头：concept | model | import');
