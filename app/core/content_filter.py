"""
敏感内容过滤模块 - 基于OpenCV和音频分析
"""
import cv2
import numpy as np
import os
from moviepy import VideoFileClip
from typing import List, Dict


class ContentFilter:
    """敏感内容过滤器"""
    
    def __init__(self):
        self.detected_issues = []
    
    def analyze_frame(self, frame: np.ndarray) -> Dict[str, float]:
        """
        分析单帧画面
        :param frame: 视频帧
        :return: 分析结果
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # 检测模糊程度（拉普拉斯方差）
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        
        # 检测亮度
        brightness = np.mean(gray) / 255.0
        
        # 检测对比度
        contrast = gray.std() / 255.0
        
        
        return {
            'blur_score': laplacian_var,
            'brightness': brightness,
            'contrast': contrast
        }
    
    def detect_sensitive_content(self, video_path: str, sample_interval: int = 10) -> List[Dict[str, float]]:
        """
        检测视频中的敏感内容
        :param video_path: 视频文件路径
        :param sample_interval: 采样间隔（帧）
        :return: 检测结果列表
        """
        results = []
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            raise ValueError("无法打开视频文件")
        
        frame_count = 0
        fps = cap.get(cv2.CAP_PROP_FPS)
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            if frame_count % sample_interval == 0:
                frame_time = frame_count / fps
                analysis = self.analyze_frame(frame)
                analysis['time'] = frame_time
                
                # 判断是否存在潜在敏感内容
                issues = []
                if analysis['blur_score'] < 100:  # 模糊检测阈值
                    issues.append('画面模糊')
                if analysis['brightness'] < 0.1 or analysis['brightness'] > 0.9:  # 亮度异常
                    issues.append('亮度异常')
                
                if issues:
                    analysis['issues'] = issues
                    self.detected_issues.append(analysis)
                
                results.append(analysis)
            
            frame_count += 1
        
        cap.release()
        return results
    
    def analyze_audio(self, video_path: str) -> Dict[str, float]:
        """
        分析音频特征
        :param video_path: 视频文件路径
        :return: 音频分析结果
        """
        try:
            clip = VideoFileClip(video_path)
            if clip.audio is None:
                return {'has_audio': False, 'volume': 0.0}
            
            audio_array = clip.audio.to_soundarray(fps=44100)
            volume = np.sqrt(np.mean(audio_array ** 2))
            
            clip.close()
            return {
                'has_audio': True,
                'volume': float(volume),
                'is_silent': volume < 0.001
            }
        except Exception:
            return {'has_audio': False, 'volume': 0.0}
    
    def get_summary(self) -> Dict[str, object]:
        """
        获取过滤摘要
        :return: 摘要信息
        """
        return {
            'total_issues': len(self.detected_issues),
            'issues': self.detected_issues,
            'risk_level': self._calculate_risk_level()
        }
    
    def _calculate_risk_level(self) -> str:
        """计算风险等级"""
        issue_count = len(self.detected_issues)
        if issue_count == 0:
            return '低'
        elif issue_count <= 3:
            return '中'
        else:
            return '高'
    
    def reset(self):
        """重置检测结果"""
        self.detected_issues = []


class VideoInfoExtractor:
    """视频信息提取器"""
    
    @staticmethod
    def get_video_info(video_path: str) -> Dict[str, object]:
        """
        获取视频基本信息
        :param video_path: 视频文件路径
        :return: 视频信息
        """
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            return None
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps if fps > 0 else 0
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        cap.release()
        
        return {
            'duration': round(duration, 2),
            'fps': round(fps, 2),
            'resolution': f"{width}x{height}",
            'width': width,
            'height': height,
            'file_size': os.path.getsize(video_path)
        }


class VideoInfoExtractor:
    """视频信息提取器"""
    
    @staticmethod
    def get_video_info(video_path: str) -> Dict[str, object]:
        """
        获取视频基本信息
        :param video_path: 视频文件路径
        :return: 视频信息
        """
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            return None
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps if fps > 0 else 0
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        cap.release()
        
        return {
            'duration': round(duration, 2),
            'fps': round(fps, 2),
            'resolution': f"{width}x{height}",
            'width': width,
            'height': height,
            'file_size': os.path.getsize(video_path)
        }