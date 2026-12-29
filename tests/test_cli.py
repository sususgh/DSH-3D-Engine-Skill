import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "tools" / "dsh3d.py"
SPEC = importlib.util.spec_from_file_location("dsh3d", CLI)
DSH3D = importlib.util.module_from_spec(SPEC)
sys.modules["dsh3d"] = DSH3D
SPEC.loader.exec_module(DSH3D)


class CliSmokeTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(CLI), *args],
            text=True,
            capture_output=True,
            check=False,
        )

    def test_doctor_emits_json(self):
        result = self.run_cli("doctor", "--blender", "missing-blender", "--unreal", "missing-unreal")
        payload = json.loads(result.stdout)
        self.assertEqual(payload["skill"], "DSH-3D-Engine-Skill")
        self.assertIn("engines", payload)
        self.assertFalse(payload["ai_generation"]["configured"])

    def test_plan_has_safety_rules(self):
        result = self.run_cli("plan", "--task", "制作人物模型并导入游戏场景")
        payload = json.loads(result.stdout)
        self.assertEqual(payload["suggested_route"], "BlenderDA -> Unreal Engine")
        self.assertTrue(payload["safety"])
        self.assertIn("不代表已执行", payload["note"])

    def test_engine_candidate_paths_are_separated(self):
        with patch("dsh3d.platform.system", return_value="Windows"):
            blender_paths = DSH3D._candidate_paths("blender")
            unreal_paths = DSH3D._candidate_paths("unreal")
        self.assertTrue(blender_paths)
        self.assertTrue(unreal_paths)
        self.assertTrue(all("blender" in p.lower() for p in blender_paths))
        self.assertTrue(all("unrealeditor" in p.lower() for p in unreal_paths))

    def test_missing_blender_script_fails_safely(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            fake_blender = Path(temp_dir) / ("blender.exe" if os.name == "nt" else "blender")
            fake_blender.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            fake_blender.chmod(0o755)
            result = self.run_cli(
                "blender-script",
                "--script",
                str(Path(temp_dir) / "not-created.py"),
                "--blender",
                str(fake_blender),
            )
        self.assertEqual(result.returncode, 2)
        self.assertIn("脚本不存在", result.stderr)


if __name__ == "__main__":
    unittest.main()
