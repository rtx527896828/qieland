// 接上安卓手机量性能：先 pnpm build，手机开 USB 调试，再 node tools/shots/phone.mjs ['hour=15'] [--isles]。--isles = 量外圈四块地和那儿的五个项目，不加 = 量主岛。
// 在手机的 Chrome 里开自己的一个标签页，沿固定路线跑一圈、坐几个项目，报帧率、帧间隔（中位/95%/最长）、处理器和显卡时间；用完关掉。手机发烫时会偏慢，凉一凉再量。
import { execFileSync } from 'node:child_process';
import { writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { preview, createServer } from 'vite'; import { configLoaderOf } from '../../engine/tools/shot/root.mjs';
const adb = (...a) => execFileSync('adb', a, { encoding: 'utf8' });
const app = resolve(import.meta.dirname, '..', '..', 'apps', 'web');
async function phone(query, { wait = 60000, dist = true } = {}) {
  const server = dist ? await preview({ root: app, logLevel: 'error', preview: { port: 0, host: '127.0.0.1' }, ...configLoaderOf(app) }) : await createServer({ root: app, logLevel: 'error', server: { port: 0, host: '127.0.0.1', hmr: false, watch: null }, ...configLoaderOf(app) });
  if (!dist) await server.listen();
  const port = server.httpServer.address().port; adb('reverse', `tcp:${port}`, `tcp:${port}`); adb('forward', 'tcp:9339', 'localabstract:chrome_devtools_remote');
  const mark = `ph=${Date.now()}`;
  adb('shell', `am start -a android.intent.action.VIEW -d 'http://localhost:${port}/build.json?${mark}' -n com.android.chrome/com.google.android.apps.chrome.Main`);
  let t = null; for (let k = 0; k < 30 && !t; k++) { await new Promise((r) => setTimeout(r, 500)); try { t = (await (await fetch('http://127.0.0.1:9339/json/list')).json()).find((q) => q.url.includes(mark)); } catch {} }
  if (!t) { await server.close(); throw new Error('手机上没打开页面'); }
  const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise((ok, no) => { ws.onopen = ok; ws.onerror = no; });
  let id = 0; const wait4 = new Map(), logs = [];
  ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id) { const [ok, no] = wait4.get(m.id); wait4.delete(m.id); m.error ? no(new Error(JSON.stringify(m.error))) : ok(m.result); } else if (m.method === 'Runtime.exceptionThrown') logs.push('EXC ' + (m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text).slice(0, 300)); else if (m.method === 'Runtime.consoleAPICalled' && /error|warn/.test(m.params.type)) logs.push(m.params.type + ' ' + m.params.args.map((a) => a.value ?? a.description).join(' ').slice(0, 300)); };
  const send = (method, params = {}) => new Promise((ok, no) => { wait4.set(++id, [ok, no]); ws.send(JSON.stringify({ id, method, params })); });
  const ev = async (s) => { const r = await send('Runtime.evaluate', { expression: s, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description ?? r.exceptionDetails.text); return r.result.value; };
  const close = async () => { try { await fetch(`http://127.0.0.1:9339/json/close/${t.id}`); } catch {} ws.close(); try { adb('forward', '--remove', 'tcp:9339'); adb('reverse', '--remove', `tcp:${port}`); } catch {} await server.close(); };
  try {
    await send('Runtime.enable'); await send('Page.enable'); const t0 = Date.now(); await send('Page.navigate', { url: `http://localhost:${port}/?${query}` });
    for (;;) { await new Promise((r) => setTimeout(r, 500)); const s = await ev('window.__error?"E"+window.__error:window.__ready?"ok":""').catch(() => ''); if (s === 'ok') break; if (s) throw new Error(s); if (Date.now() - t0 > wait) throw new Error('等不到 ready；' + logs.join('\n')); }
    return { send, ev, close, logs, load: Date.now() - t0, shot: async (f) => writeFileSync(f, Buffer.from((await send('Page.captureScreenshot', { format: 'jpeg', quality: 80 })).data, 'base64')) };
  } catch (e) { await close(); throw e; }
}

const args = process.argv.slice(2), isles = args.includes('--isles'), p = await phone(args.find((a) => !a.startsWith('--')) ?? 'hour=15');
try {
  await new Promise((r) => setTimeout(r, 1500));
  const r = await p.ev(`(async()=>{const g=window.__game,out=[];const I={mx:0,mz:0,run:false,jump:false,act:false,view:false,hold:false,up:false,lookX:0,lookY:0,zoom:0,px:0,py:0,click:false,touch:false};
   const f=g.frame.bind(g);let cpu=[];g.frame=(d)=>{const a=performance.now();f(d);cpu.push(performance.now()-a);};const raf=()=>new Promise(requestAnimationFrame);
   const rep=(n,iv)=>{const s=[...iv].sort((a,b)=>a-b),c=[...cpu].sort((a,b)=>a-b),q=(a,k)=>a[Math.min(a.length-1,Math.floor(a.length*k))].toFixed(1);out.push(n+' '+(iv.length*1000/iv.reduce((a,b)=>a+b,0)).toFixed(0)+'帧 间隔'+q(s,.5)+'/'+q(s,.95)+'/最长'+q(s,1)+' 超33的'+s.filter(v=>v>33).length+' 处理器'+q(c,.5)+'/'+q(c,.95)+' 显卡'+g.r.stats.gpuMs.toFixed(1)+' 画'+g.r.stats.drawCalls+'次 '+(g.r.stats.triangles/1000|0)+'k三角');};
   const legs=${isles}?[['椒火岛',-190,88,-224,104],['蒲公英崖',-140,140,-160,146],['糖霜赛道',150,118,160,140],['月光湾',0,-160,-10,-200]]:[['大街',0,172,0,100],['广场到桥',0,100,0,34],['上城堡坡',0,34,0,-30],['收成林',-70,60,-110,52],['甜品园',50,88,90,96],['栈桥',180,52,226,52]];
   for(const [n,x,z,tx,tz] of legs){if(Math.hypot(g.player.p[0]-x,g.player.p[2]-z)>8){g.player.teleport(x,z,Math.atan2(tx-x,tz-z));for(let i=0;i<70;i++)await raf();}
     const iv=[];cpu=[];let l=performance.now();const t0=l;while(performance.now()-t0<9000){const p=g.player.p;if(Math.hypot(tx-p[0],tz-p[2])<2)break;g.player.camYaw=Math.atan2(tx-p[0],tz-p[2])+Math.PI;window.__input={...I,mz:1,run:true};await raf();const k=performance.now();iv.push(k-l);l=k;}rep(n,iv);}
   window.__input={...I};
   for(const id of ${isles}?['flume','kart','glide','manor','comet']:['coaster','ferris','carousel','bumper']){g.board(id);for(let i=0;i<60;i++)await raf();const iv=[];cpu=[];let l=performance.now();const t0=l;while(performance.now()-t0<4500){window.__input={...I,mz:1};await raf();const k=performance.now();iv.push(k-l);l=k;}rep('坐 '+id+(g.riding?'':'(没坐上)'),iv);g.leave();}
   window.__input=null;return out.join('\\n');})()`);
  console.log('加载', p.load); console.log(r); console.log(p.logs.slice(0, 5).join('\n'));
} finally { await p.close(); } process.exit(0);
