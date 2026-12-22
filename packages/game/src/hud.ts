// 界面要会的事。真正的 DOM 在 apps/web/src/ui.ts；测试和截图里用 quiet()。
export interface Hud {
  /** 脚边的提示按钮（null = 收起） */
  prompt(text: string | null): void;
  /** 进了哪个区、上了什么设施：大字，过一会儿自己收 */
  title(name: string, sub?: string): void;
  tip(text: string, seconds?: number): void;
  /** 冒一下的字：接住了、差一点 */
  pop(text: string, good?: boolean): void;
  /** 一条量：0..1；zone = 要停在哪一段；null = 收起 */
  meter(label: string | null, v?: number, zone?: readonly [number, number]): void;
  /** 角上的计分牌 */
  score(text: string | null): void;
  /** 取景框（拍照） */
  frame(on: boolean, label?: string): void;
  flash(): void;
  result(o: { ride: string; name: string; medal: 0 | 1 | 2 | 3; lines: string[]; best?: string }): void;
  photo(url: string, caption: string): void;
  riding(help: string | null, views?: boolean): void;
}
const no = (): void => {};
export const quiet = (): Hud => ({ prompt: no, title: no, tip: no, pop: no, meter: no, score: no, frame: no, flash: no, result: no, photo: no, riding: no });
