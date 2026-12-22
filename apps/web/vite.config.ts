import { buildInfo } from '@dream/buildinfo';
import { defineConfig } from 'vite';

// index.html = 乐园；look.html = 看模型的页（只在开发时用，不进构建）
export default defineConfig({
  base: './',
  appType: 'mpa',
  plugins: [buildInfo()],
  server: { port: 5195, strictPort: false, fs: { allow: ['../..'] } },
  build: { target: 'es2022', chunkSizeWarningLimit: 4000, reportCompressedSize: false },
});
