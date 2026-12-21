"""
项目配置文件
"""
import os

# API配置
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")

# 视频处理配置
SUPPORTED_FORMATS = ['mp4', 'avi', 'mov', 'mkv']
MAX_VIDEO_DURATION = 3600  # 最大视频时长（秒）

# 字幕配置
DEFAULT_FONT_SIZE = 24
DEFAULT_FONT_COLOR = (255, 255, 255)  # 白色

# 上传目录
UPLOAD_FOLDER = "uploads"
EXPORT_FOLDER = "exports"
