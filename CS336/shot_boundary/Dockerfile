# Dockerfile for Shot Boundary Detection API

FROM python:3.11-slim

# Thiết lập working directory
WORKDIR /app

# Cài đặt system dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg \
    wget \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements file
COPY requirements.txt .

# Cài đặt Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Tạo thư mục temp
RUN mkdir -p /tmp/video_processing

# Expose port
EXPOSE 8000

# Environment variables
ENV PYTHONPATH=/app
ENV TEMP_DIR=/tmp/video_processing

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Run application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]