import os
import tempfile
from io import BytesIO
import unittest

import cv2
import numpy as np

from run import create_app
from app.services.congestion_service import estimate_congestion
from app.services.detection_service import is_vehicle_class
from app.services.video_service import analyze_video
from app.services.report_service import generate_pdf


class FakeDetector:
    def detect(self, frame):
        return [{"class": "car", "confidence": .9, "bbox": [5, 5, 30, 30]}]

    def annotate(self, frame, detections):
        return frame


class ModernAppTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = self.temp.name
        self.app = create_app({"TESTING": True, "SECRET_KEY": "test", "DATABASE": os.path.join(root, "db.sqlite"),
                               "UPLOAD_DIR": os.path.join(root, "uploads"), "OUTPUT_DIR": os.path.join(root, "outputs"),
                               "DETECTOR": FakeDetector()})
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp.cleanup()

    def test_startup_routes(self):
        self.assertEqual(self.client.get("/").status_code, 302)
        self.assertEqual(self.client.get("/dashboard").status_code, 200)
        self.assertEqual(self.client.get("/analyse-image").status_code, 200)
        self.assertEqual(self.client.get("/analyse-video").status_code, 200)

    def test_upload_validation_and_image(self):
        bad = self.client.post("/analyse-image", data={"image": (BytesIO(b"not image"), "note.txt")}, content_type="multipart/form-data")
        self.assertIn(b"image valide", bad.data)
        ok, encoded = cv2.imencode(".jpg", np.zeros((40, 40, 3), dtype=np.uint8))
        self.assertTrue(ok)
        response = self.client.post("/analyse-image", data={"image": (BytesIO(encoded.tobytes()), "road.jpg")}, content_type="multipart/form-data")
        self.assertEqual(response.status_code, 200)
        self.assertIn("1 véhicule".encode("utf-8"), response.data)

    def test_video_validation_and_csv_generation(self):
        bad = self.client.post("/analyse-video", data={"video": (BytesIO(b"bad"), "clip.mp4")}, content_type="multipart/form-data")
        self.assertIn(b"could not open", bad.data)
        root = self.temp.name
        src, out, report = [os.path.join(root, n) for n in ("in.avi", "out.mp4", "rows.csv")]
        writer = cv2.VideoWriter(src, cv2.VideoWriter_fourcc(*"MJPG"), 5, (40, 40))
        self.assertTrue(writer.isOpened())
        writer.write(np.zeros((40, 40, 3), dtype=np.uint8))
        writer.release()
        result = analyze_video(src, out, report, FakeDetector(), use_tracking=False)
        self.assertEqual(result["frames_processed"], 1)
        self.assertTrue(os.path.getsize(out) > 0)
        with open(report, encoding="utf-8") as stream:
            self.assertIn("confidence", stream.readline())

    def test_congestion_and_vehicle_filter(self):
        self.assertEqual(estimate_congestion([2, 4])["congestion"], "Fluid")
        self.assertEqual(estimate_congestion([8])["congestion"], "Moderate")
        self.assertEqual(estimate_congestion([16])["congestion"], "Heavy")
        self.assertTrue(is_vehicle_class("motorcycle"))
        self.assertFalse(is_vehicle_class("person"))

    def test_pdf_report_generation(self):
        path = os.path.join(self.temp.name, "report.pdf")
        generate_pdf(path, "Rapport", "route.mp4", "yolov8n.pt", {"congestion": "Moderate"}, "2026-12-21")
        with open(path, "rb") as stream:
            self.assertTrue(stream.read().startswith(b"%PDF-1.4"))

    def test_missing_custom_model(self):
        from app.services.detection_service import DetectionService
        service = DetectionService(weights="missing-custom-model.pt")
        with self.assertRaises(FileNotFoundError):
            _ = service.model


if __name__ == "__main__":
    unittest.main()





