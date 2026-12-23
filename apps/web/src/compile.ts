// 苹果手机和平板：着色器排队一条条编。系统的编译进程很小，几个大着色器一起来会把它挤崩（报 XPC_ERROR_CONNECTION_INTERRUPTED），
// 那几条管线就没了，地面、房子画不出来。2026-12-23 在 iPad Air 4 上：一起编要十二秒还失败四条，排队每条两三秒、全编好。
type Compile = (this: GPUDevice, d: GPURenderPipelineDescriptor) => Promise<GPURenderPipeline>;

/** 包一层：同时只编一条；编译进程断了就歇一下重试，最多三次。别的错照样往外抛 */
export function queued(compile: Compile, pause = 300): Compile {
  let last: Promise<unknown> = Promise.resolve();
  return function (d) {
    const run = async (): Promise<GPURenderPipeline> => {
      for (let k = 1; ; k++) {
        try { return await compile.call(this, d); } catch (e) {
          if (k > 3 || !/interrupted/i.test(String((e as Error)?.message ?? e))) throw e;
          await new Promise((r) => setTimeout(r, pause * k));
        }
      }
    };
    const mine = last.then(run);
    last = mine.catch(() => {});
    return mine;
  };
}
