"""Make the checksum-pinned model available from private pilot storage."""

import hashlib
import logging
from pathlib import Path
from tempfile import NamedTemporaryFile

from app.core.config import settings
from app.core.database import get_database
from app.services.cv.model_registry import ModelIntegrityError, resolve_safe_model_reference
from app.services.cv.providers.m113_onnx_provider import M113_ONNX_BYTES, M113_ONNX_SHA256


logger = logging.getLogger(__name__)
COLLECTION = "private_model_artifacts"


def verify_artifact(payload: bytes) -> None:
    if len(payload) != M113_ONNX_BYTES or hashlib.sha256(payload).hexdigest() != M113_ONNX_SHA256:
        raise ModelIntegrityError("The artifact does not match the approved M1.13 ONNX export.")


async def materialize_m113_artifact() -> None:
    path = resolve_safe_model_reference(settings.CV_ONNX_PATH)
    if path.is_file():
        return

    database = get_database()
    if database is None:
        return

    record = await database[COLLECTION].find_one({"_id": M113_ONNX_SHA256}, {"data": 1})
    if record is None:
        logger.warning("The pinned M1.13 ONNX artifact is not provisioned.")
        return

    payload = record["data"]
    verify_artifact(payload)
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as output:
        temporary_path = Path(output.name)
        try:
            output.write(payload)
            output.close()
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)
