# app/routes/embedding_routes.py
from fastapi import APIRouter, File, UploadFile, Form, HTTPException, Body
from typing import Optional
import json

from app.models.schemas import (
    EmbeddingResponse, ComparisonResponse, 
    BatchCompareResponse, MultipleEmbeddingsResponse,
    ImageUrlRequest, CompareUrlRequest, BatchCompareUrlRequest
)
from app.services.face_service import FaceRecognitionService
from app.utils.helper import read_image_file, read_image_from_url
from app.utils.config import settings

router = APIRouter(prefix="/embedding", tags=["Embedding Operations"])

# ==================== URL-BASED ENDPOINTS ====================

@router.post("/extract-from-url", response_model=EmbeddingResponse)
async def extract_embedding_from_url(request: ImageUrlRequest = Body(...)):
    """
    Trích xuất embedding từ URL ảnh (1 khuôn mặt)
    - FE gửi URL ảnh từ Cloudinary
    """
    img = await read_image_from_url(request.image_url)
    embedding = FaceRecognitionService.extract_embedding(img)
    
    return EmbeddingResponse(
        success=True,
        embedding=embedding,
        dimensions=len(embedding)
    )

@router.post("/extract-multiple-from-url", response_model=MultipleEmbeddingsResponse)
async def extract_multiple_from_url(request: ImageUrlRequest = Body(...)):
    """
    Trích xuất embeddings của TẤT CẢ khuôn mặt từ URL ảnh
    """
    img = await read_image_from_url(request.image_url)
    encodings, locations = FaceRecognitionService.extract_multiple_embeddings(img)
    
    faces = []
    for idx, (encoding, location) in enumerate(zip(encodings, locations)):
        top, right, bottom, left = location
        faces.append({
            "face_id": idx,
            "embedding": encoding.tolist(),
            "location": {
                "top": top,
                "right": right,
                "bottom": bottom,
                "left": left
            }
        })
    
    return MultipleEmbeddingsResponse(
        success=True,
        faces_count=len(faces),
        faces=faces
    )

@router.post("/compare-from-url", response_model=ComparisonResponse)
async def compare_from_url(request: CompareUrlRequest = Body(...)):
    """
    So sánh ảnh từ URL với embedding đã đăng ký
    """
    img = await read_image_from_url(request.image_url)
    current_embedding = FaceRecognitionService.extract_embedding(img)
    
    distance, accuracy, matched = FaceRecognitionService.compare_embeddings(
        request.registered_embedding,
        current_embedding,
        request.tolerance
    )
    
    return ComparisonResponse(
        success=True,
        matched=matched,
        accuracy=round(accuracy, 2),
        distance=round(distance, 4),
        tolerance=request.tolerance,
        message="Khớp" if matched else "Không khớp"
    )

@router.post("/batch-compare-from-url", response_model=BatchCompareResponse)
async def batch_compare_from_url(request: BatchCompareUrlRequest = Body(...)):
    """
    So sánh ảnh từ URL với nhiều embeddings
    """
    img = await read_image_from_url(request.image_url)
    encodings, _ = FaceRecognitionService.extract_multiple_embeddings(img)
    current_embedding = encodings[0]
    
    results = FaceRecognitionService.batch_compare(
        current_embedding,
        request.embeddings,
        request.tolerance
    )
    
    return BatchCompareResponse(
        success=True,
        matches=results,
        best_match=results[0] if results else None,
        total_compared=len(request.embeddings),
        total_matched=len(results)
    )

# ==================== FILE UPLOAD ENDPOINTS (Giữ lại cho backward compatibility) ====================

@router.post("/extract", response_model=EmbeddingResponse)
async def extract_embedding(image: UploadFile = File(...)):
    """
    Trích xuất embedding từ ảnh (1 khuôn mặt)
    """
    img = await read_image_file(image)
    embedding = FaceRecognitionService.extract_embedding(img)
    
    return EmbeddingResponse(
        success=True,
        embedding=embedding,
        dimensions=len(embedding)
    )

@router.post("/extract-multiple", response_model=MultipleEmbeddingsResponse)
async def extract_multiple_embeddings(image: UploadFile = File(...)):
    """
    Trích xuất embeddings của TẤT CẢ khuôn mặt trong ảnh
    """
    img = await read_image_file(image)
    encodings, locations = FaceRecognitionService.extract_multiple_embeddings(img)
    
    faces = []
    for idx, (encoding, location) in enumerate(zip(encodings, locations)):
        top, right, bottom, left = location
        faces.append({
            "face_id": idx,
            "embedding": encoding.tolist(),
            "location": {
                "top": top,
                "right": right,
                "bottom": bottom,
                "left": left
            }
        })
    
    return MultipleEmbeddingsResponse(
        success=True,
        faces_count=len(faces),
        faces=faces
    )

@router.post("/compare", response_model=ComparisonResponse)
async def compare_with_embedding(
    image: UploadFile = File(...),
    
    request_data: str = Form(...)
):
    """
    So sánh ảnh hiện tại với embedding đã đăng ký
    """
    
    try:
        data = json.loads(request_data)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON format")
    
    registered_embedding = data.get('registered_embedding')
    tolerance = data.get('tolerance', settings.STRICT_TOLERANCE)
    
    if not registered_embedding:
        raise HTTPException(status_code=400, detail="Thiếu registered_embedding")
    
    img = await read_image_file(image)
    current_embedding = FaceRecognitionService.extract_embedding(img)
    
    distance, accuracy, matched = FaceRecognitionService.compare_embeddings(
        registered_embedding,
        current_embedding,
        tolerance
    )
    
    return ComparisonResponse(
        success=True,
        matched=matched,
        accuracy=round(accuracy, 2),
        distance=round(distance, 4),
        tolerance=tolerance,
        message="Khớp" if matched else "Không khớp"
    )

@router.post("/batch-compare", response_model=BatchCompareResponse)
async def batch_compare(
    image: UploadFile = File(...),
    embeddings_json: str = Form(...)
):
    """
    So sánh 1 ảnh với nhiều embeddings
    Use case: Tìm user trong hệ thống
    """
    try:
        data = json.loads(embeddings_json)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON format")
    
    registered_embeddings = data.get('embeddings', [])
    tolerance = data.get('tolerance', settings.DEFAULT_TOLERANCE)
    
    if not registered_embeddings:
        raise HTTPException(status_code=400, detail="Thiếu embeddings")
    
    img = await read_image_file(image)
    encodings, _ = FaceRecognitionService.extract_multiple_embeddings(img)
    current_embedding = encodings[0]
    
    results = FaceRecognitionService.batch_compare(
        current_embedding,
        registered_embeddings,
        tolerance
    )
    
    return BatchCompareResponse(
        success=True,
        matches=results,
        best_match=results[0] if results else None,
        total_compared=len(registered_embeddings),
        total_matched=len(results)
    )