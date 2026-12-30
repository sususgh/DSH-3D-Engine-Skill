#!/usr/bin/env python3
"""Loopback HTTP receiver for structured references from DSH Vision Skill."""
from __future__ import annotations

import argparse
import json
import os
import re
import secrets
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

MAX_BODY_BYTES = 2 * 1024 * 1024
JOB_ID_RE = re.compile(r"^[0-9a-f]{32}$")
REQUIRED_STRINGS = ("sourceRequestId", "visualSummary", "measurementWarning")
REQUIRED_ARRAYS = (
    "sourceAttachmentIds", "frameTimestampsSeconds", "observedFeatures",
    "materialAndColorNotes", "geometryNotes", "scaleAndCameraUncertainties",
    "recommendedViews",
)


def validate_packet(value: Any) -> tuple[bool, str]:
    if not isinstance(value, dict):
        return False, "packet must be a JSON object"
    for key in REQUIRED_STRINGS:
        if not isinstance(value.get(key), str) or not value[key].strip():
            return False, f"{key} must be a non-empty string"
    for key in REQUIRED_ARRAYS:
        if not isinstance(value.get(key), list):
            return False, f"{key} must be an array"
    if value.get("sourceMediaKind") not in ("image", "video"):
        return False, "sourceMediaKind must be image or video"
    if len(value["sourceAttachmentIds"]) > 256:
        return False, "too many source attachments"
    if len(value["observedFeatures"]) > 500:
        return False, "too many observed features"
    if len(value["geometryNotes"]) > 500 or len(value["materialAndColorNotes"]) > 500:
        return False, "too many modeling notes"
    timestamps = value["frameTimestampsSeconds"]
    if len(timestamps) > 120 or any(
        not isinstance(item, (int, float)) or isinstance(item, bool) or item < 0
        for item in timestamps
    ):
        return False, "invalid frame timestamps"
    return True, ""


def make_handler(queue_dir: Path, token: str | None):
    queue_dir.mkdir(parents=True, exist_ok=True)

    class Handler(BaseHTTPRequestHandler):
        server_version = "DSH3DReferenceReceiver/1.0"

        def _json(self, status: int, payload: dict[str, Any]) -> None:
            data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def _authorized(self) -> bool:
            if not token:
                return True
            supplied = self.headers.get("Authorization", "")
            return secrets.compare_digest(supplied, f"Bearer {token}")

        def do_GET(self) -> None:
            if self.path == "/health":
                self._json(200, {"ok": True, "service": "dsh3d-reference-receiver"})
                return
            if self.path.startswith("/jobs/"):
                job_id = self.path.removeprefix("/jobs/")
                if not JOB_ID_RE.fullmatch(job_id):
                    self._json(400, {"error": "invalid task id"})
                    return
                if not (queue_dir / f"{job_id}.json").is_file():
                    self._json(404, {"error": "task not found"})
                    return
                self._json(200, {"taskId": job_id, "status": "queued"})
                return
            self._json(404, {"error": "not found"})

        def do_POST(self) -> None:
            if self.path != "/references":
                self._json(404, {"error": "not found"})
                return
            if not self._authorized():
                self._json(401, {"error": "unauthorized"})
                return
            try:
                length = int(self.headers.get("Content-Length", ""))
            except ValueError:
                self._json(411, {"error": "content length required"})
                return
            if length <= 0 or length > MAX_BODY_BYTES:
                self._json(413, {"error": "request body too large or empty"})
                return
            try:
                packet = json.loads(self.rfile.read(length))
            except (json.JSONDecodeError, UnicodeDecodeError):
                self._json(400, {"error": "invalid JSON"})
                return
            valid, reason = validate_packet(packet)
            if not valid:
                self._json(400, {"error": reason})
                return
            task_id = uuid.uuid4().hex
            target = queue_dir / f"{task_id}.json"
            temporary = queue_dir / f".{task_id}.tmp"
            temporary.write_text(json.dumps({
                "taskId": task_id,
                "status": "queued",
                "createdAt": datetime.now(timezone.utc).isoformat(),
                "reference": packet,
            }, ensure_ascii=False, indent=2), encoding="utf-8")
            temporary.replace(target)
            self._json(202, {"accepted": True, "taskId": task_id})

        def log_message(self, _format: str, *_args: Any) -> None:
            return

    return Handler


def main() -> int:
    parser = argparse.ArgumentParser(description="Receive DSH vision reference packets on loopback.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--queue", default=".dsh3d/reference-jobs")
    args = parser.parse_args()
    if args.host not in ("127.0.0.1", "::1", "localhost"):
        parser.error("receiver binds to loopback only; remote access requires a separate HTTPS gateway")
    token = os.environ.get("DSH3D_REFERENCE_TOKEN") or None
    server = ThreadingHTTPServer((args.host, args.port), make_handler(Path(args.queue), token))
    print(f"DSH-3D reference receiver listening on http://{args.host}:{args.port}")
    print(f"Reference queue: {Path(args.queue).resolve()}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
