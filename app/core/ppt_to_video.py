"""
PPT转视频合成器 - 基于Edge TTS和MoviePy
"""
import asyncio
import edge_tts
from moviepy import AudioFileClip, CompositeAudioClip, concatenate_videoclips
from moviepy.video.VideoClip import ImageClip
from moviepy import vfx
import os
import shutil
import tempfile
import time
from PIL import Image, ImageDraw, ImageFont
from typing import List, Dict
import numpy as np


class PPTToVideoConverter:
    """PPT转视频合成器"""
    
    def __init__(self):
        self.slide_duration = 8  # 默认每页8秒
        self.transition_duration = 0.5  # 转场时长
        self.audio_language = 'zh-CN'  # 默认中文（Edge TTS 使用 zh-CN）
        self.font_path = None  # 自定义字体路径
    
    def set_params(self, slide_duration: int = None, transition_duration: float = None,
                   audio_language: str = None, font_path: str = None):
        """设置转换参数"""
        if slide_duration:
            self.slide_duration = slide_duration
        if transition_duration:
            self.transition_duration = transition_duration
        if audio_language:
            self.audio_language = audio_language
        if font_path:
            self.font_path = font_path
    
    def text_to_speech(self, text: str, output_path: str) -> str:
        """将文本转换为语音（使用 Edge TTS）"""
        # 映射语言代码到 Edge TTS 语音
        voice_map = {
            'zh-CN': 'zh-CN-XiaoxiaoNeural',  # 中文女声
            'en-US': 'en-US-JennyNeural',       # 英文女声
        }
        voice = voice_map.get(self.audio_language, 'zh-CN-XiaoxiaoNeural')
        
        # Edge TTS 是异步的，需要用 asyncio 运行
        async def _generate():
            communicate = edge_tts.Communicate(text, voice)
            await communicate.save(output_path)
        
        asyncio.run(_generate())
        return output_path
    
    def create_slide_image(self, title: str, content: List[str] = None, 
                          width: int = 1920, height: int = 1080) -> np.ndarray:
        """创建单页幻灯片图像（增强版：支持渐变背景和更优排版）"""
        # 创建带渐变的背景
        image = Image.new('RGB', (width, height), color=(245, 247, 250))
        draw = ImageDraw.Draw(image)
        
        # 绘制顶部装饰条
        draw.rectangle([(0, 0), (width, 10)], fill=(0, 102, 204))
        
        # 选择字体
        try:
            if self.font_path and os.path.exists(self.font_path):
                title_font = ImageFont.truetype(self.font_path, 56)
                content_font = ImageFont.truetype(self.font_path, 36)
            else:
                # Windows默认中文字体
                title_font = ImageFont.truetype('simhei.ttf', 56)
                content_font = ImageFont.truetype('simhei.ttf', 36)
        except:
            title_font = ImageFont.load_default()
            content_font = ImageFont.load_default()
        
        # 绘制标题（居中对齐）
        title_color = (30, 30, 30)
        title_bbox = draw.textbbox((0, 0), title, font=title_font)
        title_width = title_bbox[2] - title_bbox[0]
        title_x = (width - title_width) // 2
        title_y = 120
        draw.text((title_x, title_y), title, font=title_font, fill=title_color)
        
        # 绘制内容（左对齐，带缩进）
        if content:
            content_color = (60, 60, 60)
            start_y = title_y + 120
            line_height = 80
            margin_left = 200
            max_width = width - 400
            
            for i, item in enumerate(content):
                # 自动换行处理
                words = item.split()
                lines = []
                current_line = ""
                for word in words:
                    test_line = current_line + word + " "
                    bbox = draw.textbbox((0, 0), test_line, font=content_font)
                    if bbox[2] > max_width:
                        lines.append(current_line)
                        current_line = word + " "
                    else:
                        current_line = test_line
                if current_line:
                    lines.append(current_line)
                
                y_pos = start_y + i * (line_height * len(lines))
                for line_idx, line in enumerate(lines):
                    draw.text((margin_left, y_pos + line_idx * line_height), line.strip(), font=content_font, fill=content_color)
                
                # 绘制项目符号
                bullet_y = y_pos + 15
                draw.ellipse([(margin_left - 40, bullet_y), (margin_left - 28, bullet_y + 12)], fill=(0, 102, 204))
        
        return np.array(image)
    
    def create_slide_clip(self, image_array: np.ndarray, duration: float):
        """从图像创建视频片段"""
        return ImageClip(image_array, duration=duration)
    
    def generate_slides_from_content(self, ppt_content: Dict) -> List[Dict]:
        """从PPT内容生成幻灯片数据"""
        slides_data = []
        
        # 标题页
        title_slide = {
            'type': 'title',
            'title': ppt_content.get('title', ''),
            'subtitle': ppt_content.get('subtitle', ''),
            'speaker_note': ''
        }
        slides_data.append(title_slide)
        
        # 目录页
        outline = ppt_content.get('outline', [])
        if outline:
            slides_data.append({
                'type': 'content',
                'title': '目录',
                'points': outline,
                'speaker_note': '接下来，我们将从以下几个方面进行介绍。'
            })
        
        # 内容页
        slides = ppt_content.get('slides', [])
        for slide in slides:
            slide_type = slide.get('type', 'content')
            if slide_type == 'title':
                continue  # 标题页已添加
            
            slides_data.append({
                'type': slide_type,
                'title': slide.get('title', ''),
                'points': slide.get('points', []),
                'speaker_note': slide.get('speaker_note', ''),
                'summary': slide.get('summary', '')
            })
        
        return slides_data
    
    def _render_slides_to_video(self, slides_data: List[Dict], temp_dir: str, output_path: str):
        """核心渲染逻辑：将幻灯片数据渲染为视频"""
        slide_clips = []
        audio_clips = []
        total_duration = 0

        for i, slide in enumerate(slides_data):
            # 创建幻灯片图像
            if slide['type'] == 'title':
                title_text = slide['title'] + '\n' + slide.get('subtitle', '') if slide.get('subtitle') else slide['title']
                image_array = self.create_slide_image(title_text, [])
            elif slide['type'] == 'conclusion':
                image_array = self.create_slide_image(slide['title'], [slide.get('summary', '')])
            else:
                image_array = self.create_slide_image(slide['title'], slide.get('points', []))

            # 根据讲解词生成语音，幻灯片时长由音频长度决定
            speaker_note = slide.get('speaker_note', '')
            if speaker_note:
                try:
                    audio_path = os.path.join(temp_dir, f'audio_{i}.mp3')
                    self.text_to_speech(speaker_note, audio_path)
                    audio_clip = AudioFileClip(audio_path)
                    slide_duration = max(audio_clip.duration + 1, self.slide_duration)
                    audio_clips.append((total_duration, audio_clip))
                except Exception:
                    # TTS失败时使用默认时长，不中断视频生成
                    slide_duration = self.slide_duration
            else:
                slide_duration = self.slide_duration

            # 创建视频片段
            slide_clip = self.create_slide_clip(image_array, slide_duration)

            # 添加淡入淡出效果
            effects = []
            if i > 0:
                effects.append(vfx.FadeIn(self.transition_duration))
            if i < len(slides_data) - 1:
                effects.append(vfx.FadeOut(self.transition_duration))
            if effects:
                slide_clip = slide_clip.with_effects(effects)

            slide_clips.append(slide_clip)
            total_duration += slide_duration

        # 拼接视频片段
        final_video = concatenate_videoclips(slide_clips)

        # 合并音频
        if audio_clips:
            audio_tracks = [clip.with_start(start) for start, clip in audio_clips]
            final_video = final_video.with_audio(CompositeAudioClip(audio_tracks))

        # 导出视频
        final_video.write_videofile(
            output_path, fps=24, codec='libx264',
            audio_codec='aac', preset='medium', logger='bar'
        )

        # 释放资源
        final_video.close()
        for clip in slide_clips:
            clip.close()
        for _, clip in audio_clips:
            clip.close()

    def convert(self, ppt_content: Dict, output_path: str) -> str:
        """将AI生成的PPT内容转换为视频（含标题页和目录页）"""
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)

        temp_dir = tempfile.mkdtemp()
        try:
            slides_data = self.generate_slides_from_content(ppt_content)
            self._render_slides_to_video(slides_data, temp_dir, output_path)
            time.sleep(0.5)
        finally:
            try:
                shutil.rmtree(temp_dir, ignore_errors=True)
            except Exception:
                pass
        return output_path

    def convert_from_slides(self, slides_data: List[Dict], output_path: str) -> str:
        """将上传PPT的幻灯片数据直接转换为视频（不额外添加标题/目录页，直接使用PPT中的讲解词）"""
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)

        temp_dir = tempfile.mkdtemp()
        try:
            self._render_slides_to_video(slides_data, temp_dir, output_path)
            time.sleep(0.5)
        finally:
            try:
                shutil.rmtree(temp_dir, ignore_errors=True)
            except Exception:
                pass
        return output_path
