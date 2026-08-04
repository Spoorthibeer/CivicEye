import logging

from ultralytics import YOLO

from app.core.config import settings
from app.services import storage

logger = logging.getLogger(__name__)

BoundingBox = tuple[float, float, float, float]


class AIEngine:
    """Wraps the fine-tuned YOLOv8 model and EasyOCR behind a clean interface —
    routers/services should call this rather than touching YOLOv8/EasyOCR directly.
    """

    def __init__(self, model_path: str):
        logger.info("Loading YOLOv8 model from %s", model_path)
        self.model = YOLO(model_path)
        self._ocr_reader = None

    @property
    def ocr_reader(self):
        # Constructed lazily: EasyOCR downloads/loads detector+recognizer weights,
        # which isn't worth paying for on requests that never read a plate.
        if self._ocr_reader is None:
            import easyocr

            self._ocr_reader = easyocr.Reader(["en"])
        return self._ocr_reader

    def _predict(self, local_image_path: str):
        return self.model.predict(local_image_path, verbose=False)

    def detect_violation(self, image_path: str) -> tuple[str | None, float]:
        """Download image_path from the evidence-raw bucket and run inference,
        returning the highest-confidence detected class name and its confidence
        score, among: motorcycle, number_plate, Triple_riding, with_helmet,
        without_helmet. Returns (None, 0.0) if nothing was detected.
        """
        local_path = storage.download_to_temp(storage.RAW_BUCKET, image_path)
        try:
            results = self._predict(local_path)

            best_name: str | None = None
            best_conf = 0.0
            for result in results:
                names = result.names
                for box in result.boxes:
                    conf = float(box.conf[0])
                    if conf > best_conf:
                        best_conf = conf
                        best_name = names[int(box.cls[0])]
        finally:
            storage.cleanup_temp_file(local_path)

        logger.info("detect_violation(%s) -> %s (%.4f)", image_path, best_name, best_conf)
        return best_name, best_conf

    def detect_plate_bbox(self, image_path: str) -> BoundingBox | None:
        """Download image_path from the evidence-raw bucket and return the
        (x1, y1, x2, y2) box of the highest-confidence 'number_plate' detection,
        or None if no plate was detected.
        """
        local_path = storage.download_to_temp(storage.RAW_BUCKET, image_path)
        try:
            results = self._predict(local_path)

            best_conf = 0.0
            best_box: BoundingBox | None = None
            for result in results:
                names = result.names
                for box in result.boxes:
                    if names[int(box.cls[0])] != "number_plate":
                        continue
                    conf = float(box.conf[0])
                    if conf > best_conf:
                        best_conf = conf
                        best_box = tuple(box.xyxy[0].tolist())
        finally:
            storage.cleanup_temp_file(local_path)

        return best_box

    def read_plate(self, image_path: str, plate_bbox: BoundingBox | None) -> str | None:
        """Download image_path from the evidence-raw bucket, crop to plate_bbox
        and run EasyOCR on the crop, returning the read text. Returns None if
        there's no plate bounding box to crop to.
        """
        if plate_bbox is None:
            logger.info("read_plate(%s): no plate bbox, skipping OCR", image_path)
            return None

        import numpy as np
        from PIL import Image

        local_path = storage.download_to_temp(storage.RAW_BUCKET, image_path)
        try:
            x1, y1, x2, y2 = plate_bbox
            with Image.open(local_path) as img:
                crop = np.array(img.crop((x1, y1, x2, y2)).convert("RGB"))
        finally:
            storage.cleanup_temp_file(local_path)

        text_lines = self.ocr_reader.readtext(crop, detail=0)
        text = " ".join(text_lines).strip()

        logger.info("read_plate(%s) -> %r", image_path, text)
        return text or None


# Loaded once at import time (i.e. app startup), not per-request.
ai_engine = AIEngine(settings.MODEL_PATH)
