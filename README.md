# 茄子乐园

浏览器里的 3D 主题公园：一座海岛、八个大项目、三个游戏摊、一圈小火车，傍晚有巡游，入夜有烟花。用 Dream Engine（WebGPU）做的。

需要支持 WebGPU 的浏览器：新版 Chrome、Edge 或 Safari。

## 跑起来

```bash
git submodule update --init
pnpm install
pnpm dev        # 开发
pnpm check      # 类型检查和测试
pnpm build      # 打包到 apps/web/dist，模型在这一步压缩
```

## 目录

| 位置 | 内容 |
|---|---|
| `packages/park` | 布局、地形、轨道、过山车的运动、走路的碰撞。纯逻辑，不碰画面，有测试 |
| `packages/game` | 场景、主角、客人、各个项目、巡游和烟花 |
| `apps/web` | 网页外壳、界面、输入 |
| `tools/blender` | 建筑、设施、角色的建模脚本：`pnpm model <脚本.py> [id …]` |
| `tools/props` | 摆件：ComfyUI 出图，再图生三维 |
| `tools/audio` | 背景音乐 |
| `tools/shots` | 截图、自动试玩、量性能、画地图 |
| `docs` | [设计](docs/设计.md)、[资产规格](docs/资产.md) |

## 操作

WASD 走路，Shift 跑，空格跳，拖动转镜头，滚轮拉远近，E 坐上去和动手，V 换镜头，M 打开园区册。手机上左边推杆、右边两个按钮。
