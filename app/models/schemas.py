# app/models/schemas.py
from pydantic import BaseModel, Field, validator, HttpUrl
from typing import List, Optional, Dict, Any

# ==================== REQUEST MODELS ====================

class ImageUrlRequest(BaseModel):
    """Request với URL ảnh từ Cloudinary hoặc storage khác"""
    image_url: str = Field(..., description="URL của ảnh (Cloudinary, S3, v.v.)")

class EmbeddingCompareRequest(BaseModel):
    registered_embedding: List[float] = Field(..., description="Embedding vector from database")
    tolerance: float = Field(default=0.6, ge=0.0, le=1.0, description="Match tolerance threshold")

class CompareUrlRequest(BaseModel):
    """So sánh ảnh từ URL với embedding đã đăng ký"""
    image_url: str = Field(..., description="URL của ảnh cần so sánh")
    registered_embedding: List[float] = Field(..., description="Embedding đã đăng ký")
    tolerance: float = Field(default=0.6, ge=0.0, le=1.0)

class BatchCompareUrlRequest(BaseModel):
    """So sánh ảnh từ URL với nhiều embeddings"""
    image_url: str = Field(..., description="URL của ảnh cần so sánh")
    embeddings: List[Dict[str, Any]] = Field(..., description="List of {userId, embedding}")
    tolerance: float = Field(default=0.6, ge=0.0, le=1.0)

class CompareBase64Request(BaseModel):
    image1_base64: str = Field(..., description="First image in base64 format")
    image2_base64: str = Field(..., description="Second image in base64 format")
    tolerance: float = Field(default=0.6, ge=0.0, le=1.0)

class BatchCompareRequest(BaseModel):
    embeddings: List[Dict[str, Any]] = Field(..., description="List of {userId, embedding}")
    tolerance: float = Field(default=0.6, ge=0.0, le=1.0)

# ==================== RESPONSE MODELS ====================

class FaceLocation(BaseModel):
    top: int
    right: int
    bottom: int
    left: int
    width: Optional[int] = None
    height: Optional[int] = None

class EmbeddingResponse(BaseModel):
    success: bool
    embedding: List[float]
    dimensions: int

class ComparisonResponse(BaseModel):
    success: bool
    matched: bool
    accuracy: float
    distance: float
    tolerance: float
    message: str

class FaceDetectionData(BaseModel):
    face_id: int
    location: FaceLocation
    width: int
    height: int
    image_base64: Optional[str] = None

class FaceDetectionResponse(BaseModel):
    success: bool
    faces_count: int
    faces: List[FaceDetectionData]
    message: str

class BatchMatchResult(BaseModel):
    userId: str
    accuracy: float
    distance: float

class BatchCompareResponse(BaseModel):
    success: bool
    matches: List[BatchMatchResult]
    best_match: Optional[BatchMatchResult]
    total_compared: int
    total_matched: int

class FaceLandmarksResponse(BaseModel):
    success: bool
    landmarks: Dict[str, List[tuple]]
    features: Dict[str, Any]

class QualityMetrics(BaseModel):
    faces_count: int
    face_size_ratio: float
    brightness: float
    sharpness: float

class FaceQualityResponse(BaseModel):
    success: bool
    quality: str  # "poor", "fair", "good"
    can_use: bool
    metrics: QualityMetrics
    issues: List[str]
    warnings: List[str]
    recommendation: str

class SamePersonResponse(BaseModel):
    is_same_person: bool
    confidence: str  # "very_high", "high", "medium", "low", "very_low"
    accuracy: float
    distance: float
    message: str

class MultipleFaceData(BaseModel):
    face_id: int
    embedding: List[float]
    location: FaceLocation

class MultipleEmbeddingsResponse(BaseModel):
    success: bool
    faces_count: int
    faces: List[MultipleFaceData]

class ErrorResponse(BaseModel):
    success: bool = False
    error: str
    detail: Optional[str] = None

class HealthResponse(BaseModel):
    status: str
    service: str
    version: str