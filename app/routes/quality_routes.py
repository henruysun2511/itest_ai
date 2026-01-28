# app/routes/quality_routes.py
from fastapi import APIRouter, File, UploadFile, Body

from app.models.schemas import FaceQualityResponse, QualityMetrics, ImageUrlRequest
from app.services.face_service import FaceRecognitionService
from app.services.image_service import ImageQualityService
from app.utils.helper import read_image_file, read_image_from_url

router = APIRouter(prefix="/quality", tags=["Quality Check"])

# ==================== URL-BASED ENDPOINT ====================

@router.post("/check-from-url", response_model=FaceQualityResponse)
async def check_face_quality_from_url(request: ImageUrlRequest = Body(...)):
    """
    Kiểm tra chất lượng ảnh khuôn mặt từ URL
    - Độ sáng
    - Độ nét  
    - Kích thước khuôn mặt
    - Số lượng khuôn mặt
    """
    img = await read_image_from_url(request.image_url)
    face_locations = FaceRecognitionService.detect_faces(img)
    
    quality_result = ImageQualityService.check_quality(img, face_locations)
    
    return FaceQualityResponse(
        success=True,
        quality=quality_result["quality"],
        can_use=quality_result["can_use"],
        metrics=QualityMetrics(**quality_result["metrics"]) if quality_result.get("metrics") else None,
        issues=quality_result["issues"],
        warnings=quality_result["warnings"],
        recommendation=quality_result["recommendation"]
    )

# ==================== FILE UPLOAD ENDPOINT (Giữ lại) ====================

@router.post("/check", response_model=FaceQualityResponse)
async def check_face_quality(image: UploadFile = File(...)):
    """
    Kiểm tra chất lượng ảnh khuôn mặt
    - Độ sáng
    - Độ nét  
    - Kích thước khuôn mặt
    - Số lượng khuôn mặt
    """
    img = await read_image_file(image)
    face_locations = FaceRecognitionService.detect_faces(img)
    
    quality_result = ImageQualityService.check_quality(img, face_locations)
    
    return FaceQualityResponse(
        success=True,
        quality=quality_result["quality"],
        can_use=quality_result["can_use"],
        metrics=QualityMetrics(**quality_result["metrics"]) if quality_result.get("metrics") else None,
        issues=quality_result["issues"],
        warnings=quality_result["warnings"],
        recommendation=quality_result["recommendation"]
    )