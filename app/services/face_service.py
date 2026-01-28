# app/services/face_service.py
import face_recognition
import numpy as np
from typing import List, Tuple, Optional
from fastapi import HTTPException

from app.utils.config import settings
from app.models.schemas import (
    FaceLocation, BatchMatchResult, MultipleFaceData
)

class FaceRecognitionService:
    """Service for face recognition operations"""
    
    @staticmethod
    def extract_embedding(img: np.ndarray) -> List[float]:
        """
        Trích xuất embedding (đặc trưng) khuôn mặt từ ảnh
        - Chỉ chấp nhận ảnh có đúng 1 khuôn mặt
        - Trả về danh sách 128 giá trị đại diện cho đặc trưng khuôn mặt
        
        Args:
            img (np.ndarray): Ảnh đầu vào (numpy array)
            
        Returns:
            List[float]: Danh sách 128 giá trị embedding
            
        Raises:
            HTTPException: Nếu không tìm thấy khuôn mặt hoặc nhiều hơn 1 khuôn mặt
        """
        face_encodings = face_recognition.face_encodings(img)
        
        if len(face_encodings) == 0:
            raise HTTPException(
                status_code=400,
                detail="Không tìm thấy khuôn mặt trong ảnh"
            )
        
        if len(face_encodings) > 1:
            raise HTTPException(
                status_code=400,
                detail="Phát hiện nhiều hơn 1 khuôn mặt. Vui lòng chụp lại với 1 người duy nhất."
            )
        
        return face_encodings[0].tolist()
    
    @staticmethod
    def extract_multiple_embeddings(img: np.ndarray) -> Tuple[List[np.ndarray], List[Tuple]]:
        """
        Trích xuất embeddings của tất cả khuôn mặt có trong ảnh
        - Phát hiện vị trí của tất cả khuôn mặt
        - Trích xuất embedding cho mỗi khuôn mặt
        
        Args:
            img (np.ndarray): Ảnh đầu vào (numpy array)
            
        Returns:
            Tuple[List[np.ndarray], List[Tuple]]: 
                - Danh sách embeddings của các khuôn mặt
                - Danh sách vị trí (top, right, bottom, left) của các khuôn mặt
                
        Raises:
            HTTPException: Nếu không tìm thấy khuôn mặt nào trong ảnh
        """
        face_locations = face_recognition.face_locations(img)
        face_encodings = face_recognition.face_encodings(img, face_locations)
        
        if len(face_encodings) == 0:
            raise HTTPException(
                status_code=400,
                detail="Không tìm thấy khuôn mặt trong ảnh"
            )
        
        return face_encodings, face_locations
    
    @staticmethod
    def compare_embeddings(
        embedding1: List[float],
        embedding2: List[float],
        tolerance: float = None
    ) -> Tuple[float, float, bool]:
        """
        So sánh hai embedding khuôn mặt
        - Tính khoảng cách Euclidean giữa 2 embedding
        - Chuyển đổi thành độ chính xác (accuracy) là phần trăm
        - Xác định có khớp hay không dựa vào tolerance
        
        Args:
            embedding1 (List[float]): Embedding khuôn mặt thứ nhất
            embedding2 (List[float]): Embedding khuôn mặt thứ hai
            tolerance (float, optional): Ngưỡng chấp nhận (mặc định từ config)
            
        Returns:
            Tuple[float, float, bool]: 
                - distance: Khoảng cách giữa 2 embedding (0-1)
                - accuracy: Độ chính xác (0-100%)
                - matched: True nếu khớp, False nếu không khớp
        """
        if tolerance is None:
            tolerance = settings.DEFAULT_TOLERANCE
        
        arr1 = np.array(embedding1)
        arr2 = np.array(embedding2)
        
        distance = face_recognition.face_distance([arr1], arr2)[0]
        accuracy = (1 - distance) * 100
        matched = distance <= tolerance
        
        return float(distance), float(accuracy), matched
    
    @staticmethod
    def batch_compare(
        target_embedding: np.ndarray,
        registered_embeddings: List[dict],
        tolerance: float = None
    ) -> List[BatchMatchResult]:
        """
        So sánh một embedding khuôn mặt với nhiều embedding đã đăng ký
        - Tính độ tương đồng giữa khuôn mặt đầu vào với các khuôn mặt trong CSDL
        - Trả về danh sách những khuôn mặt khớp, sắp xếp theo độ chính xác
        
        Args:
            target_embedding (np.ndarray): Embedding khuôn mặt cần so sánh
            registered_embeddings (List[dict]): Danh sách khuôn mặt đã đăng ký
                                                 (mỗi item có 'userId' và 'embedding')
            tolerance (float, optional): Ngưỡng chấp nhận (mặc định từ config)
            
        Returns:
            List[BatchMatchResult]: Danh sách khuôn mặt khớp, sắp xếp theo độ chính xác giảm dần
        """
        if tolerance is None:
            tolerance = settings.DEFAULT_TOLERANCE
        
        results = []
        for item in registered_embeddings:
            user_id = item.get('userId')
            registered_emb = np.array(item.get('embedding'))
            
            distance = face_recognition.face_distance(
                [registered_emb],
                target_embedding
            )[0]
            
            accuracy = (1 - distance) * 100
            
            if distance <= tolerance:
                results.append(BatchMatchResult(
                    userId=user_id,
                    accuracy=round(accuracy, 2),
                    distance=round(float(distance), 4)
                ))
        
        # Sort by accuracy (highest first)
        results.sort(key=lambda x: x.accuracy, reverse=True)
        return results
    
    @staticmethod
    def detect_faces(img: np.ndarray) -> List[Tuple]:
        """
        Phát hiện vị trí tất cả khuôn mặt trong ảnh
        - Tìm tất cả khuôn mặt có trong ảnh
        - Trả về tọa độ mỗi khuôn mặt (top, right, bottom, left)
        
        Args:
            img (np.ndarray): Ảnh đầu vào (numpy array)
            
        Returns:
            List[Tuple]: Danh sách tọa độ của các khuôn mặt
                        Mỗi tuple có dạng (top, right, bottom, left)
        """
        return face_recognition.face_locations(img)
    
    @staticmethod
    def get_face_landmarks(img: np.ndarray) -> dict:
        """
        Phát hiện các điểm đặc trưng trên khuôn mặt (68 điểm)
        - Xác định 68 điểm trên khuôn mặt (mắt, mũi, miệng, cằm, v.v.)
        - Chỉ chấp nhận ảnh có đúng 1 khuôn mặt
        
        Args:
            img (np.ndarray): Ảnh đầu vào (numpy array)
            
        Returns:
            dict: Từ điển chứa 68 điểm đặc trưng:
                  - chin, left_eyebrow, right_eyebrow, nose_bridge, nose_tip
                  - left_eye, right_eye, top_lip, bottom_lip
                  
        Raises:
            HTTPException: Nếu không tìm thấy khuôn mặt
        """
        face_landmarks_list = face_recognition.face_landmarks(img)
        
        if len(face_landmarks_list) == 0:
            raise HTTPException(
                status_code=400,
                detail="Không tìm thấy khuôn mặt"
            )
        
        return face_landmarks_list[0]