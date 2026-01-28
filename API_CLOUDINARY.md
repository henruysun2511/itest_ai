# API với Cloudinary URL

## Tổng quan

API hiện hỗ trợ nhận **URL ảnh từ Cloudinary** (hoặc bất kỳ storage nào) thay vì upload file trực tiếp.

Tất cả endpoints file upload cũ vẫn hoạt động bình thường (backward compatible).

---

## Endpoints Mới (URL-based)

### 1. Trích xuất Embedding từ URL

**POST** `/api/embedding/extract-from-url`

```json
{
  "image_url": "https://res.cloudinary.com/.../image.jpg"
}
```

**Response:**

```json
{
  "success": true,
  "embedding": [0.123, -0.456, ...], // 128 giá trị
  "dimensions": 128
}
```

---

### 2. Trích xuất Nhiều Embeddings từ URL

**POST** `/api/embedding/extract-multiple-from-url`

```json
{
  "image_url": "https://res.cloudinary.com/.../group-photo.jpg"
}
```

**Response:**

```json
{
  "success": true,
  "faces_count": 3,
  "faces": [
    {
      "face_id": 0,
      "embedding": [...],
      "location": {
        "top": 100,
        "right": 250,
        "bottom": 300,
        "left": 150
      }
    }
  ]
}
```

---

### 3. So sánh Embedding với URL

**POST** `/api/embedding/compare-from-url`

```json
{
  "image_url": "https://res.cloudinary.com/.../user-photo.jpg",
  "registered_embedding": [0.123, -0.456, ...],
  "tolerance": 0.6
}
```

**Response:**

```json
{
  "success": true,
  "matched": true,
  "accuracy": 89.5,
  "distance": 0.105,
  "tolerance": 0.6,
  "message": "Khớp"
}
```

---

### 4. So sánh với Nhiều Embeddings (Batch)

**POST** `/api/embedding/batch-compare-from-url`

```json
{
  "image_url": "https://res.cloudinary.com/.../check-in.jpg",
  "embeddings": [
    {
      "userId": "user123",
      "embedding": [...]
    },
    {
      "userId": "user456",
      "embedding": [...]
    }
  ],
  "tolerance": 0.6
}
```

**Response:**

```json
{
  "success": true,
  "matches": [
    {
      "userId": "user123",
      "accuracy": 92.5,
      "distance": 0.075
    }
  ],
  "best_match": {
    "userId": "user123",
    "accuracy": 92.5,
    "distance": 0.075
  },
  "total_compared": 2,
  "total_matched": 1
}
```

---

### 5. Phát hiện Khuôn mặt từ URL

**POST** `/api/face/detect-from-url?return_face_images=false`

```json
{
  "image_url": "https://res.cloudinary.com/.../people.jpg"
}
```

**Response:**

```json
{
  "success": true,
  "faces_count": 2,
  "faces": [
    {
      "face_id": 0,
      "location": {
        "top": 120,
        "right": 280,
        "bottom": 350,
        "left": 150
      },
      "width": 130,
      "height": 230
    }
  ],
  "message": "Phát hiện 2 khuôn mặt"
}
```

---

### 6. Kiểm tra Chất lượng Ảnh từ URL

**POST** `/api/quality/check-from-url`

```json
{
  "image_url": "https://res.cloudinary.com/.../selfie.jpg"
}
```

**Response:**

```json
{
  "success": true,
  "quality": "good",
  "can_use": true,
  "metrics": {
    "faces_count": 1,
    "face_size_ratio": 0.15,
    "brightness": 120.5,
    "sharpness": 350.2
  },
  "issues": [],
  "warnings": [],
  "recommendation": "OK"
}
```

---

## Luồng Hoạt động Với Frontend

### Luồng 1: Đăng ký khuôn mặt mới

```
1. FE upload ảnh lên Cloudinary
2. Cloudinary trả về URL
3. FE gọi: POST /api/embedding/extract-from-url
   Body: { "image_url": "..." }
4. BE trả về embedding (128 số)
5. FE lưu embedding + userId vào database
```

### Luồng 2: Nhận diện khuôn mặt (Check-in)

```
1. FE upload ảnh lên Cloudinary
2. Cloudinary trả về URL
3. FE lấy danh sách embeddings từ database
4. FE gọi: POST /api/embedding/batch-compare-from-url
   Body: {
     "image_url": "...",
     "embeddings": [...],
     "tolerance": 0.6
   }
5. BE so sánh và trả về kết quả khớp
6. FE hiển thị người được nhận diện
```

### Luồng 3: Kiểm tra chất lượng trước khi lưu

```
1. FE upload ảnh lên Cloudinary
2. Cloudinary trả về URL
3. FE gọi: POST /api/quality/check-from-url
   Body: { "image_url": "..." }
4. Nếu can_use = true: tiếp tục trích xuất embedding
   Nếu can_use = false: yêu cầu chụp lại
```

---

## Ưu điểm

✅ **Giảm tải cho server**: BE không cần lưu file tạm  
✅ **Tốc độ**: Tận dụng CDN của Cloudinary  
✅ **Bảo mật**: URL có thể có chữ ký và expire time  
✅ **Dễ scale**: Không lo dung lượng disk trên server

---

## Lưu ý

- Đảm bảo URL Cloudinary **public** hoặc có **signed URL**
- API có **timeout 10 giây** khi tải ảnh từ URL
- Nếu URL không hợp lệ hoặc ảnh lỗi, sẽ trả về lỗi 400

---

## Endpoints Cũ (File Upload) - Vẫn hoạt động

```
POST /api/embedding/extract (FormData)
POST /api/embedding/extract-multiple (FormData)
POST /api/embedding/compare (FormData)
POST /api/embedding/batch-compare (FormData)
POST /api/face/detect (FormData)
POST /api/quality/check (FormData)
```

Các endpoint này vẫn có thể sử dụng nếu FE muốn upload file trực tiếp.
