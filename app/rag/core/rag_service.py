"""
RAG服务：整合向量检索与大模型问答
"""
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_community.llms.tongyi import Tongyi
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough, RunnableWithMessageHistory, RunnableLambda

from app.rag.core.history_store import get_history_store
from app.rag.core.vector_store import VectorStoreService
from app.rag.core import config


class RAGService(object):
    def __init__(self):
        self.vector_store_service = VectorStoreService(DashScopeEmbeddings(
            dashscope_api_key=config.DASHSCOPE_API_KEY,
            model="text-embedding-v1",
        ))
        
        self.prompt_template = ChatPromptTemplate.from_messages([
            ("system", "你是一个AI智能助手。请基于提供的参考资料（context）和历史会话记录（history），简洁且专业地回答用户问题。\n参考资料: {context}"),
            ("user", "{input}")
        ])

        self.chat_model = Tongyi(
            api_key=config.DASHSCOPE_API_KEY,
            model="qwen-plus",
        )

        self.chain = self.get_chain()

    def get_chain(self):
        """
        获取问答链路
        """
        def format_for_retriever(texts):
            return texts['input']

        def format_for_prompt(texts):
            new_dict = {}
            new_dict['input'] = texts['input']['input']
            new_dict['context'] = texts['context']
            return new_dict

        format_func = lambda texts: "[" + "".join([text.page_content for text in texts]) + "]" if texts else "无相关参考资料"
        
        retriever = self.vector_store_service.get_retriever()
        
        chain = (
            {"input": RunnablePassthrough(), "context": RunnableLambda(format_for_retriever) | retriever | format_func}
            | RunnableLambda(format_for_prompt)
            | self.prompt_template
            | self.chat_model
            | StrOutputParser()
        )
        
        chain_with_history = RunnableWithMessageHistory(
            chain,
            get_history_store,
            input_messages_key="input",
            history_messages_key="history",
        )
        return chain_with_history
