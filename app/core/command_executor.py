"""
剪辑指令执行器 - 解析并执行剪辑指令
"""
from app.core.video_editor import VideoEditor
import os


class ClipCommandExecutor:
    """剪辑指令执行器"""
    
    def __init__(self, video_path):
        """
        初始化指令执行器
        :param video_path: 视频文件路径
        """
        self.video_path = video_path
        self.editor = VideoEditor(video_path)
        self.current_clip = None
    
    def execute_command(self, command_type, **kwargs):
        """
        执行剪辑命令
        :param command_type: 命令类型
        :param kwargs: 命令参数
        :return: 处理后的视频片段
        """
        if command_type == "crop":
            return self._execute_crop(**kwargs)
        elif command_type == "mute":
            return self._execute_mute(**kwargs)
        elif command_type == "fade_in":
            return self._execute_fade_in(**kwargs)
        elif command_type == "fade_out":
            return self._execute_fade_out(**kwargs)
        elif command_type == "speed_change":
            return self._execute_speed_change(**kwargs)
        else:
            raise ValueError(f"不支持的命令类型: {command_type}")
    
    def _execute_crop(self, start_time=0, end_time=None):
        """
        执行裁剪命令
        :param start_time: 开始时间（秒）
        :param end_time: 结束时间（秒）
        :return: 裁剪后的视频片段
        """
        clip = self.editor.crop_video(start_time, end_time)
        self.current_clip = clip
        return clip
    
    def _execute_mute(self):
        """
        执行静音命令
        :return: 静音后的视频
        """
        clip = self.current_clip if self.current_clip else self.editor.clip
        muted = self.editor.mute_video(clip)
        self.current_clip = muted
        return muted
    
    def _execute_fade_in(self, duration=1):
        """
        执行淡入命令
        :param duration: 淡入持续时间（秒）
        :return: 添加淡入效果的视频
        """
        clip = self.current_clip if self.current_clip else self.editor.clip
        faded = self.editor.add_fade_in(clip, duration)
        self.current_clip = faded
        return faded
    
    def _execute_fade_out(self, duration=1):
        """
        执行淡出命令
        :param duration: 淡出持续时间（秒）
        :return: 添加淡出效果的视频
        """
        clip = self.current_clip if self.current_clip else self.editor.clip
        faded = self.editor.add_fade_out(clip, duration)
        self.current_clip = faded
        return faded
    
    def _execute_speed_change(self, start_time=0, end_time=None, factor=2.0):
        """
        执行变速命令
        :param start_time: 变速开始时间（秒）
        :param end_time: 变速结束时间（秒），默认为视频总时长
        :param factor: 速度倍数（>1加速，<1减速）
        :return: 添加变速效果的视频
        """
        if end_time is None:
            end_time = self.editor.duration
        
        clip = self.current_clip if self.current_clip else self.editor.clip
        speed_clip = self.editor.speed_change(clip, start_time, end_time, factor)
        self.current_clip = speed_clip
        return speed_clip
    
    def export_result(self, output_path, fps=24):
        """
        导出处理结果
        :param output_path: 输出文件路径
        :param fps: 帧率
        """
        clip_to_export = self.current_clip if self.current_clip else self.editor.clip
        self.editor.export_video(clip_to_export, output_path, fps)
    
    def close(self):
        """关闭编辑器，释放资源"""
        self.editor.close()
