# DSH-3D-Engine-Skill

**大肥鱼 3D 游戏引擎 Skill**：以 AI 任务编排为核心，连接 BlenderDA 与 UnrealEngineBW（UE 5.9），覆盖从 3D 资产制作到游戏场景集成的工作流。

## 引擎分工

| 组件 | 职责 |
|---|---|
| BlenderDA | 3D 建模、雕刻、拓扑、UV、材质贴图、骨骼与动画 |
| UnrealEngineBW | Unreal Engine 5.9 底层引擎，实时渲染、关卡、游戏运行与集成 |
| 本 Skill | 自然语言任务拆解、自动检测引擎、工作流编排、质量检查与交付 |

两个引擎仓库保持独立。本项目不复制或重新分发 Unreal Engine / BlenderDA 源码。

## 已实现基础

- [x] Skill 入口与工作流规则
- [x] 本地引擎环境检测 CLI
- [x] Blender Python 自动化示例
- [x] Unreal Python 导入示例
- [x] 适配器与安全边界文档
- [x] 检查 BlenderDA 源码仓库并记录版本元数据

## 待完成 / 待实机验证

- [ ] BlenderDA Windows 可执行程序检测与真实脚本运行测试
- [ ] BlenderDA 专用 API/IPC 适配器（当前源码检查未发现可直接确认的专用控制协议）
- [ ] UE 项目自动导入与资产验收的端到端测试
- [ ] 文本/图片转 3D 模型适配器（需选择并配置实际模型）
- [ ] 人物高精度建模、自动拓扑、自动绑定与动作生成模型集成

勾选表示仓库中已有基础实现/示例，不代表已在用户电脑上通过实机测试。

## 版本与仓库事实

- `UnrealEngineBW` 的 `Engine/Build/Build.version` 标记为 Unreal Engine **5.9.0**。
- `blenderDA` 当前 `main` 分支的 `BKE_blender_version.h` 标记为 Blender **5.4.0 alpha** 源码元数据；这不等于已构建或安装对应程序。
- BlenderDA 是完整 Blender 源码树。适配器先使用 Blender Python API，专用控制接口需要实机确认。

## 快速开始

要求：Python 3.10+。本 CLI 当前只依赖 Python 标准库。

```bash
python tools/dsh3d.py doctor
python tools/dsh3d.py plan --task "创建一把带 PBR 材质的科幻风格长剑"
```

Windows PowerShell：
```powershell
py -3 tools/dsh3d.py doctor
```

## 接收大肥鱼视觉参考包

启动本机参考接收服务（默认仅监听 `127.0.0.1:8765`）：

```powershell
py -3 tools/reference_receiver.py --host 127.0.0.1 --port 8765
```

可设置 `DSH3D_REFERENCE_TOKEN` 启用 Bearer Token。视觉 Skill 将参考包 POST 到 `/references`；服务验证结构并将任务写入 `.dsh3d/reference-jobs/`。接口契约与限制见 [VISION_REFERENCE_INGEST.md](docs/VISION_REFERENCE_INGEST.md)。**当前已具备参考包接收、持久化排队和 BlenderDA 程序化初始 Blockout Worker**。Worker 可读取视觉摘要与几何备注，生成基础形体并保存 .blend，尝试导出 .glb。它不是图像到 3D 的真实重建，模型对照优化、媒体回读和高精度精修仍待开发。运行方法见 [BLENDERDA_WORKER.md](docs/BLENDERDA_WORKER.md)。

## 自动检测

可通过命令行显式指定软件路径：

```powershell
py -3 tools/dsh3d.py doctor --blender "D:\\BlenderDA\\blender.exe" --unreal "D:\\UnrealEngineBW\\Engine\\Binaries\\Win64\\UnrealEditor.exe"
```

环境变量：
- `DSH3D_BLENDER`：BlenderDA/Blender 可执行文件
- `DSH3D_UNREAL_EDITOR`：Unreal Editor 可执行文件

## 目录结构

```text
.
├── SKILL.md
├── README.md
├── LICENSES.md
├── tools/
│   ├── dsh3d.py
│   ├── reference_receiver.py
│   └── blenderda_worker.py
├── engines/
│   ├── blenderda/README.md
│   └── unreal-engine/README.md
├── workflows/
│   ├── blender/create_primitive_scene.py
│   └── unreal/import_assets.py
├── docs/
│   ├── ADAPTERS.md
│   ├── ROADMAP.md
│   └── VALIDATION.md
└── tests/
    └── test_cli.py
```

## 重要说明

1. 软件检测成功 ≠ 软件已获得控制权限。自动化仍需本机进程权限、脚本接口或 MCP/IPC 桥接。
2. 图片转 3D、文字转 3D、高精度人物生成等能力需要另行配置模型/服务。
3. Unreal Engine 与 Blender/BlenderDA 的许可必须分别遵守；参见 [LICENSES.md](LICENSES.md)。
4. 当前示例工作流不应直接用于覆盖生产项目。请先在副本/测试项目验证。

## 状态

当前为第一阶段开发版：已提交 Skill 入口、CLI、基础工作流示例和适配器规范。完整桌面控制、真实 AI 生成模型和 UE 端到端验收仍需在目标 Windows 环境验证。
