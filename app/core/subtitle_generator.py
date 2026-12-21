"""
字幕生成器模块 - 基于OpenAI Whisper
"""
import whisper
import os
import shutil
import subprocess
from typing import Tuple, List, Dict
from config.settings import DEFAULT_FONT_SIZE, DEFAULT_FONT_COLOR


class SubtitleGenerator:
    """字幕生成器类"""
    
    def __init__(self, model_name: str = "base"):
        """
        初始化字幕生成器
        :param model_name: Whisper模型名称 (tiny, base, small, medium, large)
        """
        self.model = whisper.load_model(model_name)
        self.subtitles = []
    
    def transcribe_audio(self, video_path: str) -> List[Dict[str, float]]:
        """
        转录视频中的音频
        :param video_path: 视频文件路径
        :return: 字幕片段列表，包含start, end, text
        """
        result = self.model.transcribe(video_path)
        self.subtitles = []
        
        for segment in result['segments']:
            self.subtitles.append({
                'start': segment['start'],
                'end': segment['end'],
                'text': segment['text'].strip()
            })
        
        return self.subtitles
    
    def generate_srt(self, output_path: str) -> str:
        """
        生成SRT格式字幕文件
        :param output_path: 输出文件路径
        :return: SRT内容字符串
        """
        if not self.subtitles:
            raise ValueError("没有可用的字幕数据")
        
        srt_content = ""
        for i, subtitle in enumerate(self.subtitles, 1):
            start_time = self._format_time(subtitle['start'])
            end_time = self._format_time(subtitle['end'])
            text = subtitle['text']
            
            srt_content += f"{i}\n"
            srt_content += f"{start_time} --> {end_time}\n"
            srt_content += f"{text}\n\n"
        
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(srt_content)
        
        return srt_content
    
    def _format_time(self, seconds: float) -> str:
        """
        将秒数转换为SRT时间格式
        :param seconds: 秒数
        :return: 格式化的时间字符串 (HH:MM:SS,mmm)
        """
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = seconds % 60
        milliseconds = round((secs - int(secs)) * 1000)
        milliseconds = min(milliseconds, 999)
        secs = int(secs)
        
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"


class SubtitleComposer:
    """字幕合成器类"""
    
    def __init__(self):
        self.font_size = DEFAULT_FONT_SIZE
        self.font_color = DEFAULT_FONT_COLOR
        self.font = "Arial"
        self.subtitle_position = "bottom"
        self.margin = 50
    
    def set_style(self, font_size: int = None, font_color: Tuple[int, int, int] = None, 
                  font: str = None, position: str = None, margin: int = None):
        """
        设置字幕样式
        :param font_size: 字体大小
        :param font_color: 字体颜色 (R, G, B)
        :param font: 字体名称
        :param position: 位置 (top, middle, bottom)
        :param margin: 边距（像素）
        """
        if font_size is not None:
            self.font_size = font_size
        if font_color is not None:
            self.font_color = font_color
        if font is not None:
            self.font = font
        if position is not None:
            self.subtitle_position = position
        if margin is not None:
            self.margin = margin
    
    def compose_subtitles(self, video_path: str, srt_path: str, output_path: str) -> str:
        """
        将字幕合成到视频中（使用ffmpeg命令）
        :param video_path: 原始视频路径
        :param srt_path: SRT字幕文件路径
        :param output_path: 输出视频路径
        :return: 输出文件路径
        """
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        ffmpeg_path = os.getenv("FFMPEG_PATH") or shutil.which("ffmpeg") or "ffmpeg"
        
        if not os.path.exists(ffmpeg_path) and shutil.which(ffmpeg_path) is None:
            raise RuntimeError(f"FFmpeg未找到，请确认已安装或在PATH/环境变量FFMPEG_PATH中配置: {ffmpeg_path}")
        
        if not os.path.exists(video_path):
            raise RuntimeError(f"视频文件不存在: {video_path}")
        
        if not os.path.exists(srt_path):
            raise RuntimeError(f"SRT字幕文件不存在: {srt_path}")
        
        video_path_quoted = video_path.replace('\\', '/')
        srt_path_quoted = srt_path.replace('\\', '/')
        output_path_quoted = output_path.replace('\\', '/')
        
        cmd = [
            ffmpeg_path,
            '-i', video_path_quoted,
            '-vf', f'subtitles={srt_path_quoted}',
            '-c:v', 'libx264',
            '-c:a', 'aac',
            '-preset', 'medium',
            '-y',
            output_path_quoted
        ]
        
        try:
            result = subprocess.run(cmd, check=True, capture_output=True, text=True, encoding='utf-8')
            return output_path
        except subprocess.CalledProcessError as e:
            error_details = f"\n命令: {' '.join(cmd)}\n退出码: {e.returncode}\nstdout: {e.stdout}\nstderr: {e.stderr}"
            raise RuntimeError(f"FFmpeg命令执行失败: {error_details}")
        except FileNotFoundError:
            raise RuntimeError(f"FFmpeg未找到，请检查路径: {ffmpeg_path}")
        except Exception as e:
            error_details = f"\n命令: {' '.join(cmd)}\n错误类型: {type(e).__name__}\n错误信息: {str(e)}"
            raise RuntimeError(f"执行失败: {error_details}")