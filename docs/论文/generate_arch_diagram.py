# -*- coding: utf-8 -*-
"""
生成系统整体架构图（图2-1）
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.font_manager import FontProperties
import os

# ========== 设置中文字体（直接指定字体文件路径） ==========
font_path = r'C:\Windows\Fonts\simhei.ttf'
zh_font = FontProperties(fname=font_path)
zh_font_small = FontProperties(fname=font_path, size=9)
zh_font_tiny = FontProperties(fname=font_path, size=7)
zh_font_title = FontProperties(fname=font_path, size=18)
zh_font_sub = FontProperties(fname=font_path, size=12)
zh_font_label = FontProperties(fname=font_path, size=13)
zh_font_cap = FontProperties(fname=font_path, size=11)

fig, ax = plt.subplots(1, 1, figsize=(14, 10))
ax.set_xlim(0, 14)
ax.set_ylim(0, 10)
ax.axis('off')

# ========== 颜色定义 ==========
COLORS = {
    'ui_bg': '#E3F2FD',
    'ui_border': '#1565C0',
    'core_bg': '#FFF3E0',
    'core_border': '#E65100',
    'ai_bg': '#E8F5E9',
    'ai_border': '#2E7D32',
    'data_bg': '#F3E5F5',
    'data_border': '#6A1B9A',
    'white': '#FFFFFF',
    'text': '#212121',
    'text_light': '#616161',
    'arrow': '#78909C',
}

# ========== 标题 ==========
ax.text(7.0, 9.6, '系统整体架构图', fontproperties=zh_font_title,
        ha='center', va='center', color=COLORS['text'])
ax.text(7.0, 9.2, '基于AI大模型的智能视频剪辑系统', fontproperties=zh_font_sub,
        ha='center', va='center', color=COLORS['text_light'])

# ========== 辅助函数 ==========
def draw_layer_box(ax, x, y, w, h, bg_color, border_color, label, alpha=0.15):
    rect = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.15",
                          facecolor=bg_color, edgecolor=border_color,
                          linewidth=2.5, alpha=alpha, zorder=1)
    ax.add_patch(rect)
    ax.text(x + w/2, y + h - 0.35, label, fontproperties=zh_font_label,
            ha='center', va='center', color=border_color)

def draw_module_box(ax, x, y, w, h, text, color, subtext=None):
    rect = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08",
                          facecolor=COLORS['white'], edgecolor=color,
                          linewidth=1.8, zorder=2)
    ax.add_patch(rect)
    ax.text(x + w/2, y + h/2 + 0.05, text, fontproperties=zh_font_small,
            ha='center', va='center', color=COLORS['text'])
    if subtext:
        ax.text(x + w/2, y + h/2 - 0.25, subtext, fontproperties=zh_font_tiny,
                ha='center', va='center', color=COLORS['text_light'])

# ========== 层高和间距 ==========
LAYER_H = 2.0
GAP = 0.3
left = 0.3
layer_w = 13.4

data_y = 0.3
ai_y = data_y + LAYER_H + GAP
core_y = ai_y + LAYER_H + GAP
ui_y = core_y + LAYER_H + GAP

# ========== 绘制各层 ==========
draw_layer_box(ax, left, ui_y, layer_w, LAYER_H, COLORS['ui_bg'],
               COLORS['ui_border'], 'UI展示层 (Streamlit Web界面)')
draw_layer_box(ax, left, core_y, layer_w, LAYER_H, COLORS['core_bg'],
               COLORS['core_border'], '核心业务层')
draw_layer_box(ax, left, ai_y, layer_w, LAYER_H, COLORS['ai_bg'],
               COLORS['ai_border'], 'AI能力层')
draw_layer_box(ax, left, data_y, layer_w, LAYER_H, COLORS['data_bg'],
               COLORS['data_border'], '数据存储层')

# ========== UI层模块 ==========
ui_modules = [
    (0.5, '视频上传\n与预览', COLORS['ui_border']),
    (2.2, '智能\n视频剪辑', COLORS['ui_border']),
    (3.9, '字幕生成\n与合成', COLORS['ui_border']),
    (5.6, '敏感内容\n过滤', COLORS['ui_border']),
    (7.3, 'AI PPT\n生成', COLORS['ui_border']),
    (9.0, 'PPT\n转视频', COLORS['ui_border']),
    (10.7, 'AI智能\n问答', COLORS['ui_border']),
]
for x, text, color in ui_modules:
    draw_module_box(ax, x, ui_y + 0.25, 1.5, 1.2, text, color)

# ========== 核心层模块 ==========
core_modules = [
    (0.5, 'VideoEditor\n视频剪辑引擎', COLORS['core_border'], '裁剪/特效/拼接'),
    (2.5, 'ClipCommandExecutor\n指令执行器', COLORS['core_border'], '命令分发调度'),
    (4.5, 'PPTComposer\nPPT合成器', COLORS['core_border'], 'python-pptx'),
    (6.5, 'PPTToVideo\nConverter', COLORS['core_border'], 'PIL+MoviePy'),
    (8.5, 'SubtitleGenerator\n字幕生成器', COLORS['core_border'], 'Whisper+FFmpeg'),
    (10.5, 'ContentFilter\n内容过滤器', COLORS['core_border'], 'OpenCV'),
]
for x, text, color, sub in core_modules:
    draw_module_box(ax, x, core_y + 0.15, 1.8, 1.4, text, color, sub)

# ========== AI层模块 ==========
ai_modules = [
    (1.0, 'NLPParser\n自然语言解析', COLORS['ai_border'], 'DashScope LLM+正则'),
    (3.5, 'PPTGenerator\nAI内容生成', COLORS['ai_border'], 'Qwen-Turbo'),
    (6.0, 'RAGService\nRAG问答服务', COLORS['ai_border'], 'LangChain'),
    (8.5, 'KnowledgeBase\n知识库管理', COLORS['ai_border'], 'ChromaDB'),
    (11.0, 'Edge TTS\n语音合成', COLORS['ai_border'], '微软TTS'),
]
for x, text, color, sub in ai_modules:
    draw_module_box(ax, x, ai_y + 0.15, 1.8, 1.4, text, color, sub)

# ========== 数据层模块 ==========
data_modules = [
    (1.5, 'ChromaDB\n向量数据库', COLORS['data_border'], 'Embeddings存储'),
    (4.0, '文件存储\n(PPT/Video)', COLORS['data_border'], '本地文件系统'),
    (6.5, 'Chat History\n会话历史', COLORS['data_border'], 'JSON存储'),
    (9.0, 'MD5索引\n去重管理', COLORS['data_border'], '文件指纹'),
]
for x, text, color, sub in data_modules:
    draw_module_box(ax, x, data_y + 0.15, 1.8, 1.4, text, color, sub)

# ========== 层间箭头 ==========
cx = left + layer_w / 2

arrow_y1 = ui_y + 0.0
arrow_y2 = core_y + LAYER_H
ax.annotate('', xy=(cx-0.5, arrow_y2), xytext=(cx-0.5, arrow_y1),
            arrowprops=dict(arrowstyle='->', color=COLORS['arrow'],
                            lw=2.0, shrinkA=0, shrinkB=0))
ax.text(cx-0.5, (arrow_y1 + arrow_y2)/2, '用户操作/指令', fontproperties=zh_font_tiny,
        ha='center', va='center', color=COLORS['arrow'],
        bbox=dict(facecolor='white', edgecolor='none', alpha=0.8, pad=2))

arrow_y3 = core_y + 0.0
arrow_y4 = ai_y + LAYER_H
ax.annotate('', xy=(cx, arrow_y4), xytext=(cx, arrow_y3),
            arrowprops=dict(arrowstyle='->', color=COLORS['arrow'],
                            lw=2.0, shrinkA=0, shrinkB=0))
ax.text(cx, (arrow_y3 + arrow_y4)/2, 'AI推理请求', fontproperties=zh_font_tiny,
        ha='center', va='center', color=COLORS['arrow'],
        bbox=dict(facecolor='white', edgecolor='none', alpha=0.8, pad=2))

arrow_y5 = ai_y + 0.0
arrow_y6 = data_y + LAYER_H
ax.annotate('', xy=(cx+0.5, arrow_y6), xytext=(cx+0.5, arrow_y5),
            arrowprops=dict(arrowstyle='->', color=COLORS['arrow'],
                            lw=2.0, shrinkA=0, shrinkB=0))
ax.text(cx+0.5, (arrow_y5 + arrow_y6)/2, '数据读写', fontproperties=zh_font_tiny,
        ha='center', va='center', color=COLORS['arrow'],
        bbox=dict(facecolor='white', edgecolor='none', alpha=0.8, pad=2))

# ========== 右侧技术栈标注 ==========
tech_x = 11.8
# 技术栈标题用英文避免字体问题
tech_data = [
    (9.3, 'Tech Stack', COLORS['text'], True),
    (8.8, 'Streamlit', '#1565C0', False),
    (8.5, 'MoviePy 2.x', '#E65100', False),
    (8.2, 'DashScope Qwen', '#2E7D32', False),
    (7.9, 'OpenAI Whisper', '#6A1B9A', False),
    (7.6, 'OpenCV / PIL', '#00838F', False),
    (7.3, 'LangChain', '#F57F17', False),
]
for y, text, color, bold in tech_data:
    if bold:
        ax.text(tech_x, y, text, fontsize=9, fontweight='bold',
                ha='right', va='center', color=color)
    else:
        ax.text(tech_x, y, '> ' + text, fontsize=8,
                ha='right', va='center', color=color)

# ========== 图标注 ==========
ax.text(7.0, 0.05, '图2-1 系统整体架构图', fontproperties=zh_font_cap,
        ha='center', va='center', color=COLORS['text_light'])

# 保存
os.makedirs('论文图片', exist_ok=True)
plt.tight_layout()
plt.savefig('论文图片/fig2-1_architecture.png', dpi=200, bbox_inches='tight',
            facecolor='white')
plt.close()
print('OK - fig2-1_architecture.png generated')
