import logging
import os

import cv2

from app.services import storage

logger = logging.getLogger(__name__)

# OpenCV 5.x dropped the Haar cascade data files (moved to opencv_contrib), so
# face detection uses the built-in DNN-based YuNet detector instead.
_MODEL_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "..", "models", "face_detection_yunet_2023mar.onnx")
)

_face_detector = cv2.FaceDetectorYN.create(_MODEL_PATH, "", (320, 320))


def blur_faces(image_path: str) -> str:
    """Download image_path from the evidence-raw bucket, blur any faces
    detected by YuNet, and upload the result to the evidence-public bucket.
    Returns the evidence-public bucket path — the value to store in
    reports.blurred_image_path. Local temp files are cleaned up before
    returning.
    """
    local_raw_path = storage.download_to_temp(storage.RAW_BUCKET, image_path)
    local_blurred_path = None
    try:
        image = cv2.imread(local_raw_path)
        if image is None:
            raise ValueError(f"Could not read image at {local_raw_path}")

        height, width = image.shape[:2]
        _face_detector.setInputSize((width, height))
        _, faces = _face_detector.detect(image)
        faces = faces if faces is not None else []

        for face in faces:
            x, y, w, h = face[:4].astype(int)
            x, y = max(x, 0), max(y, 0)
            w, h = max(w, 0), max(h, 0)
            region = image[y : y + h, x : x + w]
            if region.size == 0:
                continue
            image[y : y + h, x : x + w] = cv2.GaussianBlur(region, (51, 51), 30)

        root, ext = os.path.splitext(local_raw_path)
        local_blurred_path = f"{root}_blurred{ext or '.jpg'}"
        cv2.imwrite(local_blurred_path, image)

        bucket_root, bucket_ext = os.path.splitext(image_path)
        blurred_bucket_path = f"{bucket_root}_blurred{bucket_ext or '.jpg'}"
        storage.upload_file(storage.PUBLIC_BUCKET, blurred_bucket_path, local_blurred_path)

        logger.info(
            "blur_faces(%s): %d face(s) blurred -> %s/%s",
            image_path,
            len(faces),
            storage.PUBLIC_BUCKET,
            blurred_bucket_path,
        )
        return blurred_bucket_path
    finally:
        storage.cleanup_temp_file(local_raw_path)
        if local_blurred_path:
            storage.cleanup_temp_file(local_blurred_path)
