import { expect, it } from 'vitest';
import { queued } from './compile';

const dev = {} as GPUDevice, ask = (label: string): GPURenderPipelineDescriptor => ({ label }) as GPURenderPipelineDescriptor;

it('同时只编一条；编译进程断了重试；别的错往外抛，不挡后面的', async () => {
  let busy = 0, most = 0; const tries: Record<string, number> = {};
  const compile = queued(async (d) => {
    const n = (tries[d.label!] = (tries[d.label!] ?? 0) + 1);
    most = Math.max(most, ++busy); await new Promise((r) => setTimeout(r, 2)); busy--;
    if (d.label === '断' && n < 3) throw new Error('XPC_ERROR_CONNECTION_INTERRUPTED');
    if (d.label === '错' || d.label === '一直断') throw new Error(d.label === '错' ? '语法不对' : 'interrupted');
    return { label: d.label } as GPURenderPipeline;
  }, 1);
  const got = await Promise.allSettled(['甲', '断', '错', '一直断', '乙'].map((l) => compile.call(dev, ask(l))));
  expect(got.map((g) => g.status)).toEqual(['fulfilled', 'fulfilled', 'rejected', 'rejected', 'fulfilled']);
  expect(tries).toEqual({ 甲: 1, 断: 3, 错: 1, 一直断: 4, 乙: 1 });
  expect(most).toBe(1);
});
