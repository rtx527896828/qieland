// 园子里的五首曲子：素材机上的 ComfyUI（ACE-Step）出，纯器乐，循环播放时由游戏淡入淡出。环境变量 COMFYUI_URL 指向 ComfyUI。
//   node tools/audio/music.mjs [day night parade coaster carousel] [--seed 11]   → apps/web/public/audio/<名字>.mp3
import { resolve } from 'node:path';
import { copyFileSync, mkdirSync } from 'node:fs';
import { createClient, createComfy } from '../../engine/tools/comfy/index.mjs';
const root = resolve(import.meta.dirname, '..', '..'), a = process.argv.slice(2), seed = a.includes('--seed') ? Number(a[a.indexOf('--seed') + 1]) : 11;
const SONGS = {
  day: { bpm: 104, keyscale: 'F major', seconds: 120, tags: 'gentle storybook theme park background music, pizzicato strings, clarinet melody, accordion, glockenspiel, light brushed drums, upright bass, warm, playful, sunny afternoon, instrumental, no vocals' },
  night: { bpm: 76, keyscale: 'D major', seconds: 120, tags: 'dreamy evening fairytale music, celesta, harp arpeggios, soft strings, solo oboe, slow waltz, starry night, tender, magical, instrumental, no vocals' },
  parade: { bpm: 124, keyscale: 'Bb major', seconds: 90, tags: 'cheerful theme park parade march, brass band, piccolo, snare drum, tuba, glockenspiel, crash cymbals, festive, triumphant, catchy melody, instrumental, no vocals' },
  coaster: { bpm: 152, keyscale: 'D minor', seconds: 80, tags: 'fast adventurous orchestral chase music, galloping strings, french horns, timpani, tambourine, playful runaway mine train, exciting, instrumental, no vocals' },
  carousel: { bpm: 168, timesignature: 3, keyscale: 'C major', seconds: 80, tags: 'vintage carousel waltz, fairground band organ, calliope, glockenspiel, triangle, whirling, nostalgic, joyful, 3/4 waltz, instrumental, no vocals' },
};
const names = a.filter((n) => n in SONGS), client = createClient(), run = client.run.bind(client);
client.run = (g, o) => run(g, { ...o, timeoutMs: 3 * 3600e3 }); // 前面排着别的活时要等很久
const comfy = createComfy({ client }), work = resolve(root, '.cache/audio'), to = resolve(root, 'apps/web/public/audio');
mkdirSync(work, { recursive: true }); mkdirSync(to, { recursive: true });
await Promise.all((names.length ? names : Object.keys(SONGS)).map(async (n) => {
  await comfy.textToMusic({ preset: 'ace-step-1.5-xl-turbo@1', lyrics: '[Instrumental]', ...SONGS[n], seed, format: 'mp3', out: resolve(work, `${n}.mp3`) });
  copyFileSync(resolve(work, `${n}.mp3`), resolve(to, `${n}.mp3`));
  console.log('好了', n);
}));
