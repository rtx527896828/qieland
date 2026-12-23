import { defineConfig } from 'vitest/config';
// 只跑自己的；引擎的测试在引擎仓库里跑
export default defineConfig({ test: { include: ['packages/**/*.test.ts', 'apps/**/*.test.ts'], exclude: ['engine/**', '**/node_modules/**'] } });
