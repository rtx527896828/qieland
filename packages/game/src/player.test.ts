import { describe, expect, it } from 'vitest';
import { heading } from './player';

describe('走路的方向', () => {
  // 镜头在人的 +z 一侧（camYaw = 0）：画面的前 = −z，右 = +x
  const go = (mx: number, mz: number): [number, number] => { const a = heading(0, mx, mz); return [Math.round(Math.sin(a) * 100) / 100 + 0, Math.round(Math.cos(a) * 100) / 100 + 0]; };
  it('W 走远、S 走近、D 往右、A 往左', () => { expect(go(0, 1)).toEqual([0, -1]); expect(go(0, -1)).toEqual([0, 1]); expect(go(1, 0)).toEqual([1, 0]); expect(go(-1, 0)).toEqual([-1, 0]); });
});
