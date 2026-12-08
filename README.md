# Face Recognition API

API nhận diện khuôn mặt được xây dựng bằng FastAPI và thư viện face_recognition.

## Tính năng

- ✨ Phát hiện khuôn mặt trong ảnh
- 🔍 Nhận diện khuôn mặt từ cơ sở dữ liệu người quen
- 🔄 So sánh hai khuôn mặt
- 📸 Thêm khuôn mặt mới vào cơ sở dữ liệu
- 🎯 API RESTful hoàn chỉnh

## Cài đặt

### 1. Tạo Virtual Environment

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 2. Cài đặt Dependencies

```bash
pip install -r requirements.txt
```

### 3. Cấu hình

Tạo file `.env` (đã có mẫu) và điều chỉnh các giá trị nếu cần.

### 4. Chạy Server

```bash
python -m uvicorn main:app --reload
```

Server sẽ chạy tại `http://localhost:8000`

## API Endpoints

### Health Check

```
GET /api/faces/health
```

### Phát hiện khuôn mặt

```
POST /api/faces/detect
```

Upload ảnh để phát hiện tất cả khuôn mặt trong ảnh.

**Response:**

```json
{
  "success": true,
  "message": "Found 2 face(s)",
  "faces_count": 2,
  "faces": [
    {
      "top": 100,
      "right": 200,
      "bottom": 300,
      "left": 100,
      "width": 100,
      "height": 200
    }
  ]
}
```

### Nhận diện khuôn mặt

```
POST /api/faces/recognize
```

Upload ảnh để nhận diện khuôn mặt từ cơ sở dữ liệu người quen.

**Response:**

```json
{
  "success": true,
  "message": "Face recognition completed",
  "matched": true,
  "person_name": "John Doe",
  "confidence": 0.95
}
```

### So sánh hai khuôn mặt

```
POST /api/faces/compare
```

Upload hai ảnh để so sánh xem chúng có phải cùng một người hay không.

**Response:**

```json
{
  "success": true,
  "message": "Comparison completed",
  "match": true,
  "confidence": 0.92,
  "distance": 0.08
}
```

### Thêm khuôn mặt mới

```
POST /api/faces/add-face/{person_name}
```

Thêm một khuôn mặt mới vào cơ sở dữ liệu cho một người.

**Parameters:**

- `person_name`: Tên của người (sẽ tạo thư mục với tên này)
- `file`: Ảnh chứa khuôn mặt

**Response:**

```json
{
  "success": true,
  "message": "Face added for John Doe"
}
```

## Cấu trúc Thư mục

```
face-recognition-api/
├── app/
│   ├── models/
│   │   └── schemas.py       # Pydantic schemas
│   ├── routes/
│   │   └── face_routes.py   # API endpoints
│   ├── services/
│   │   ├── face_service.py  # Face recognition logic
│   │   └── file_service.py  # File operations
│   └── utils/
│       └── config.py        # Configuration
├── data/
│   ├── uploads/             # Uploaded files
│   └── known_faces/         # Known faces database
├── main.py                  # FastAPI app
├── requirements.txt         # Dependencies
├── .env                     # Environment variables
└── README.md
```

## Cách sử dụng

### 1. Thêm khuôn mặt vào cơ sở dữ liệu

```bash
curl -X POST "http://localhost:8000/api/faces/add-face/John%20Doe" \
  -F "file=@path/to/image.jpg"
```

### 2. Nhận diện khuôn mặt

```bash
curl -X POST "http://localhost:8000/api/faces/recognize" \
  -F "file=@path/to/test_image.jpg"
```

### 3. Phát hiện khuôn mặt

```bash
curl -X POST "http://localhost:8000/api/faces/detect" \
  -F "file=@path/to/image.jpg"
```

## Tham số Cấu hình

| Tham số       | Giải thích                  | Giá trị mặc định |
| ------------- | --------------------------- | ---------------- |
| TOLERANCE     | Độ nhạy của nhận diện (0-1) | 0.6              |
| MODEL         | Model phát hiện (hog/cnn)   | hog              |
| MAX_FILE_SIZE | Kích thước file tối đa      | 10MB             |

## Lưu ý

- Model `hog` nhanh nhưng kém chính xác hơn
- Model `cnn` chính xác hơn nhưng yêu cầu GPU
- Cần ít nhất 1-2 ảnh cho mỗi người để có kết quả tốt nhất
- Hạ thấp TOLERANCE để tăng độ chính xác nhưng có thể bỏ lỡ mặt

## Phát triển thêm

### Cải tiến có thể có:

- [ ] Database để lưu thông tin người
- [ ] Authentication và Authorization
- [ ] Logging và monitoring
- [ ] Caching cho encodings
- [ ] Real-time video stream processing
- [ ] WebSocket support
- [ ] Docker support

# Api_Face

# itest_ai
