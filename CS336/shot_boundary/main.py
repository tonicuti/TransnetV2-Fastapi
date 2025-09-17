# FastAPI Backend cho Shot Boundary Detection với TransNetV2

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl
from typing import List, Dict, Any
import os
import sys
import requests
import tempfile
import uuid
from pathlib import Path
import logging

# Thêm đường dẫn TransNetV2
sys.path.append('TransNetV2/inference')

try:
    from transnetv2 import TransNetV2
except ImportError:
    print("Không thể import TransNetV2. Vui lòng kiểm tra đường dẫn.")
    sys.exit(1)

# Cấu hình logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Khởi tạo FastAPI app
app = FastAPI(
    title="Shot Boundary Detection API",
    description="API sử dụng TransNetV2 để phát hiện ranh giới shot trong video",
    version="1.0.0"
)

# Cấu hình CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class VideoRequest(BaseModel):
    video_url: HttpUrl
    fps: int = 30  # Frame rate mặc định
    
class Scene(BaseModel):
    scene_id: int
    start_frame: int
    end_frame: int
    start_time: float  # Thời gian bắt đầu (giây)
    end_time: float    # Thời gian kết thúc (giây)
    duration: float    # Độ dài (giây)
    frame_count: int   # Số frames

class VideoAnalysisResponse(BaseModel):
    success: bool
    message: str
    video_info: Dict[str, Any]
    scenes: List[Scene]
    statistics: Dict[str, Any]

class ErrorResponse(BaseModel):
    success: bool
    error: str
    message: str

# Global TransNetV2 model
model = None

def initialize_model():
    """Khởi tạo TransNetV2 model"""
    global model
    try:
        logger.info("Đang khởi tạo TransNetV2 model...")
        model = TransNetV2()
        logger.info("TransNetV2 model đã được khởi tạo thành công!")
        return True
    except Exception as e:
        logger.error(f"Lỗi khi khởi tạo TransNetV2: {str(e)}")
        return False

def download_video(url: str, temp_dir: str) -> str:
    """Tải video từ URL"""
    try:
        logger.info(f"Đang tải video từ: {url}")
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        # Tạo tên file tạm thời
        file_extension = Path(url).suffix or '.mp4'
        temp_filename = f"{uuid.uuid4()}{file_extension}"
        temp_filepath = os.path.join(temp_dir, temp_filename)
        
        # Tải và lưu file
        with open(temp_filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        logger.info(f"Video đã được tải xuống: {temp_filepath}")
        return temp_filepath
        
    except Exception as e:
        logger.error(f"Lỗi khi tải video: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Không thể tải video: {str(e)}")

def analyze_video(video_path: str, fps: int = 30) -> Dict[str, Any]:
    """Phân tích video bằng TransNetV2"""
    try:
        global model
        if model is None:
            raise HTTPException(status_code=500, detail="TransNetV2 model chưa được khởi tạo")
        
        logger.info(f"Đang phân tích video: {video_path}")
        
        # Chạy TransNetV2
        video_frames, single_frame_predictions, all_frame_predictions = model.predict_video(video_path)
        
        # Chuyển đổi predictions thành scenes
        scenes_data = model.predictions_to_scenes(single_frame_predictions)
        
        # Tạo danh sách scenes với thông tin chi tiết
        scenes = []
        for i, (start_frame, end_frame) in enumerate(scenes_data):
            start_time = start_frame / fps
            end_time = end_frame / fps
            duration = (end_frame - start_frame + 1) / fps
            frame_count = end_frame - start_frame + 1
            
            scene = Scene(
                scene_id=i + 1,
                start_frame=start_frame,
                end_frame=end_frame,
                start_time=round(start_time, 2),
                end_time=round(end_time, 2),
                duration=round(duration, 2),
                frame_count=frame_count
            )
            scenes.append(scene)
        
        # Thống kê
        total_frames = len(video_frames)
        total_duration = total_frames / fps
        durations = [scene.duration for scene in scenes]
        
        statistics = {
            "total_scenes": len(scenes),
            "total_frames": total_frames,
            "total_duration": round(total_duration, 2),
            "fps": fps,
            "avg_scene_duration": round(sum(durations) / len(durations), 2) if durations else 0,
            "shortest_scene": round(min(durations), 2) if durations else 0,
            "longest_scene": round(max(durations), 2) if durations else 0,
            "scenes_distribution": {
                "short_scenes_1s": len([d for d in durations if d <= 1.0]),
                "medium_scenes_1_3s": len([d for d in durations if 1.0 < d <= 3.0]),
                "long_scenes_3s": len([d for d in durations if d > 3.0])
            }
        }
        
        video_info = {
            "total_frames": total_frames,
            "fps": fps,
            "duration": round(total_duration, 2),
            "resolution": "48x27"  # TransNetV2 sử dụng resolution này
        }
        
        logger.info(f"Phân tích hoàn tất: {len(scenes)} scenes được phát hiện")
        
        return {
            "scenes": scenes,
            "statistics": statistics,
            "video_info": video_info
        }
        
    except Exception as e:
        logger.error(f"Lỗi khi phân tích video: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Lỗi phân tích video: {str(e)}")

def cleanup_temp_file(filepath: str):
    """Xóa file tạm thời"""
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
            logger.info(f"Đã xóa file tạm thời: {filepath}")
    except Exception as e:
        logger.error(f"Lỗi khi xóa file tạm thời: {str(e)}")

# API Endpoints

@app.on_event("startup")
async def startup_event():
    """Khởi tạo model khi start app"""
    success = initialize_model()
    if not success:
        logger.error("Không thể khởi tạo TransNetV2 model")
        raise Exception("Model initialization failed")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Shot Boundary Detection API",
        "status": "active",
        "model_loaded": model is not None
    }

