// 量一帧花多少：node tools/shots/perf.mjs [宽 高]   几个机位各跑 60 帧，报逻辑、提交、等显卡画完的毫秒数
import { openPage } from './remote.mjs';
const [w, h] = process.argv.slice(2).map(Number);
const { page, close } = await openPage('/?shot=1&ui=0', { width: w || 1920, height: h || 1080 });
const SPOTS = { 大门: [0, 178, 3.14], 大街: [0, 140, 3.14], 广场: [0, 76, 3.14], 城堡坡: [0, -20, 0], 甜品园: [60, 90, -2], 收成林: [-80, 50, 1.6] };
try {
  for (const hour of [16, 20]) for (const [n, [x, z, yaw]] of Object.entries(SPOTS)) {
    const r = await page.evaluate(`(async()=>{const g=window.__game,q=g.r.device??g.r.gpu?.device??g.r.ctx?.device;g.setHour(${hour});g.player.teleport(${x},${z},${yaw});for(let i=0;i<8;i++)await new Promise(requestAnimationFrame);const o=g.r.render.bind(g.r);let rt=0;g.r.render=(t)=>{const a=performance.now();o(t);rt+=performance.now()-a};let cpu=0,all=0;const N=40;for(let i=0;i<N;i++){const a=performance.now();g.frame(1/60);cpu+=performance.now()-a;if(q){await q.queue.onSubmittedWorkDone();}all+=performance.now()-a;}g.r.render=o;return{逻辑:+((cpu-rt)/N).toFixed(2),提交:+(rt/N).toFixed(2),连显卡:+(all/N).toFixed(2),显卡口:!!q,面:g.r.stats.triangles,批:g.r.stats.drawCalls}})()`);
    console.log(hour, n, JSON.stringify(r));
  }
} finally { await close(); }
process.exit(0);
