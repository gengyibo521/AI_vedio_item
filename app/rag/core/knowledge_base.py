"""
知识库服务：负责文件上传、解析和向量化存储
"""
import hashlib
import os
from typing import Sequence
from datetime import datetime

from langchain_chroma import Chroma
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.rag.core import config


def check_md5(str_md5):
    """检查MD5是否已存在（兼容旧格式 md5|filename）"""
    os.makedirs(os.path.dirname(config.md5_path), exist_ok=True)
    if not os.path.exists(config.md5_path):
        return False
    with open(config.md5_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            # 兼容新格式 md5|filename 和旧格式 md5
            existing_md5 = line.split('|')[0]
            if existing_md5 == str_md5:
                return True
    return False


def save_md5(str_md5, filename=""):
    """保存MD5（格式：md5|filename），并自动升级同MD5的旧格式记录"""
    os.makedirs(os.path.dirname(config.md5_path), exist_ok=True)
    
    # 如果文件已存在，将旧的纯MD5格式升级为 md5|filename 格式
    if os.path.exists(config.md5_path):
        with open(config.md5_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        upgraded = False
        with open(config.md5_path, 'w', encoding='utf-8') as f:
            for line in lines:
                line_stripped = line.strip()
                # 旧格式（纯md5，无|）：升级为新格式
                if '|' not in line_stripped and line_stripped == str_md5:
                    f.write(f"{str_md5}|{filename}\n")
                    upgraded = True
                else:
                    f.write(line)
        if upgraded:
            return  # 已升级旧记录，无需重复添加
    
    # 全新添加
    with open(config.md5_path, 'a', encoding='utf-8') as f:
        f.write(f"{str_md5}|{filename}\n")


def delete_md5_by_filename(filename):
    """根据文件名清理对应的MD5记录"""
    if not os.path.exists(config.md5_path):
        return
    with open(config.md5_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    with open(config.md5_path, 'w', encoding='utf-8') as f:
        for line in lines:
            # 保留不属于该文件的MD5记录
            if not line.strip().endswith(f"|{filename}"):
                f.write(line)


def get_string_md5(string):
    """将传入的字符串转化为md5字符串"""
    md5 = hashlib.md5()
    md5.update(string.encode('utf-8'))
    return md5.hexdigest()


class KnowledgeBaseService(object):
    def __init__(self):
        self.chroma_db = Chroma(
            persist_directory=config.persist_directory,
            collection_name=config.collection_name,
            embedding_function=DashScopeEmbeddings(
                dashscope_api_key=config.DASHSCOPE_API_KEY,
                model="text-embedding-v1",
            )
        )
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=config.chunk_size,
            chunk_overlap=config.chunk_overlap,
            separators=config.separators,
            length_function=len,
            is_separator_regex=False,
        )

    def upload_by_str(self, data, file_name):
        """上传字符串内容到知识库"""
        os.makedirs(config.persist_directory, exist_ok=True)
        
        # 计算MD5防止重复上传
        md5 = get_string_md5(data)
        if check_md5(md5):
            return '[跳过]，内容已经存入知识库'

        # 如果data的长度超过阈值，则进行分割
        if len(data) > config.max_split_char_number:
            knowledge_chunks: Sequence[str] = self.splitter.split_text(data)
        else:
            knowledge_chunks = [data]

        # 元数据
        metadata = {
            "file_name": file_name,
            "create_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "operator": "AI_Video_User",
        }

        # 添加向量
        self.chroma_db.add_texts(
            texts=knowledge_chunks,
            metadatas=[metadata for _ in range(len(knowledge_chunks))]
        )
        
        # 保存MD5（携带文件名，删除时可同步清理）
        save_md5(md5, file_name)
        return '[成功]，内容已经存入知识库'
    
    def get_all_files(self):
        """获取知识库中所有文件列表"""
        try:
            results = self.chroma_db.get()
            metadatas = results.get('metadatas', [])
            files = {}
            for metadata in metadatas:
                file_name = metadata.get('file_name', '')
                if file_name:
                    create_time = metadata.get('create_time', '')
                    if file_name not in files or create_time > files[file_name]:
                        files[file_name] = create_time
            return sorted(files.items(), key=lambda x: x[1], reverse=True)
        except Exception as e:
            print(f"获取文件列表失败: {e}")
            return []
    
    def delete_by_file_name(self, file_name):
        """根据文件名删除知识库中的相关内容（同步清理MD5记录）"""
        try:
            # 查询该文件相关的所有文档ID
            results = self.chroma_db.get(where={"file_name": file_name})
            ids = results.get('ids', [])
            
            if ids:
                # 删除相关文档
                self.chroma_db.delete(ids=ids)
            
            # 无论 Chroma 是否还有记录，都清理 MD5 文件（防残留）
            delete_md5_by_filename(file_name)
            
            return f"已删除文件: {file_name}"
        except Exception as e:
            return f"删除失败: {str(e)}"
    
    def clear_all(self):
        """清空整个知识库"""
        try:
            # 删除所有文档
            results = self.chroma_db.get()
            ids = results.get('ids', [])
            if ids:
                self.chroma_db.delete(ids=ids)
            
            # 清空MD5文件
            if os.path.exists(config.md5_path):
                os.remove(config.md5_path)
            
            return "知识库已清空"
        except Exception as e:
            return f"清空失败: {str(e)}"