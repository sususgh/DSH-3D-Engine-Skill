import json
import tempfile
import unittest
from pathlib import Path
from tools.blenderda_worker import BlenderDAWorker

def make_job(task_id):
    return {
        "taskId": task_id, "status": "queued",
        "reference": {
            "sourceRequestId": "vision-test", "sourceAttachmentIds": ["attachment-1"],
            "sourceMediaKind": "image", "frameTimestampsSeconds": [],
            "visualSummary": "A stylized character with a large rounded head and short limbs.",
            "observedFeatures": ["character", "large head", "short limbs"],
            "materialAndColorNotes": ["blue fabric"],
            "geometryNotes": ["rounded head", "large body proportions"],
            "scaleAndCameraUncertainties": ["real-world dimensions unknown"],
            "recommendedViews": ["front", "side"],
            "measurementWarning": "Estimated proportions are not measurements."
        }
    }

class BlenderDAWorkerTests(unittest.TestCase):
    def test_worker_claims_job_and_records_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            queue, output = root / "queue", root / "output"
            queue.mkdir()
            task_id = "a" * 32
            (queue / (task_id + ".json")).write_text(json.dumps(make_job(task_id)), encoding="utf-8")
            def fake_blender(command):
                out_dir = Path(command[command.index("--output-dir") + 1])
                out_dir.mkdir(parents=True, exist_ok=True)
                manifest = {"taskId": task_id, "status": "completed",
                            "blendPath": str(out_dir / "scene.blend"), "objectCount": 6}
                (out_dir / ("dsh3d-" + task_id + ".manifest.json")).write_text(
                    json.dumps(manifest), encoding="utf-8")
                return 0
            worker = BlenderDAWorker(queue, output, blender="fake-blender", run_process=fake_blender)
            result = worker.process_one()
            self.assertEqual(result["status"], "completed")
            self.assertTrue((queue / (task_id + ".result.json")).is_file())
            self.assertFalse((queue / (task_id + ".json")).exists())
            saved = json.loads((queue / (task_id + ".result.json")).read_text(encoding="utf-8"))
            self.assertEqual(saved["artifact"]["objectCount"], 6)

    def test_worker_records_blender_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            queue = root / "queue"
            queue.mkdir()
            task_id = "b" * 32
            (queue / (task_id + ".json")).write_text(json.dumps(make_job(task_id)), encoding="utf-8")
            worker = BlenderDAWorker(queue, root / "output", blender="fake-blender",
                                     run_process=lambda _command: 17)
            result = worker.process_one()
            self.assertEqual(result["status"], "failed")
            self.assertIn("BLENDER_EXIT_CODE:17", result["error"])
            self.assertTrue((queue / (task_id + ".result.json")).is_file())

    def test_worker_refuses_to_claim_when_blender_missing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            queue = root / "queue"
            queue.mkdir()
            task_id = "c" * 32
            (queue / (task_id + ".json")).write_text(json.dumps(make_job(task_id)), encoding="utf-8")
            worker = BlenderDAWorker(queue, root / "output", blender="fake-blender")
            worker.blender = None
            with self.assertRaises(RuntimeError):
                worker.process_one()
            self.assertTrue((queue / (task_id + ".json")).is_file())

if __name__ == "__main__":
    unittest.main()
