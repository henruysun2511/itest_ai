# app/utils/helpers.py
import base64
import numpy as np
from PIL import Image
import io
import requests
from fastapi import HTTPException, UploadFile

async def read_image_from_url(url: str) -> np.ndarray:
    """
    Tải ảnh từ URL (Cloudinary, S3, v.v.) và chuyển thành numpy array
    
    Args:
        url (str): URL của ảnh
        
    Returns:
        np.ndarray: Ảnh dạng numpy array
        
    Raises:
        HTTPException: Nếu không thể tải hoặc đọc ảnh
    """
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return read_image_bytes(response.content)
    except requests.RequestException as e:
        raise HTTPException(status_code=400, detail=f"Không thể tải ảnh từ URL: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Lỗi xử lý ảnh: {str(e)}")

async def read_image_file(image: UploadFile) -> np.ndarray:
    """Read uploaded image file and convert to numpy array"""
    try:
        contents = await image.read()
        return read_image_bytes(contents)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error reading image: {str(e)}")

def read_image_bytes(contents: bytes) -> np.ndarray:
    """Convert bytes to numpy array"""
    import face_recognition
    try:
        return face_recognition.load_image_file(io.BytesIO(contents))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid image format: {str(e)}")

def base64_to_image(base64_string: str) -> np.ndarray:
    """Convert base64 string to numpy array"""
    try:
        # Remove data URL prefix if exists
        if ',' in base64_string:
            base64_string = base64_string.split(',')[1]
        
        img_data = base64.b64decode(base64_string)
        img = Image.open(io.BytesIO(img_data))
        return np.array(img)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid base64 image: {str(e)}")

def image_to_base64(img_array: np.ndarray) -> str:
    """Convert numpy array to base64 string"""
    try:
        img = Image.fromarray(img_array)
        buffer = io.BytesIO()
        img.save(buffer, format="JPEG")
        return base64.b64encode(buffer.getvalue()).decode()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error converting image: {str(e)}")

def calculate_accuracy(distance: float) -> float:
    """Calculate accuracy percentage from distance"""
    return (1 - distance) * 100

def determine_confidence(accuracy: float) -> str:
    """Determine confidence level from accuracy"""
    if accuracy >= 90:
        return "very_high"
    elif accuracy >= 80:
        return "high"
    elif accuracy >= 70:
        return "medium"
    elif accuracy >= 60:
        return "low"
    else:
        return "very_low"

def validate_image_file(file: UploadFile, max_size: int = 10 * 1024 * 1024):
    """Validate uploaded image file"""
    # Check content type
    if file.content_type not in ["image/jpeg", "image/png", "image/jpg"]:
        raise HTTPException(
            status_code=400, 
            detail="Only JPEG and PNG images are allowed"
        )
    
    # Note: size check would need to read the file first
    # For now, we'll handle this in the service layer