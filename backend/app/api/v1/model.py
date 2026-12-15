from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from app.services.cv.runtime import cv_runtime_service

router = APIRouter()


@router.get("/status", summary="Get Computer Vision Model Status")
def get_model_status():
    """
    Returns the current operational and readiness status of the loaded YOLO model.
    Exposes safe model metadata (version, class mapping, readiness) without
    revealing internal server filesystem paths.
    """
    model_status = cv_runtime_service.get_model_status()
    if model_status.get("model_id") == "m1.13-yolov8n":
        model_status["model_name"] = "yolov8n"
    
    if not model_status.get("loaded", False):
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content=model_status
        )
        
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content=model_status
    )
