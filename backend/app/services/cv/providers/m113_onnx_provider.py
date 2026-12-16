"""Execute the frozen M1.13 detector on a CPU without loading PyTorch."""

import ast
import hashlib
from typing import Any

import numpy as np
from PIL import Image

from app.core.config import settings
from app.services.cv.base_provider import ModelDescriptor, ModelFramework
from app.services.cv.model_registry import ModelIntegrityError, resolve_safe_model_reference
from app.services.cv.providers.m113_yolo_provider import M1_13_EXPECTED_CLASSES, M113YOLOProvider


M113_ONNX_SHA256 = "a728ce6bf8460cfa66363b97bcf8ed9542ce94273c4520d45c6cc33795bf02af"
M113_ONNX_BYTES = 12_093_908
_INPUT_SIZE = 640
_STRIDE = 32
_NMS_IOU = 0.7
_MAX_DETECTIONS = 300


class M113ONNXProvider(M113YOLOProvider):
    def __init__(self) -> None:
        super().__init__(weights_reference=settings.CV_ONNX_PATH)
        self._provider_id = "m113_onnx_provider"
        self._session = None

    @property
    def descriptor(self) -> ModelDescriptor:
        source = super().descriptor
        return source.model_copy(update={
            "framework": ModelFramework.ONNX_RUNTIME,
            "metadata": {**source.metadata, "artifact_sha256": M113_ONNX_SHA256},
        })

    @property
    def is_loaded(self) -> bool:
        return self._session is not None

    def initialize(self) -> bool:
        with self._lock:
            if self._session is not None:
                return True

            import onnxruntime as ort

            path = resolve_safe_model_reference(self._weights_reference)
            with path.open("rb") as file:
                digest = hashlib.file_digest(file, "sha256").hexdigest()
            if digest != M113_ONNX_SHA256:
                raise ModelIntegrityError("M1.13 ONNX artifact checksum does not match the approved export.")

            options = ort.SessionOptions()
            options.intra_op_num_threads = 1
            options.inter_op_num_threads = 1
            options.enable_cpu_mem_arena = False
            options.enable_mem_pattern = False
            session = ort.InferenceSession(str(path), sess_options=options, providers=["CPUExecutionProvider"])
            classes = ast.literal_eval(session.get_modelmeta().custom_metadata_map["names"])
            if classes != M1_13_EXPECTED_CLASSES:
                raise ModelIntegrityError("M1.13 ONNX class mapping differs from the frozen contract.")
            self._session = session
            return True

    def shutdown(self) -> None:
        with self._lock:
            self._session = None

    def _execution_metadata(self) -> dict[str, Any]:
        return {
            "device": "cpu",
            "framework": ModelFramework.ONNX_RUNTIME.value,
            "weights_reference": self._weights_reference,
            "artifact_sha256": M113_ONNX_SHA256,
        }

    def _predict_boxes(self, image: Image.Image, confidence: float) -> list[tuple[list[float], int, float]]:
        ratio = _INPUT_SIZE / max(image.size)
        width, height = (max(1, round(length * ratio)) for length in image.size)
        pad_x, pad_y = (-width) % _STRIDE, (-height) % _STRIDE
        left, top = pad_x // 2, pad_y // 2
        # An affine bilinear transform uses the same pixel-center convention as YOLO's resize.
        resized = image.transform(
            (width, height), Image.Transform.AFFINE,
            (image.width / width, 0, 0, 0, image.height / height, 0), Image.Resampling.BILINEAR,
        )
        padded = Image.new("RGB", (width + pad_x, height + pad_y), (114, 114, 114))
        padded.paste(resized, (left, top))
        tensor = np.ascontiguousarray(np.asarray(padded, dtype=np.float32).transpose(2, 0, 1)[None])
        tensor /= 255

        output, = self._session.run(None, {"images": tensor})
        predictions = output[0].T
        classes = predictions[:, 4:].argmax(axis=1)
        scores = predictions[np.arange(len(predictions)), 4 + classes]
        order = np.flatnonzero(scores > confidence)
        order = order[np.argsort(-scores[order], kind="stable")]
        centers, extents = predictions[:, :2], predictions[:, 2:4] / 2
        boxes = np.concatenate((centers - extents, centers + extents), axis=1)
        areas = (boxes[:, 2] - boxes[:, 0]) * (boxes[:, 3] - boxes[:, 1])
        detections = []
        while order.size and len(detections) < _MAX_DETECTIONS:
            current, remaining = order[0], order[1:]
            box = boxes[current]
            corner_min = np.maximum(box[:2], boxes[remaining, :2])
            corner_max = np.minimum(box[2:], boxes[remaining, 2:])
            intersection = np.maximum(corner_max - corner_min, 0).prod(axis=1)
            union = areas[current] + areas[remaining] - intersection
            overlap = np.divide(intersection, union, out=np.zeros_like(intersection), where=union > 0)
            order = remaining[(classes[remaining] != classes[current]) | (overlap <= _NMS_IOU)]
            coordinates = ((box - (left, top, left, top)) / ratio).tolist()
            detections.append((coordinates, int(classes[current]), float(scores[current])))
        return detections
