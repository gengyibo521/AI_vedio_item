"""
PPT文件合成器 - 基于python-pptx
支持将讲解词（speaker_note）写入每页幻灯片的备注中
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
import os
from typing import List, Dict


class PPTComposer:
    """PPT文件合成器"""
    
    def __init__(self):
        self.prs = Presentation()
        self.default_font = "微软雅黑"
        self.title_font_size = Pt(32)
        self.subtitle_font_size = Pt(20)
        self.content_font_size = Pt(18)
        self.bullet_font_size = Pt(16)
        self.title_color = RGBColor(0, 51, 102)
        self.content_color = RGBColor(51, 51, 51)
        self.subtitle_color = RGBColor(102, 102, 102)
        self.background_color = RGBColor(255, 255, 255)
    
    def set_style(self, font_name: str = None, title_size: int = None,
                  content_size: int = None, bullet_size: int = None,
                  background_color: str = None):
        """设置PPT样式"""
        if font_name:
            self.default_font = font_name
        if title_size:
            self.title_font_size = Pt(title_size)
        if content_size:
            self.content_font_size = Pt(content_size)
        if bullet_size:
            self.bullet_font_size = Pt(bullet_size)
        if background_color:
            self.background_color = self._hex_to_rgb(background_color)
    
    @staticmethod
    def _hex_to_rgb(hex_color) -> RGBColor:
        """将十六进制颜色字符串转换为RGBColor"""
        if isinstance(hex_color, RGBColor):
            return hex_color
        hex_color = str(hex_color).lstrip('#')
        return RGBColor(
            int(hex_color[0:2], 16),
            int(hex_color[2:4], 16),
            int(hex_color[4:6], 16)
        )
    
    def _set_slide_background(self, slide, color: RGBColor = None):
        """设置幻灯片背景颜色"""
        bg_color = color or self.background_color
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = bg_color
    
    def _add_speaker_note(self, slide, speaker_note: str):
        """将讲解词写入幻灯片备注"""
        if not speaker_note:
            return
        notes_slide = slide.notes_slide
        notes_slide.notes_text_frame.text = speaker_note
    
    def add_title_slide(self, title: str, subtitle: str = "", speaker_note: str = ""):
        """添加标题页"""
        slide_layout = self.prs.slide_layouts[0]
        slide = self.prs.slides.add_slide(slide_layout)
        
        self._set_slide_background(slide)
        
        title_placeholder = slide.placeholders[0]
        subtitle_placeholder = slide.placeholders[1]
        
        title_text = title_placeholder.text_frame
        title_text.text = title
        title_paragraph = title_text.paragraphs[0]
        title_paragraph.font.name = self.default_font
        title_paragraph.font.size = self.title_font_size
        title_paragraph.font.color.rgb = self.title_color
        title_paragraph.alignment = PP_ALIGN.CENTER
        
        if subtitle:
            subtitle_text = subtitle_placeholder.text_frame
            subtitle_text.text = subtitle
            subtitle_paragraph = subtitle_text.paragraphs[0]
            subtitle_paragraph.font.name = self.default_font
            subtitle_paragraph.font.size = self.subtitle_font_size
            subtitle_paragraph.font.color.rgb = self.subtitle_color
            subtitle_paragraph.alignment = PP_ALIGN.CENTER
        
        # 写入讲解词到备注
        self._add_speaker_note(slide, speaker_note)
    
    def add_content_slide(self, title: str, points: List[str], speaker_note: str = ""):
        """添加内容页"""
        slide_layout = self.prs.slide_layouts[1]
        slide = self.prs.slides.add_slide(slide_layout)
        
        self._set_slide_background(slide)
        
        title_placeholder = slide.placeholders[0]
        content_placeholder = slide.placeholders[1]
        
        title_placeholder.text = title
        title_paragraph = title_placeholder.text_frame.paragraphs[0]
        title_paragraph.font.name = self.default_font
        title_paragraph.font.size = self.content_font_size
        title_paragraph.font.color.rgb = self.title_color
        
        content_frame = content_placeholder.text_frame
        content_frame.clear()
        
        for i, point in enumerate(points):
            if i == 0:
                p = content_frame.paragraphs[0]
            else:
                p = content_frame.add_paragraph()
            p.text = str(point)
            p.font.name = self.default_font
            p.font.size = self.bullet_font_size
            p.font.color.rgb = self.content_color
            p.level = 0
        
        # 写入讲解词到备注
        self._add_speaker_note(slide, speaker_note)
    
    def add_conclusion_slide(self, title: str, summary: str, speaker_note: str = ""):
        """添加结束页"""
        slide_layout = self.prs.slide_layouts[5]
        slide = self.prs.slides.add_slide(slide_layout)
        
        self._set_slide_background(slide)
        
        title_box = slide.shapes.add_textbox(Inches(1), Inches(2), Inches(8), Inches(1))
        title_frame = title_box.text_frame
        title_frame.text = title
        title_paragraph = title_frame.paragraphs[0]
        title_paragraph.font.name = self.default_font
        title_paragraph.font.size = self.content_font_size
        title_paragraph.font.color.rgb = self.title_color
        title_paragraph.alignment = PP_ALIGN.CENTER
        
        content_box = slide.shapes.add_textbox(Inches(1.5), Inches(3.5), Inches(7), Inches(3))
        content_frame = content_box.text_frame
        content_frame.text = summary
        
        for paragraph in content_frame.paragraphs:
            paragraph.font.name = self.default_font
            paragraph.font.size = self.bullet_font_size
            paragraph.font.color.rgb = self.content_color
            paragraph.alignment = PP_ALIGN.CENTER
        
        # 写入讲解词到备注
        self._add_speaker_note(slide, speaker_note)
    
    @staticmethod
    def _normalize_outline(outline) -> List[str]:
        """将outline统一为字符串列表（用于目录页）"""
        result = []
        for item in outline:
            if isinstance(item, dict):
                section = item.get('section', '')
                desc = item.get('description', '')
                text = f"{section}：{desc}" if desc else section
                result.append(text)
            else:
                result.append(str(item))
        return result
    
    @staticmethod
    def _normalize_points(points) -> List[str]:
        """将points列表统一为字符串列表"""
        return [str(p) if not isinstance(p, str) else p for p in points]
    
    def compose_from_content(self, ppt_content: Dict):
        """根据PPT内容字典生成完整PPT，每页写入讲解词到备注"""
        # 添加标题页
        title = str(ppt_content.get('title', ''))
        subtitle = str(ppt_content.get('subtitle', ''))
        
        # 从slides中找标题页的讲解词（如果有）
        slides = ppt_content.get('slides', [])
        title_speaker_note = ""
        if slides and slides[0].get('type') == 'title':
            title_speaker_note = slides[0].get('speaker_note', '')
        
        self.add_title_slide(title, subtitle, title_speaker_note)
        
        # 添加目录页（从slides跳过标题页后的内容）
        outline = ppt_content.get('outline', [])
        if outline:
            outline_points = self._normalize_outline(outline)
            # 目录页的讲解词
            toc_speaker_note = ""
            if len(slides) > 1 and slides[1].get('type') == 'content':
                toc_speaker_note = slides[1].get('speaker_note', '')
            self.add_content_slide("目录", outline_points, toc_speaker_note)
        
        # 添加内容页（跳过标题页，从slides第2个开始）
        # 但如果已经有目录页作为第2个，则从第3个开始
        start_idx = 1  # 默认从第2个slide开始（跳过标题页）
        if outline:
            start_idx = 2  # 有目录页，从第3个开始
        
        for slide in slides[start_idx:]:
            slide_type = slide.get('type', 'content')
            slide_title = str(slide.get('title', ''))
            speaker_note = slide.get('speaker_note', '')
            
            if slide_type == 'content':
                points = self._normalize_points(slide.get('points', []))
                self.add_content_slide(slide_title, points, speaker_note)
            elif slide_type == 'conclusion':
                summary = str(slide.get('summary', ''))
                self.add_conclusion_slide(slide_title, summary, speaker_note)
            else:
                points = self._normalize_points(slide.get('points', []))
                self.add_content_slide(slide_title, points, speaker_note)
    
    def save(self, output_path: str) -> str:
        """保存PPT文件"""
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        self.prs.save(output_path)
        return output_path
    
    def create_from_content(self, ppt_content: Dict, output_path: str) -> str:
        """从内容创建并保存PPT"""
        self.compose_from_content(ppt_content)
        return self.save(output_path)
