#!/usr/bin/env python3
"""DSH 3D Engine Skill helper CLI. Python standard library only."""
from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path


def _candidate_paths(engine: str) -> list[str]:
    system = platform.system()
    if engine == "blender":
        if system == "Windows":
            return [
                r"C:\\Program Files\\Blender Foundation\\Blender 5.4\\blender.exe",
                r"C:\\Program Files\\Blender Foundation\\Blender 4.5\\blender.exe",
                r"C:\\Program Files\\Blender Foundation\\Blender 4.4\\blender.exe",
                r"C:\\Program Files\\Blender Foundation\\Blender 4.3\\blender.exe",
                r"C:\\Program Files\\Blender Foundation\\Blender\\blender.exe",
            ]
        if system == "Darwin":
            return ["/Applications/Blender.app/Contents/MacOS/Blender"]
        return ["/usr/bin/blender", "/usr/local/bin/blender"]
    if engine == "unreal":
        if system == "Windows":
            return [
                r"C:\\Program Files\\Epic Games\\UE_5.9\\Engine\\Binaries\\Win64\\UnrealEditor.exe",
                r"D:\\UnrealEngineBW\\Engine\\Binaries\\Win64\\UnrealEditor.exe",
            ]
        if system == "Darwin":
            return ["/Applications/Unreal Engine/UE_5.9/Engine/Binaries/Mac/UnrealEditor"]
        return [
            "/opt/UnrealEngineBW/Engine/Binaries/Linux/UnrealEditor",
            "/opt/UnrealEngine/Engine/Binaries/Linux/UnrealEditor",
        ]
    return []


def find_executable(explicit: str | None, env_name: str, names: tuple[str, ...], engine: str) -> str | None:
    candidates = [explicit, os.environ.get(env_name)]
    candidates.extend(shutil.which(name) for name in names)
    candidates.extend(_candidate_paths(engine))
    for item in candidates:
        if not item:
            continue
        p = Path(item).expanduser()
        if p.is_file():
            return str(p.resolve())
    return None


def doctor(args: argparse.Namespace) -> int:
    blender = find_executable(args.blender, "DSH3D_BLENDER", ("blender", "blenderda"), "blender")
    unreal = find_executable(args.unreal, "DSH3D_UNREAL_EDITOR", ("UnrealEditor", "UnrealEditor.exe"), "unreal")
    result = {
        "skill": "DSH-3D-Engine-Skill",
        "platform": platform.platform(),
        "python": sys.version.split()[0],
        "engines": {
            "blenderda_or_blender": {
                "found": bool(blender),
                "executable": blender,
                "control_ready": False,
                "note": "找到可执行文件；仍需验证 BlenderDA 专用接口与脚本执行权限。" if blender else "未检测到 BlenderDA/Blender。"
            },
            "unreal_engine": {
                "found": bool(unreal),
                "executable": unreal,
                "expected_version": "5.9.x",
                "control_ready": False,
                "note": "找到编辑器；仍需验证项目版本、Python 插件及自动化权限。" if unreal else "未检测到 Unreal Editor。"
            }
        },
        "ai_generation": {
            "configured": False,
            "note": "文本/图片转 3D 生成器尚未配置；不会伪报生成能力。"
        }
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if blender or unreal else 2


def plan(args: argparse.Namespace) -> int:
    task = args.task.strip()
    if not task:
        print("错误：--task 不能为空", file=sys.stderr)
        return 2
    low = task.lower()
    needs_model = any(k in low for k in ("模型", "建模", "人物", "角色", "model", "mesh"))
    needs_animation = any(k in low for k in ("动画", "动作", "绑定", "骨骼", "animation", "rig"))
    needs_game = any(k in low for k in ("游戏", "关卡", "场景", "unreal", "ue5", "game", "level"))
    steps = []
    if needs_model:
        steps += ["检查 BlenderDA/Blender 可用性", "创建基础网格并迭代细节", "检查拓扑、法线、UV 与材质"]
    if needs_animation:
        steps += ["检查骨骼层级与权重", "制作/导入动作并验证动画播放"]
    if needs_game:
        steps += ["检查 Unreal Engine 项目与目标 Content 路径", "导入资产并验证比例、材质、碰撞与运行"]
    if not steps:
        steps = ["澄清目标资产、输出格式和目标引擎", "检测可用引擎", "执行最小化验证并交付产物"]
    output = {
        "task": task,
        "suggested_route": "BlenderDA -> Unreal Engine" if needs_model and needs_game else ("BlenderDA" if needs_model or needs_animation else "需进一步识别"),
        "steps": steps,
        "safety": ["先确认项目路径", "不覆盖现有资产", "未执行的步骤标记为未验证"],
        "note": "这是任务计划，不代表已执行或已生成资产。"
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0


def run_blender_script(args: argparse.Namespace) -> int:
    blender = find_executable(args.blender, "DSH3D_BLENDER", ("blender", "blenderda"))
    script = Path(args.script).expanduser().resolve()
    if not blender:
        print("错误：未找到 BlenderDA/Blender。请使用 --blender 或设置 DSH3D_BLENDER。", file=sys.stderr)
        return 2
    if not script.is_file():
        print(f"错误：脚本不存在：{script}", file=sys.stderr)
        return 2
    command = [blender, "--background", "--python", str(script)]
    print("执行：", subprocess.list2cmdline(command) if os.name == "nt" else " ".join(command))
    return subprocess.run(command, check=False).returncode


def main() -> int:
    parser = argparse.ArgumentParser(description="大肥鱼 3D Engine Skill CLI")
    sub = parser.add_subparsers(dest="command", required=True)
    p_doctor = sub.add_parser("doctor", help="检测本地 3D 软件")
    p_doctor.add_argument("--blender")
    p_doctor.add_argument("--unreal")
    p_doctor.set_defaults(func=doctor)
    p_plan = sub.add_parser("plan", help="把自然语言任务拆解为工作流")
    p_plan.add_argument("--task", required=True)
    p_plan.set_defaults(func=plan)
    p_run = sub.add_parser("blender-script", help="通过后台模式执行 Blender Python 脚本")
    p_run.add_argument("--script", required=True)
    p_run.add_argument("--blender")
    p_run.set_defaults(func=run_blender_script)
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
