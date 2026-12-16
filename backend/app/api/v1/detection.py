import asyncio
from io import BytesIO
import logging
import warnings

from fastapi import APIRouter, Depends, File, HTTPException, Request, Response, UploadFile, status
from PIL import Image, UnidentifiedImageError
from starlette.concurrency import run_in_threadpool

from app.api.deps import AuthenticatedUser, get_current_user
from app.core.config import settings
from app.core.database import get_database
from app.core.rate_limit import rate_limit_dependency
from app.schemas.detection import DetectionResponse
from app.services.cv.m113_artifact import COLLECTION, verify_artifact
from app.services.cv.model_registry import ModelIntegrityError
from app.services.cv.providers.m113_onnx_provider import M113_ONNX_SHA256
from app.services.cv.runtime import ModelUnavailableError, cv_runtime_service

router = APIRouter()
logger = logging.getLogger("cvki.api.detection")
_SUPPORTED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}
_inference_slot = asyncio.Semaphore(1)


@router.put("/provision-m113", status_code=204, include_in_schema=False)
async def provision_m113(request: Request, user: AuthenticatedUser = Depends(get_current_user)) -> Response:
    if not settings.CV_ONNX_PROVISIONING_SUBJECT or settings.CV_ONNX_PROVISIONING_SUBJECT != user.user_id:
        raise HTTPException(404)

    payload = await request.body()
    try:
        verify_artifact(payload)
    except ModelIntegrityError as exc:
        raise HTTPException(422, str(exc)) from exc

    database = get_database()
    if database is None:
        raise HTTPException(503, "Private model storage is unavailable.")
    await database[COLLECTION].update_one(
        {"_id": M113_ONNX_SHA256}, {"$setOnInsert": {"data": payload}}, upsert=True,
    )
    return Response(status_code=204)


@router.post(
    "/predict",
    response_model=DetectionResponse,
    summary="Detect civic problems in an uploaded image",
    dependencies=[
        Depends(rate_limit_dependency(
            scope="inference",
            limit=settings.INFERENCE_RATE_LIMIT_REQUESTS,
            window_seconds=settings.INFERENCE_RATE_LIMIT_WINDOW_SECONDS,
        ))
    ],
)
async def predict_image(file: UploadFile = File(...)) -> DetectionResponse:
    """Validate one image upload and run inference using the model-agnostic CV runtime."""
    if not settings.CV_ENABLED:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Detection model is unavailable.",
        )

    content = await file.read(settings.MAX_IMAGE_UPLOAD_BYTES + 1)
    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded file is empty.",
        )
    if len(content) > settings.MAX_IMAGE_UPLOAD_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail="The uploaded image exceeds the maximum allowed size.",
        )

    async with _inference_slot:
        return await run_in_threadpool(_analyze_image, content)


def _analyze_image(content: bytes) -> DetectionResponse:
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(BytesIO(content)) as verified_image:
                if verified_image.format not in _SUPPORTED_IMAGE_FORMATS:
                    raise HTTPException(
                        status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                        detail="Unsupported image format. Use JPG, PNG, or WEBP.",
                    )
                if verified_image.width * verified_image.height > settings.MAX_IMAGE_PIXELS:
                    raise HTTPException(
                        status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                        detail="The uploaded image dimensions exceed the maximum allowed size.",
                    )
                verified_image.verify()
            with Image.open(BytesIO(content)) as image:
                result, annotated_data_url = cv_runtime_service.predict_image(
                    image.convert("RGB"), confidence_override=settings.YOLO_CONFIDENCE_THRESHOLD,
                )
    except HTTPException:
        raise
    except (UnidentifiedImageError, OSError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded file is not a readable image.",
        )
    except (Image.DecompressionBombError, Image.DecompressionBombWarning):
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail="The uploaded image dimensions exceed the maximum allowed size.",
        )
    except ModelUnavailableError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Detection model is unavailable.",
        )
    except Exception as exc:
        logger.error("Image inference failed (error_type=%s).", type(exc).__name__)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Image inference failed.",
        )

    return DetectionResponse(
        success=True,
        model_version=result.model_version,
        total_detections=result.total_detections,
        detections=[item.model_dump() for item in result.detections],
        annotated_image=annotated_data_url,
    )