@app.get("/health")
async def health_check():
    """Kiểm tra trạng thái API"""
    return {
        "status": "healthy",
        "model_status": "loaded" if model is not None else "not_loaded"
    }

@app.post("/analyze-video", response_model=VideoAnalysisResponse)
async def analyze_video_endpoint(
    request: VideoRequest,
    background_tasks: BackgroundTasks
):
    """
    Phân tích video và trả về danh sách scenes
    
    Args:
        request: VideoRequest chứa URL video và FPS
        
    Returns:
        VideoAnalysisResponse chứa danh sách scenes và thống kê
    """
    temp_filepath = None
    
    try:
        # Tạo thư mục tạm thời
        temp_dir = tempfile.mkdtemp()
        
        # Tải video
        temp_filepath = download_video(str(request.video_url), temp_dir)
        
        # Phân tích video
        result = analyze_video(temp_filepath, request.fps)
        
        # Thêm task xóa file tạm thời vào background
        background_tasks.add_task(cleanup_temp_file, temp_filepath)
        
        return VideoAnalysisResponse(
            success=True,
            message="Video đã được phân tích thành công",
            video_info=result["video_info"],
            scenes=result["scenes"],
            statistics=result["statistics"]
        )
        
    except HTTPException:
        # Cleanup nếu có lỗi
        if temp_filepath:
            cleanup_temp_file(temp_filepath)
        raise
    except Exception as e:
        # Cleanup nếu có lỗi
        if temp_filepath:
            cleanup_temp_file(temp_filepath)
        logger.error(f"Lỗi không xác định: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Lỗi server: {str(e)}")

@app.post("/analyze-local-video")
async def analyze_local_video_endpoint(video_path: str, fps: int = 30):
    """
    Phân tích video local (cho testing)
    
    Args:
        video_path: Đường dẫn đến file video local
        fps: Frame rate (mặc định 30)
        
    Returns:
        Kết quả phân tích video
    """
    try:
        if not os.path.exists(video_path):
            raise HTTPException(status_code=404, detail="File video không tồn tại")
        
        result = analyze_video(video_path, fps)
        
        return VideoAnalysisResponse(
            success=True,
            message="Video local đã được phân tích thành công",
            video_info=result["video_info"],
            scenes=result["scenes"],
            statistics=result["statistics"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Lỗi khi phân tích video local: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Lỗi server: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    
    # Chạy server
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )