// 存档：集章、帽子、找到的金茄子、最好成绩。放在浏览器里，存不了就每次从头。
export interface SaveData { medals: Record<string, 0 | 1 | 2 | 3>; hats: string[]; hat: string | null; gold: number[]; seen: boolean; /** 现在是哪只茄子 */ who: string }
const KEY = 'qieland-v2', fresh = (): SaveData => ({ medals: {}, hats: ['hat_straw'], hat: null, gold: [], seen: false, who: 'eggplant' });
export function loadSave(): SaveData { try { return { ...fresh(), ...(JSON.parse(localStorage.getItem(KEY) ?? '{}') as Partial<SaveData>) }; } catch { return fresh(); } }
export function store(s: SaveData): void { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch { /* 无痕模式 */ } }
/** 可以集的章 */
export const STAMPS: readonly [id: string, name: string, icon: string][] = [
  ['coaster', '水晶矿山飞车', '🎢'], ['ferris', '海风摩天轮', '🎡'], ['carousel', '绒绒旋转木马', '🎠'], ['teacups', '疯狂下午茶', '🫖'], ['bumper', '皇冠碰碰车', '👑'], ['beanstalk', '魔豆跳楼塔', '🌱'], ['ship', '茄子海盗船', '🏴‍☠️'], ['train', '环岛小火车', '🚂'], ['flume', '椒火山漂流', '🌋'], ['kart', '糖霜卡丁车', '🏎️'], ['glide', '蒲公英滑翔', '🪁'], ['manor', '洋葱公馆', '🧅'], ['comet', '豌豆号星际弹射', '🫛'], ['ring', '套圈摊', '⭕'], ['whack', '打萝卜', '🔨'], ['claw', '抓娃娃', '🧸'], ['gold', '金茄子', '🍆'],
];
