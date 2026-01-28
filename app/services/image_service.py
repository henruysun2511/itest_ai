# app/services/image_service.py
import cv2
import numpy as np
from typing import Tuple, List

class ImageQualityService:
    """Dịch vụ đánh giá chất lượng ảnh cho nhận dạng khuôn mặt"""
    
    @staticmethod
    def check_quality(img: np.ndarray, face_locations: List[Tuple]) -> dict:
        """
        Kiểm tra chất lượng ảnh cho nhận dạng khuôn mặt
        - Phát hiện vị trí khuôn mặt và số lượng
        - Phân tích độ sáng của ảnh
        - Kiểm tra độ sắc nét (tính mờ của ảnh)
        - Đánh giá kích thước khuôn mặt so với ảnh
        
        Args:
            img (np.ndarray): Ảnh đầu vào (numpy array)
            face_locations (List[Tuple]): Danh sách vị trí khuôn mặt (top, right, bottom, left)
            
        Returns:
            dict: Thông tin chi tiết về chất lượng ảnh
                - quality: "good" (tốt), "fair" (trung bình), hoặc "poor" (kém)
                - can_use: True nếu có thể sử dụng, False nếu không
                - metrics: Các thước đo (số khuôn mặt, tỷ lệ kích thước, độ sáng, độ sắc nét)
                - issues: Danh sách vấn đề cần khắc phục
                - warnings: Danh sách cảnh báo
                - recommendation: Gợi ý cải thiện ảnh
        """
        gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
        
        issues = []
        warnings = []
        
        # Check if faces detected
        if len(face_locations) == 0:
            return {
                "quality": "poor",
                "can_use": False,
                "issues": ["Không tìm thấy khuôn mặt"],
                "metrics": {}
            }
        
        # Check multiple faces
        if len(face_locations) > 1:
            issues.append(f"Phát hiện {len(face_locations)} khuôn mặt. Chỉ nên có 1 người.")
        
        # Analyze first face
        top, right, bottom, left = face_locations[0]
        face_width = right - left
        face_height = bottom - top
        face_area = face_width * face_height
        image_area = img.shape[0] * img.shape[1]
        face_ratio = face_area / image_area
        
        # Check face size
        if face_ratio < 0.05:
            issues.append("Khuôn mặt quá nhỏ. Hãy đến gần camera hơn.")
        elif face_ratio < 0.1:
            warnings.append("Khuôn mặt hơi nhỏ. Nên đến gần hơn một chút.")
        
        # Check brightness
        mean_brightness = float(np.mean(gray))
        if mean_brightness < 50:
            issues.append("Ảnh quá tối. Cần thêm ánh sáng.")
        elif mean_brightness > 200:
            issues.append("Ảnh quá sáng. Giảm ánh sáng.")
        elif mean_brightness < 80:
            warnings.append("Ảnh hơi tối.")
        elif mean_brightness > 180:
            warnings.append("Ảnh hơi sáng.")
        
        # Check sharpness (Laplacian variance)
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        sharpness = float(laplacian.var())
        
        if sharpness < 100:
            issues.append("Ảnh bị mờ. Hãy giữ camera đứng yên.")
        elif sharpness < 200:
            warnings.append("Ảnh hơi mờ.")
        
        # Determine overall quality
        if issues:
            quality = "poor"
            can_use = False
        elif warnings:
            quality = "fair"
            can_use = True
        else:
            quality = "good"
            can_use = True
        
        return {
            "quality": quality,
            "can_use": can_use,
            "metrics": {
                "faces_count": len(face_locations),
                "face_size_ratio": round(face_ratio, 4),
                "brightness": round(mean_brightness, 2),
                "sharpness": round(sharpness, 2)
            },
            "issues": issues,
            "warnings": warnings,
            "recommendation": "OK" if can_use and not warnings else (
                warnings[0] if warnings else issues[0] if issues else "OK"
            )
        }