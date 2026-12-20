from io import BytesIO
import json
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
from PIL import Image

from app.api.v1 import detection
from app.core.config import settings
from app.main import app
from app.schemas.auth import ProfileUpdateRequest, UserRegisterRequest


def test_every_website_locale_is_accepted_by_profile_and_registration():
    catalog = Path(__file__).resolve().parents[2] / "frontend/src/i18n/languages.json"
    languages = json.loads(catalog.read_text(encoding="utf-8"))
    for entry in languages:
        code = entry["code"]
        assert ProfileUpdateRequest(preferred_language=code).preferred_language == code
        assert UserRegisterRequest(
            email="language@example.test", password="SyntheticTestPassword123!", preferred_language=code
        ).preferred_language == code


def test_camera_and_file_uploads_use_same_inference_and_jpeg_orientation():
    # EXIF orientation 6 rotates a landscape JPEG to portrait on display.
    photo = Image.new("RGB", (48, 32), "blue")
    metadata = photo.getexif()
    metadata[274] = 6
    encoded = BytesIO()
    photo.save(encoded, format="JPEG", exif=metadata)

    class Result:
        model_version = "M1.13-yolov8n"
        total_detections = 0
        detections = []

    observed = []

    def predict(image, **kwargs):
        observed.append((image.size, image.mode, kwargs["confidence_override"]))
        return Result(), "data:image/png;base64,example"

    with TestClient(app) as client:
        with patch.object(settings, "CV_ENABLED", True), patch.object(detection.cv_runtime_service, "predict_image", predict):
            for name in ("uploaded.jpg", "camera-capture.jpg"):
                response = client.post(
                    "/api/v1/detection/predict",
                    files={"file": (name, encoded.getvalue(), "image/jpeg")},
                )
                assert response.status_code == 200
                assert response.json()["model_version"] == "M1.13-yolov8n"

    assert observed == [((32, 48), "RGB", settings.YOLO_CONFIDENCE_THRESHOLD)] * 2
