"""Shared YOLOv8 vehicle detection with lazy, process-wide model loading."""
import os
from functools import lru_cache

VEHICLE_NAMES = {"car", "motorcycle", "bus", "truck"}


def is_vehicle_class(name):
    return str(name).strip().lower() in VEHICLE_NAMES


@lru_cache(maxsize=2)
def load_model(weights):
    from ultralytics import YOLO
    if os.path.isfile(weights):
        return YOLO(weights)
    # Ultralytics can fetch its official pretrained baseline on first use.
    if os.path.basename(weights) in {"yolov8n.pt", "yolo11n.pt"}:
        return YOLO(weights)
    raise FileNotFoundError(f"Model weights not found: {weights}")


class DetectionService:
    def __init__(self, weights=None, confidence=None, image_size=None, device=None):
        self.weights = weights or os.getenv("YOLO_MODEL", "yolov8n.pt")
        self.confidence = float(confidence if confidence is not None else os.getenv("YOLO_CONF", "0.35"))
        self.image_size = int(image_size if image_size is not None else os.getenv("YOLO_IMGSZ", "640"))
        self.device = device if device is not None else os.getenv("YOLO_DEVICE")

    @property
    def model(self):
        return load_model(self.weights)

    def detect(self, frame):
        results = self.model.predict(frame, conf=self.confidence, imgsz=self.image_size,
                                     device=self.device, verbose=False)
        result = results[0]
        names = result.names
        detections = []
        for box in result.boxes:
            class_id = int(box.cls[0].item())
            name = names[class_id] if isinstance(names, (list, tuple)) else names.get(class_id, str(class_id))
            if not is_vehicle_class(name):
                continue
            xyxy = [float(v) for v in box.xyxy[0].tolist()]
            detections.append({"class": name, "confidence": float(box.conf[0].item()), "bbox": xyxy})
        return detections

    def annotate(self, frame, detections):
        import cv2
        annotated = frame.copy()
        for item in detections:
            x1, y1, x2, y2 = map(int, item["bbox"])
            label = f'{item["class"]} {item["confidence"]:.2f}'
            cv2.rectangle(annotated, (x1, y1), (x2, y2), (30, 210, 120), 2)
            cv2.putText(annotated, label, (x1, max(20, y1 - 8)), cv2.FONT_HERSHEY_SIMPLEX, .55,
                        (30, 210, 120), 2, cv2.LINE_AA)
        return annotated
