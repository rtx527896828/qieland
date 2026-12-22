# 给在这个仓库里干活的人和代理

- 先读 `docs/设计.md`（园子是什么样）和 `docs/资产.md`（模型的规格）。
- 改完跑 `pnpm check`。改了项目的玩法跑 `node tools/shots/play.mjs <项目>`：自动玩一遍，报结束没有、得什么章、镜头有没有钻地。
- 改了画面要看图：`node tools/shots/tour.mjs <机位 …> [--hour 20]`、`node tools/shots/rides.mjs <项目 …>`、`node tools/shots/look.mjs 组/id`。结果在 `.cache/shots`。
- 改了布局或地形：`pnpm ground`，再 `node tools/shots/map.mjs map` 重画地图。
- 加了、改了摆着的模型：`pnpm solids` 重算走路的障碍，再 `node tools/shots/clip.mjs [--who eggplant_l]` 查有没有能走进模型里的地方、每个项目走不走得到。
- 改了会影响手机快慢的东西：接上安卓手机，`pnpm build` 后跑 `node tools/shots/phone.mjs`。
- 模型只从脚本来，不手改 `.wxm`。对称的、会动的、近看的用 Blender 建；只放着的摆件才用图生三维。
- `engine/` 是引擎，不在这个仓库里改。
- 机器地址、密钥、本机路径只放环境变量，不写进仓库。
