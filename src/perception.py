from dataclasses import dataclass
from typing import List, Tuple
import numpy as np


@dataclass
class Detection:
    label: str
    confidence: float
    bbox: Tuple[int, int, int, int]
    area_ratio: float
    center_x_norm: float


class PerceptionModule:
    TARGET_CLASSES = {
        "person",
        "chair",
        "couch",
        "potted plant",
        "bottle",
        "backpack",
        "bicycle",
        "car",
        "motorcycle",
        "stop sign",
        "traffic light",
        "fire hydrant",
        "bench",
    }

    def __init__(self, model_path: str = "yolov8n.pt", conf_threshold: float = 0.45):
        from ultralytics import YOLO

        self.model = YOLO(model_path)
        self.conf_threshold = conf_threshold

    def detect(self, frame: np.ndarray) -> List[Detection]:
        height, width = frame.shape[:2]
        frame_area = float(max(width * height, 1))
        results = self.model.predict(frame, conf=self.conf_threshold, verbose=False)

        detections: List[Detection] = []
        for result in results:
            names = result.names
            for box in result.boxes:
                cls_id = int(box.cls[0])
                label = names[cls_id]
                if label not in self.TARGET_CLASSES:
                    continue

                conf = float(box.conf[0])
                x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                x1, y1 = max(0, x1), max(0, y1)
                x2, y2 = min(width, x2), min(height, y2)

                box_area = max(0, x2 - x1) * max(0, y2 - y1)
                area_ratio = box_area / frame_area
                center_x_norm = ((x1 + x2) / 2.0) / float(max(width, 1))

                detections.append(
                    Detection(
                        label=label,
                        confidence=conf,
                        bbox=(x1, y1, x2, y2),
                        area_ratio=area_ratio,
                        center_x_norm=center_x_norm,
                    )
                )

        return detections
