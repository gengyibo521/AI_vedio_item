"""
核心视频剪辑引擎 - 基于MoviePy 2.x
"""
from moviepy import VideoFileClip, concatenate_videoclips
from moviepy.video.fx import FadeIn, FadeOut, MultiplySpeed
import os


class VideoEditor:
    """视频编辑器类"""
    
    def __init__(self, video_path):
        """
        初始化视频编辑器
        :param video_path: 视频文件路径
        """
        self.video_path = video_path
        self.clip = VideoFileClip(video_path)
        self.duration = self.clip.duration
    
    def crop_video(self, start_time=0, end_time=None):
        """
        裁剪视频
        :param start_time: 开始时间（秒）
        :param end_time: 结束时间（秒），默认为视频总时长
        :return: 裁剪后的视频片段
        """
        if end_time is None:
            end_time = self.duration
        
        start_time = max(0, start_time)
        end_time = min(end_time, self.duration)
        
        if start_time >= end_time:
            raise ValueError("开始时间不能大于或等于结束时间")
        
        cropped_clip = self.clip.subclipped(start_time, end_time)
        return cropped_clip
    
    def mute_video(self, clip=None):
        """
        静音处理
        :param clip: 视频片段，默认为原始视频
        :return: 静音后的视频
        """
        if clip is None:
            clip = self.clip
        return clip.without_audio()
    
    def add_fade_in(self, clip=None, duration=1):
        """添加淡入效果"""
        if clip is None:
            clip = self.clip
        return clip.with_effects([FadeIn(duration)])
    
    def add_fade_out(self, clip=None, duration=1):
        """添加淡出效果"""
        if clip is None:
            clip = self.clip
        return clip.with_effects([FadeOut(duration)])
    
    def export_video(self, clip, output_path, fps=24):
        """导出视频"""
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        clip.write_videofile(
            output_path, fps=fps, codec='libx264',
            audio_codec='aac' if clip.audio else None,
            preset='medium', logger='bar'
        )
    
    def speed_change(self, clip, start_time, end_time, factor):
        """
        对视频片段进行加减速处理
        :param clip: 视频片段
        :param start_time: 变速开始时间（秒）
        :param end_time: 变速结束时间（秒）
        :param factor: 速度倍数（>1加速，<1减速）
        :return: 添加变速效果的视频
        """
        segment = clip.subclipped(start_time, end_time)
        fast_segment = segment.with_effects([MultiplySpeed(factor)])
        
        before = clip.subclipped(0, start_time) if start_time > 0 else None
        after = clip.subclipped(end_time, clip.duration) if end_time < clip.duration else None
        
        parts = []
        if before is not None:
            parts.append(before)
        parts.append(fast_segment)
        if after is not None:
            parts.append(after)
        
        return concatenate_videoclips(parts)
    
    def close(self):
        """关闭视频剪辑，释放资源"""
        if self.clip:
            self.clip.close()
