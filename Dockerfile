# 基础镜像：干净的 Python 3.10 环境（固定 bookworm=Debian 12，国内镜像源同步最完整）
FROM python:3.10-slim-bookworm

# 先把 apt 源换成国内镜像（官方源 deb.debian.org 国内访问不稳定），再安装系统级依赖：
# - ffmpeg            视频处理/字幕烧录必需
# - fonts-noto-cjk    中文字体（烧录中文 subtitles 时否则显示为方块）
# - fontconfig        ffmpeg subtitles 滤镜查找字体必需
# - libgl1 / libglib2.0-0  opencv-python 在 slim 镜像中的运行时依赖
RUN set -eux; \
    if [ -f /etc/apt/sources.list.d/debian.sources ]; then \
        sed -i 's@deb.debian.org@mirrors.aliyun.com@g; s@security.debian.org@mirrors.aliyun.com@g' /etc/apt/sources.list.d/debian.sources; \
    fi; \
    if [ -f /etc/apt/sources.list ]; then \
        sed -i 's@deb.debian.org@mirrors.aliyun.com@g; s@security.debian.org@mirrors.aliyun.com@g' /etc/apt/sources.list; \
    fi; \
    apt-get update && apt-get install -y --no-install-recommends \
        ffmpeg \
        fonts-noto-cjk \
        fontconfig \
        libgl1 \
        libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# 设置容器内工作目录（对应项目"以仓库根为 cwd"的约定）
WORKDIR /app

# 先只拷 requirements.txt 并安装（利用 Docker 缓存，代码改动后不用重装依赖）
COPY requirements.txt .

# 先从 CPU 专用源安装 torch，避免拉取数 GB 的 GPU 版
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu

# 再安装其余 Python 依赖（用清华镜像加速）
RUN pip install --no-cache-dir -r requirements.txt \
        -i https://pypi.tuna.tsinghua.edu.cn/simple

# 再拷贝整个项目代码（.dockerignore 会排除无关文件）
COPY . .

# 把本地已下载的 whisper 模型拷进镜像，免去云端首次下载
COPY whisper_cache /root/.cache/whisper

# 声明端口
EXPOSE 8501

# 容器启动命令：0.0.0.0 必须写，否则容器外访问不到
CMD ["streamlit", "run", "app/ui/main_app.py", \
     "--server.address=0.0.0.0", \
     "--server.port=8501", \
     "--server.headless=true", \
     "--server.maxUploadSize=1024"]
