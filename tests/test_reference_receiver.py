import json
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from tools.reference_receiver import make_handler, validate_packet


def packet():
    return {
        "sourceRequestId": "vision-001",
        "sourceAttachmentIds": ["sha256:" + "a" * 64],
        "sourceMediaKind": "image",
        "frameTimestampsSeconds": [],
        "visualSummary": "A small rounded character model.",
        "observedFeatures": ["large head", "short limbs"],
        "materialAndColorNotes": ["blue fabric"],
        "geometryNotes": ["rounded silhouette", "large head proportions"],
        "scaleAndCameraUncertainties": ["true dimensions unknown"],
        "recommendedViews": ["front", "side", "back", "top", "detail"],
        "measurementWarning": "Image estimates are not measurements."
    }


class ReferenceReceiverTests(unittest.TestCase):
    def test_packet_validation(self):
        valid, reason = validate_packet(packet())
        self.assertTrue(valid, reason)
        bad = packet()
        bad["sourceMediaKind"] = "audio"
        self.assertFalse(validate_packet(bad)[0])

    def test_post_creates_queued_reference_job(self):
        with tempfile.TemporaryDirectory() as directory:
            server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(Path(directory), None))
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                body = json.dumps(packet()).encode()
                request = Request(
                    f"http://127.0.0.1:{server.server_port}/references",
                    data=body,
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urlopen(request, timeout=3) as response:
                    self.assertEqual(response.status, 202)
                    result = json.loads(response.read())
                self.assertTrue(result["accepted"])
                self.assertTrue((Path(directory) / f'{result["taskId"]}.json').is_file())
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=3)

    def test_invalid_packet_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(Path(directory), None))
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                request = Request(
                    f"http://127.0.0.1:{server.server_port}/references",
                    data=b'{"sourceMediaKind":"unknown"}',
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with self.assertRaises(HTTPError) as error:
                    urlopen(request, timeout=3)
                self.assertEqual(error.exception.code, 400)
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=3)


if __name__ == "__main__":
    unittest.main()
