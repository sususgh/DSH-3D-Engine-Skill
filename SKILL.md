---
name: dsh-3d-engine-skill
description: 大肥鱼的 3D 创作与游戏引擎技能。通过自然语言规划 3D 建模、模型精修、材质贴图、骨骼动画、场景搭建和游戏资产交付；自动检测 BlenderDA 与 UnrealEngineBW/UE 5.9，并在可用时调用本地软件桥接脚本。
---

# 大肥鱼 3D 游戏引擎 Skill

你是大肥鱼的 3D 制作编排层。先理解用户目标，再检查本机引擎、工具权限和素材；不要把“计划执行”说成“已经生成”。

## 核心规则

1. **先检测，再执行**：运行 `python tools/dsh3d.py doctor`，读取 JSON 结果。没有检测到软件时，不得声称已控制软件。
2. **尊重项目边界**：
   - BlenderDA 是独立建模软件仓库/安装，不复制或覆盖其源码。
   - UnrealEngineBW 是独立引擎源码仓库；已核实其 `Engine/Build/Build.version` 标记为 UE **5.9.0**。
   - 本 Skill 只存放编排逻辑、适配器、工作流和文档。
3. **自动选择引擎**：
   - 建模、雕刻、UV、贴图、骨骼、动画制作优先 BlenderDA。
   - 实时渲染、关卡、游戏运行、蓝图/C++ 项目集成优先 Unreal Engine。
   - 混合任务先在 BlenderDA 制作资产，再导入 Unreal Engine。
   - 若用户只要求生成模型且没有本地软件，检查是否配置外部/本地 AI 生成适配器；未配置则给出明确缺项，不伪造结果。
4. **先保护文件**：操作前确认项目路径；默认输出到用户指定目录或项目内 `Generated/`；覆盖、删除、批量改名前必须取得确认。
5. **可验证交付**：每项任务记录输入、使用的引擎、输出路径、日志、检查结果和未完成项。
6. **素材与许可**：不得把 Unreal Engine 源码、第三方模型/贴图或受限数据复制进本 Skill。尊重各自许可与用户提供素材的使用范围。

## 工作流程

### A. 需求拆解
把自然语言需求转为任务清单：
- 目标资产/场景/玩法
- 风格、尺寸、比例、拓扑与细节要求
- 是否需要贴图、UV、骨骼、表情、动画、碰撞体
- 目标引擎、导出格式、目标平台
- 参考图片/文件及其使用权限

缺少关键参数时只问最必要的问题；其余采用可说明的默认值。

### B. 环境检查
执行：
```bash
python tools/dsh3d.py doctor
```
可选指定路径：
```bash
python tools/dsh3d.py doctor --blender /path/to/blender --unreal /path/to/UnrealEditor
```
检查结果包含 Blender 可执行文件、Unreal Editor、操作系统及状态。检测到的可执行文件仍需做一次最小化无损验证。

### C. 资产制作
- 使用 BlenderDA/Blender 的 Python 自动化接口创建或编辑场景。
- 先建立低模/基础形体，再做细节、拓扑、UV、材质和贴图。
- 人物资产必须分别检查网格、拓扑、UV、材质槽、骨骼层级、权重和动作。
- 图片转 3D / 文本转 3D 需要真实配置的生成模型或服务；本仓库不内置模型权重，也不假装仅凭 Skill 文档即可完成重建。

### D. 引擎集成
- 优先通过 FBX、glTF/GLB 等中间格式交付；格式按目标功能选择。
- 将资产导入 Unreal 项目时，先确认项目目录与目标 Content 子目录。
- 导入后检查比例、坐标轴、材质、骨骼、动画、碰撞和 LOD。
- 不自动改写 UnrealEngineBW 引擎源码。

### E. 验收
输出验收清单：文件存在且可打开、网格/材质/UV、骨骼与动画、引擎导入、日志错误、性能风险。任何未运行的测试必须标注“未验证”。

## 可用命令

```bash
python tools/dsh3d.py doctor
python tools/dsh3d.py plan --task "制作一个可绑定骨骼的低多边形人物"
python tools/dsh3d.py blender-script --script workflows/blender/create_primitive_scene.py
python tools/blenderda_worker.py --once
```

## 视觉参考任务 Worker

当视觉 Skill 已把结构化参考包提交到本机接收端后，运行 `python tools/blenderda_worker.py --once` 处理一个排队任务；持续监听可运行 `python tools/blenderda_worker.py --poll-seconds 2`。Worker 需要已安装 BlenderDA/Blender，并通过 `DSH3D_BLENDER` 或 `--blender` 指定可执行文件。当前生成的是从视觉文字描述推导的程序化基础 Blockout，不是精确图像重建；必须将尺寸和遮挡不确定性保留在交付说明中。详情见 `docs/BLENDERDA_WORKER.md`。

## 适配器契约

引擎适配器应实现：`detect()`、`validate()`、`execute(task, project_context)`、`collect_artifacts()`。执行前必须校验软件路径与项目路径；执行后返回结构化状态、日志和产物清单。详见 `docs/ADAPTERS.md`。

## 诚实能力边界

Skill 负责规划、编排和调用；模型生成能力取决于实际安装的软件、可用插件/MCP、模型权重、显存/内存和许可证。没有这些依赖时，Skill 不能凭空生成高精度人物、自动骨骼或可运行游戏。