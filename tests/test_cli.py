import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "tools" / "dsh3d.py"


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

    def test_plan_has_safety_rules(self):
        result = self.run_cli("plan", "--task", "制作人物模型并导入游戏场景")
        payload = json.loads(result.stdout)
        self.assertIn("BlenderDA", payload["suggested_route"])
        self.assertTrue(payload["safety"])


if __name__ == "__main__":
    unittest.main()
