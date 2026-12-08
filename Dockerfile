FROM python:3.11-slim

WORKDIR /app

# Cài đặt các công cụ hệ thống (Đã thay thế libatlas-base-dev bằng libopenblas-dev)
RUN apt-get update && apt-get install -y \
    build-essential \
    cmake \
    pkg-config \
    libx11-dev \
    libopenblas-dev \
    liblapack-dev \
    libgtk-3-dev \
    libboost-python-dev \
    && rm -rf /var/lib/apt/lists/*

# Nâng cấp pip
RUN pip install --no-cache-dir --upgrade pip

# Cài đặt dlib trước (Bước này sẽ mất khoảng 10-15 phút, hãy kiên nhẫn nhé)
RUN pip install --no-cache-dir dlib==19.24.1

# Cài đặt các requirements còn lại
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Tạo thư mục dữ liệu
RUN mkdir -p data/uploads data/known_faces

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]