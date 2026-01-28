# app/routes/face_routes.py
from fastapi import APIRouter, File, UploadFile, Query, Body
from typing import Optional

from app.models.schemas import (
    FaceDetectionResponse, ComparisonResponse,
    SamePersonResponse, FaceLandmarksResponse,
    FaceDetectionData, FaceLocation, ImageUrlRequest
)
from app.services.face_service import FaceRecognitionService
from app.utils.helper import read_image_file, image_to_base64, read_image_from_url
from app.utils.config import settings

router = APIRouter(prefix="/face", tags=["Face Operations"])

# ==================== URL-BASED ENDPOINTS ====================

@router.post("/detect-from-url", response_model=FaceDetectionResponse)
async def detect_faces_from_url(
    request: ImageUrlRequest = Body(...),
    return_face_images: bool = Query(default=False)
):
    """
    Phát hiện tất cả khuôn mặt trong ảnh từ URL
    """
    img = await read_image_from_url(request.image_url)
    face_locations = FaceRecognitionService.detect_faces(img)
    
    faces_data = []
    for idx, (top, right, bottom, left) in enumerate(face_locations):
        face_data = FaceDetectionData(
            face_id=idx,
            location=FaceLocation(
                top=top,
                right=right,
                bottom=bottom,
                left=left
            ),
            width=right - left,
            height=bottom - top
        )
        
        if return_face_images:
            face_image = img[top:bottom, left:right]
            face_data.image_base64 = image_to_base64(face_image)
        
        faces_data.append(face_data)
    
    return FaceDetectionResponse(
        success=True,
        faces_count=len(face_locations),
        faces=faces_data,
        message=f"Phát hiện {len(face_locations)} khuôn mặt"
    )

# ==================== FILE UPLOAD ENDPOINTS (Giữ lại cho backward compatibility) ====================

@router.post("/detect", response_model=FaceDetectionResponse)
async def detect_faces(
    image: UploadFile = File(...),
    return_face_images: bool = Query(default=False)
):
    """
    Phát hiện tất cả khuôn mặt trong ảnh
    """
    img = await read_image_file(image)
    face_locations = FaceRecognitionService.detect_faces(img)
    
    faces_data = []
    for idx, (top, right, bottom, left) in enumerate(face_locations):
        face_data = FaceDetectionData(
            face_id=idx,
            location=FaceLocation(
                top=top,
                right=right,
                bottom=bottom,
                left=left
            ),
            width=right - left,
            height=bottom - top
        )
        
        if return_face_images:
            face_image = img[top:bottom, left:right]
            face_data.image_base64 = image_to_base64(face_image)
        
        faces_data.append(face_data)
    
    return FaceDetectionResponse(
        success=True,
        faces_count=len(face_locations),
        faces=faces_data,
        message=f"Phát hiện {len(face_locations)} khuôn mặt"
    )

@router.post("/compare", response_model=ComparisonResponse)
async def compare_images(
    image1: UploadFile = File(...),
    image2: UploadFile = File(...),
    tolerance: float = Query(default=0.6, ge=0.0, le=1.0)
):
    """
    So sánh 2 ảnh với nhau
    """
    img1 = await read_image_file(image1)
    img2 = await read_image_file(image2)
    
    embedding1 = FaceRecognitionService.extract_embedding(img1)
    embedding2 = FaceRecognitionService.extract_embedding(img2)
    
    distance, accuracy, matched = FaceRecognitionService.compare_embeddings(
        embedding1,
        embedding2,
        tolerance
    )
    
    return ComparisonResponse(
        success=True,
        matched=matched,
        accuracy=round(accuracy, 2),
        distance=round(distance, 4),
        tolerance=tolerance,
        message="Cùng 1 người" if matched else "2 người khác nhau"
    )

@router.post("/is-same-person", response_model=SamePersonResponse)
async def is_same_person(
    image1: UploadFile = File(...),
    image2: UploadFile = File(...),
    strict: bool = Query(default=False)
):
    """
    Kiểm tra đơn giản: 2 ảnh có phải cùng 1 người không?
    """
    tolerance = settings.STRICT_TOLERANCE if strict else settings.DEFAULT_TOLERANCE
    
    img1 = await read_image_file(image1)
    img2 = await read_image_file(image2)
    
    embedding1 = FaceRecognitionService.extract_embedding(img1)
    embedding2 = FaceRecognitionService.extract_embedding(img2)
    
    distance, accuracy, is_same = FaceRecognitionService.compare_embeddings(
        embedding1,
        embedding2,
        tolerance
    )
    
    from app.utils.helper import determine_confidence
    confidence = determine_confidence(accuracy)
    
    return SamePersonResponse(
        is_same_person=is_same,
        confidence=confidence,
        accuracy=round(accuracy, 2),
        distance=round(distance, 4),
        message="Cùng 1 người" if is_same else "Không phải cùng 1 người"
    )

@router.post("/landmarks", response_model=FaceLandmarksResponse)
async def get_face_landmarks(image: UploadFile = File(...)):
    """
    Lấy các điểm đặc trưng trên khuôn mặt (68 landmarks)
    """
    img = await read_image_file(image)
    landmarks = FaceRecognitionService.get_face_landmarks(img)
    
    return FaceLandmarksResponse(
        success=True,
        landmarks=landmarks,
        features={
            "chin": landmarks.get('chin'),
            "left_eyebrow": landmarks.get('left_eyebrow'),
            "right_eyebrow": landmarks.get('right_eyebrow'),
            "nose_bridge": landmarks.get('nose_bridge'),
            "nose_tip": landmarks.get('nose_tip'),
            "left_eye": landmarks.get('left_eye'),
            "right_eye": landmarks.get('right_eye'),
            "top_lip": landmarks.get('top_lip'),
            "bottom_lip": landmarks.get('bottom_lip')
        }
    )