#!/usr/bin/env python3
"""Consume DSH vision reference jobs and build first-pass BlenderDA blockouts."""
from __future__ import annotations
import argparse, json, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable
try:
    from .dsh3d import find_executable
except ImportError:
    from dsh3d import find_executable

DEFAULT_QUEUE = Path(".dsh3d/reference-jobs")
DEFAULT_OUTPUT = Path("Generated/vision-blockouts")
SCRIPT = Path(__file__).resolve().parents[1] / "workflows" / "blender" / "build_reference_blockout.py"

def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()

def atomic_json(path: Path, payload: dict) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(path)

class BlenderDAWorker:
    def __init__(self, queue_dir: Path = DEFAULT_QUEUE, output_dir: Path = DEFAULT_OUTPUT,
                 blender: str | None = None, run_process: Callable[[list[str]], int] | None = None):
        self.queue_dir = queue_dir.resolve()
        self.output_dir = output_dir.resolve()
        self.blender = blender or find_executable(None, "DSH3D_BLENDER", ("blender", "blenderda"), "blender")
        self.run_process = run_process or self._run_process
        self.queue_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _run_process(command: list[str]) -> int:
        return subprocess.run(command, check=False).returncode

    def _claim(self, queued_path: Path) -> Path | None:
        processing = queued_path.with_name(queued_path.stem + ".processing.json")
        try:
            queued_path.replace(processing)
            return processing
        except (FileNotFoundError, OSError):
            return None

    def process_one(self) -> dict | None:
        if not self.blender:
            raise RuntimeError("BLENDER_NOT_FOUND: set DSH3D_BLENDER or pass --blender")
        for queued_path in sorted(self.queue_dir.glob("*.json")):
            if queued_path.name.endswith(".processing.json") or queued_path.name.endswith(".result.json"):
                continue
            claimed = self._claim(queued_path)
            if claimed is None:
                continue
            task_id = claimed.name.removesuffix(".processing.json")
            result_path = self.queue_dir / f"{task_id}.result.json"
            try:
                job = json.loads(claimed.read_text(encoding="utf-8"))
                if not isinstance(job.get("reference"), dict):
                    raise ValueError("JOB_REFERENCE_MISSING")
                job["status"] = "processing"
                job["startedAt"] = utc_now()
                atomic_json(claimed, job)
                command = [self.blender, "--background", "--python", str(SCRIPT), "--",
                           "--job", str(claimed), "--output-dir", str(self.output_dir)]
                return_code = self.run_process(command)
                if return_code != 0:
                    raise RuntimeError(f"BLENDER_EXIT_CODE:{return_code}")
                manifest = self.output_dir / f"dsh3d-{task_id}.manifest.json"
                if not manifest.is_file():
                    raise RuntimeError("BLENDER_MANIFEST_MISSING")
                artifact = json.loads(manifest.read_text(encoding="utf-8"))
                job.update({"status": "completed", "completedAt": utc_now(), "artifact": artifact})
                atomic_json(result_path, job)
                claimed.unlink(missing_ok=True)
                return {"taskId": task_id, "status": "completed", "resultPath": str(result_path), "artifact": artifact}
            except Exception as exc:
                failure = {"taskId": task_id, "status": "failed", "failedAt": utc_now(), "error": str(exc)[:2000]}
                atomic_json(result_path, failure)
                claimed.unlink(missing_ok=True)
                return failure
        return None

    def run(self, once: bool = False, poll_seconds: float = 2.0) -> int:
        if not self.blender:
            print("ERROR: BlenderDA/Blender not found. Set DSH3D_BLENDER or pass --blender.", file=sys.stderr)
            return 2
        while True:
            result = self.process_one()
            if result:
                print(json.dumps(result, ensure_ascii=False))
            elif once:
                print(json.dumps({"status": "idle", "message": "No queued jobs."}, ensure_ascii=False))
                return 0
            if once:
                return 0
            time.sleep(max(0.25, poll_seconds))

def main() -> int:
    parser = argparse.ArgumentParser(description="Process DSH vision-reference jobs with BlenderDA.")
    parser.add_argument("--queue", default=str(DEFAULT_QUEUE))
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT))
    parser.add_argument("--blender", help="Path to BlenderDA/Blender executable")
    parser.add_argument("--once", action="store_true", help="Process at most one queued job and exit")
    parser.add_argument("--poll-seconds", type=float, default=2.0)
    args = parser.parse_args()
    worker = BlenderDAWorker(Path(args.queue), Path(args.output), args.blender)
    return worker.run(once=args.once, poll_seconds=args.poll_seconds)

if __name__ == "__main__":
    raise SystemExit(main())
