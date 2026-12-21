"""
RAG配置数据
"""
import os

# 基础路径配置
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.join(BASE_DIR, '..', '..')

# MD5文件路径
md5_path = os.path.join(PROJECT_ROOT, 'data', 'rag_md5.txt')

# Chroma向量数据库配置
collection_name = "ai_video_rag"
persist_directory = os.path.join(PROJECT_ROOT, 'data', 'chroma_db')

# 文本分割配置
chunk_size = 500
chunk_overlap = 50
separators = ["\n\n", "\n", ".", "!", "?", "。", "！", "？", " ", ""]
max_split_char_number = 1000  # 文本分割的阈值

# 用户输入向量相似度查询
similarity_search_top_k = 4

# DashScope API Key (从环境变量获取)
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")
