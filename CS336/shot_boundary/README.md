# Shot Boundary Detection API

API sử dụng TransNetV2 để phát hiện ranh giới shot (shot boundary detection) trong video.

## 🚀 Tính năng

- **Phân tích video từ URL**: Tải video từ link và phân tích tự động
- **Phân tích video local**: Hỗ trợ phân tích file video có sẵn 
- **Kết quả chi tiết**: Trả về danh sách scenes với thông tin đầy đủ
- **Thống kê tổng quan**: Cung cấp insights về video
- **RESTful API**: Dễ dàng tích hợp với các ứng dụng khác

## 📋 Yêu cầu hệ thống

- Python 3.11+
- FFmpeg (được cài tự động qua conda)
- RAM: Tối thiểu 4GB, khuyến nghị 8GB+
- Dung lượng: ~2GB cho dependencies

## ⚙️ Cài đặt

### 1. Clone repository
```bash
git clone <repository-url>
cd shot_boundary
```

### 2. Tạo môi trường ảo
```bash
# Sử dụng conda (khuyến nghị)
conda create -n shot_boundary python=3.11 -y
conda activate shot_boundary

# Hoặc sử dụng venv
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate     # Windows
```

### 3. Cài đặt dependencies
```bash
pip install -r requirements.txt
```

### 4. Cài đặt FFmpeg
```bash
# Với conda (khuyến nghị)
conda install ffmpeg -c conda-forge -y

# Hoặc với system package manager
# Ubuntu/Debian: sudo apt install ffmpeg
# Windows: choco install ffmpeg
# MacOS: brew install ffmpeg
```

### 5. Tải TransNetV2 weights
Weights đã được tải sẵn trong thư mục `TransNetV2/inference/transnetv2-weights/`

## 🏃‍♂️ Chạy server

```bash
# Cách 1: Chạy trực tiếp
python main.py

# Cách 2: Sử dụng uvicorn
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Cách 3: Với environment variables
uvicorn main:app --env-file .env --reload
```

Server sẽ chạy tại: http://localhost:8000

## 📖 API Documentation

Sau khi chạy server, truy cập:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔧 Sử dụng API

### 1. Health Check
```bash
GET /health
```

### 2. Phân tích video từ URL
```bash
POST /analyze_video
Content-Type: application/json

{
    "video_url": "https://example.com/video.mp4",
    "fps": 30
}
```

### 3. Phân tích video local
```bash
POST /analyze_local_video?video_path=/path/to/video.mp4&fps=30
```

### Response Example
```json
{
    "success": true,
    "message": "Video đã được phân tích thành công",
    "video_info": {
        "total_frames": 8256,
        "fps": 30,
        "duration": 275.2,
        "resolution": "48x27"
    },
    "scenes": [
        {
            "scene_id": 1,
            "start_frame": 0,
            "end_frame": 20,
            "start_time": 0.0,
            "end_time": 0.67,
            "duration": 0.67,
            "frame_count": 21
        }
    ],
    "statistics": {
        "total_scenes": 104,
        "total_frames": 8256,
        "total_duration": 275.2,
        "fps": 30,
        "avg_scene_duration": 2.65,
        "shortest_scene": 0.40,
        "longest_scene": 10.63,
        "scenes_distribution": {
            "short_scenes_1s": 4,
            "medium_scenes_1_3s": 74,
            "long_scenes_3s": 26
        }
    }
}
```

## 🧪 Testing

```bash
# Cài đặt test dependencies
pip install pytest pytest-asyncio httpx

# Chạy tests
pytest tests/

# Test với coverage
pytest --cov=main tests/
```

## 🐳 Docker Deployment

```bash
# Build image
docker build -t shot-boundary-api .

# Run container
docker run -p 8000:8000 shot-boundary-api
```

## 📝 Development

### Environment Variables
Copy `.env.example` to `.env` và điều chỉnh các giá trị:

```bash
cp .env.example .env
```

### Code Structure
```
├── main.py                 # FastAPI application
├── requirements.txt        # Python dependencies
├── .env.example           # Environment configuration
├── TransNetV2/            # TransNetV2 model
│   └── inference/
├── data/                  # Test videos
├── tests/                 # Unit tests
└── README.md             # Documentation
```

## 🚨 Troubleshooting

### 1. Import Error TransNetV2
```bash
# Kiểm tra đường dẫn
ls TransNetV2/inference/transnetv2.py

# Kiểm tra weights
ls TransNetV2/inference/transnetv2-weights/
```

### 2. FFmpeg Error
```bash
# Kiểm tra FFmpeg
ffmpeg -version

# Cài đặt lại nếu cần
conda install ffmpeg -c conda-forge -y
```

### 3. Memory Issues
- Giảm batch size trong TransNetV2
- Sử dụng máy có RAM lớn hơn
- Xử lý video ngắn hơn

## 📄 License

MIT License - xem file LICENSE để biết thêm chi tiết.

## 🤝 Contributing

1. Fork repository
2. Tạo feature branch
3. Commit changes
4. Push to branch
5. Create Pull Request

## 📧 Support

Nếu gặp vấn đề, vui lòng tạo issue trên GitHub repository.