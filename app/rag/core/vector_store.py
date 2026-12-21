"""
向量存储服务
"""
import os
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_chroma import Chroma
from app.rag.core import config


class VectorStoreService(object):
    def __init__(self, embedding_function=None):
        if embedding_function is None:
            embedding_function = DashScopeEmbeddings(
                dashscope_api_key=config.DASHSCOPE_API_KEY,
                model="text-embedding-v1",
            )
        self.embedding_function = embedding_function
        os.makedirs(config.persist_directory, exist_ok=True)
        self.vector_store = Chroma(
            persist_directory=config.persist_directory,
            collection_name=config.collection_name,
            embedding_function=embedding_function,
        )

    def get_retriever(self):
        return self.vector_store.as_retriever(search_kwargs={"k": config.similarity_search_top_k})
