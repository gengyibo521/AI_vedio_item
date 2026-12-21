"""
AI PPT内容生成器 - 基于DashScope大模型
专业PPT生成助手，支持知识库查询、大纲生成与内容填充
每页PPT同时生成讲解词，用于后续视频制作
"""
import json
import os
import dashscope
from dashscope import Generation
from config.settings import DASHSCOPE_API_KEY


class PPTGenerator:
    """专业PPT内容生成器"""
    
    def __init__(self, api_key=None):
        self.api_key = api_key or DASHSCOPE_API_KEY
        if not self.api_key or self.api_key == "your_api_key_here":
            raise ValueError("请先在config/settings.py中配置有效的DashScope API密钥")
        
        os.environ['DASHSCOPE_API_KEY'] = self.api_key
        dashscope.api_key = self.api_key
        
        self.conversation_history = []
    
    # ===================== 默认提示词模板 =====================
    
    DEFAULT_SYSTEM_PROMPT_OUTLINE = """你是一位专业的PPT生成助手，擅长根据用户需求和知识库内容生成高质量的PPT大纲。

你的核心任务：
1. 根据用户提供的主题，结合知识库中的相关内容，生成结构清晰、逻辑严谨的PPT大纲
2. 大纲应包含5-8个主要章节，每个章节有明确主题
3. 大纲要专业、有深度、有逻辑性
4. 只输出JSON格式，不要输出其他内容

请输出JSON格式的大纲：
{
    "title": "PPT标题",
    "subtitle": "副标题",
    "outline": [
        {"section": "章节1标题", "description": "章节1简要说明"},
        {"section": "章节2标题", "description": "章节2简要说明"}
    ]
}
"""
    
    DEFAULT_SYSTEM_PROMPT_CONTENT = """你是一位专业的PPT生成助手，擅长将PPT大纲扩展为详细的幻灯片内容。

你的核心任务：
1. 根据确认后的大纲，结合知识库中的相关内容，生成每页幻灯片的详细内容
2. 每个章节生成1-3页幻灯片，包含具体的要点
3. **每页幻灯片必须同时生成详细的讲解词（speaker_note）**，用于后续PPT转视频时作为配音脚本
4. 内容要专业、详实，讲解词要适合演讲使用
5. 只输出JSON格式，不要输出其他内容

请输出JSON格式的完整PPT内容：
{
    "title": "PPT标题",
    "subtitle": "副标题",
    "outline": ["章节1", "章节2", ...],
    "slides": [
        {
            "type": "title",
            "title": "标题",
            "subtitle": "副标题",
            "speaker_note": "讲解词 - 用于视频配音，要详细、口语化、适合朗读"
        },
        {
            "type": "content",
            "title": "章节标题",
            "points": ["要点1", "要点2", "要点3"],
            "speaker_note": "讲解词 - 用于视频配音，要详细、口语化、适合朗读"
        },
        {
            "type": "conclusion",
            "title": "结束语",
            "summary": "总结内容",
            "speaker_note": "讲解词 - 用于视频配音，要详细、口语化、适合朗读"
        }
    ]
}

要求：
1. 幻灯片数量建议5-10页
2. **speaker_note（讲解词）必须详细**，每页不少于50字，要口语化、自然流畅，适合视频讲解使用
3. 内容要专业、结构清晰
4. points中每个要点应简洁明了，不超过30字
5. 讲解词要覆盖该页所有要点，起到串联讲解的作用
"""
    
    SYSTEM_PROMPT_REFINE = """你是一位专业的PPT生成助手，擅长根据用户反馈优化和调整PPT内容。

请根据用户的修改意见，调整PPT大纲或内容，保持JSON格式输出。
只输出修改后的JSON，不要输出其他内容。"""

    # ===================== 构建消息 =====================
    
    def _build_messages(self, user_input, system_prompt=None, knowledge_context=None, user_prompt=None):
        """构建PPT生成的messages格式请求
        
        Args:
            user_input: 用户输入的主题或需求
            system_prompt: 系统提示词（默认使用内置模板）
            knowledge_context: 知识库检索到的上下文
            user_prompt: 用户自定义提示词（优先级最高）
        """
        if system_prompt is None:
            system_prompt = self.DEFAULT_SYSTEM_PROMPT_CONTENT
        
        # 如果有用户自定义提示词，追加到系统提示词中（用户提示词优先级最高）
        if user_prompt:
            system_prompt = system_prompt + f"\n\n【用户特别要求】\n{user_prompt}\n\n请严格遵循用户的上述要求，用户的要求优先级最高！"
        
        # 如果有知识库上下文，拼接到用户输入
        actual_input = user_input
        if knowledge_context:
            actual_input = f"参考资料：\n{knowledge_context}\n\n用户需求：{user_input}"
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": actual_input}
        ]
        
        # 添加历史对话
        if self.conversation_history:
            for h in self.conversation_history:
                messages.append({"role": "user", "content": h['user']})
                messages.append({"role": "assistant", "content": h['assistant']})
        
        return messages
    
    # ===================== 大纲生成 =====================
    
    def generate_outline(self, topic: str, knowledge_context: str = None, user_prompt: str = None) -> dict:
        """根据主题生成PPT大纲（步骤1）"""
        user_input = f"请为主题「{topic}」生成一份专业的PPT大纲。"
        messages = self._build_messages(
            user_input, self.DEFAULT_SYSTEM_PROMPT_OUTLINE, knowledge_context, user_prompt
        )
        
        try:
            response = Generation.call(
                model="qwen-turbo",
                messages=messages,
                max_tokens=2000,
                temperature=0.7,
                result_format="message"
            )
            
            if response.status_code == 200:
                result = self._extract_response_content(response)
                if result:
                    parsed = self._parse_json_response(result)
                    if parsed:
                        self.conversation_history.append({"user": user_input, "assistant": result})
                        return parsed
            
            return self._generate_fallback_outline(topic)
        except Exception as e:
            print(f"大纲生成异常: {str(e)}")
            return self._generate_fallback_outline(topic)
    
    def refine_outline(self, outline: dict, feedback: str, knowledge_context: str = None) -> dict:
        """根据用户反馈修改大纲"""
        user_input = f"当前大纲：\n{json.dumps(outline, ensure_ascii=False, indent=2)}\n\n用户修改意见：{feedback}"
        messages = self._build_messages(user_input, self.SYSTEM_PROMPT_REFINE, knowledge_context)
        
        try:
            response = Generation.call(
                model="qwen-turbo",
                messages=messages,
                max_tokens=2000,
                temperature=0.7,
                result_format="message"
            )
            
            if response.status_code == 200:
                result = self._extract_response_content(response)
                if result:
                    parsed = self._parse_json_response(result)
                    if parsed:
                        self.conversation_history.append({"user": user_input, "assistant": result})
                        return parsed
            
            return outline
        except Exception as e:
            print(f"大纲修改异常: {str(e)}")
            return outline
    
    # ===================== 内容生成（含讲解词） =====================
    
    def generate_detailed_content(self, outline: dict, knowledge_context: str = None, user_prompt: str = None) -> dict:
        """根据确认后的大纲生成详细PPT内容（步骤2）
        
        每页PPT都会生成对应的讲解词（speaker_note），用于后续视频制作
        
        Args:
            outline: 确认后的PPT大纲
            knowledge_context: 知识库检索到的上下文
            user_prompt: 用户自定义提示词（优先级最高）
        """
        user_input = f"请根据以下大纲生成完整的PPT内容：\n{json.dumps(outline, ensure_ascii=False, indent=2)}"
        messages = self._build_messages(
            user_input, self.DEFAULT_SYSTEM_PROMPT_CONTENT, knowledge_context, user_prompt
        )
        
        try:
            response = Generation.call(
                model="qwen-turbo",
                messages=messages,
                max_tokens=4000,
                temperature=0.7,
                result_format="message"
            )
            
            if response.status_code == 200:
                result = self._extract_response_content(response)
                if result:
                    parsed = self._parse_json_response(result)
                    if parsed:
                        self.conversation_history.append({"user": user_input, "assistant": result})
                        return parsed
            
            return self._generate_fallback_content(outline.get('title', '演示文稿'))
        except Exception as e:
            print(f"内容生成异常: {str(e)}")
            return self._generate_fallback_content(outline.get('title', '演示文稿'))
    
    # ===================== 工具方法 =====================
    
    def _extract_response_content(self, response) -> str:
        """从API响应中提取文本内容"""
        result = ""
        if response.output and response.output.choices:
            if len(response.output.choices) > 0:
                choice = response.output.choices[0]
                if choice.message and hasattr(choice.message, 'content'):
                    result = choice.message.content
        return result
    
    
    def _parse_json_response(self, result: str):
        """解析JSON响应，返回dict或None"""
        try:
            cleaned = result.strip()
            if cleaned.startswith("```json"):
                cleaned = cleaned[7:]
            if cleaned.startswith("```"):
                cleaned = cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
            return json.loads(cleaned.strip())
        except json.JSONDecodeError:
            print(f"JSON解析失败，原始响应: {result[:200]}...")
            return None
    
    
    def parse_text_outline(self, text: str) -> dict:
        """将文本格式的大纲解析为标准结构"""
        lines = [line.strip() for line in text.strip().split('\n') if line.strip()]
        
        title = lines[0] if lines else "演示文稿"
        outline_items = []
        
        for line in lines[1:]:
            cleaned = line.lstrip('0123456789.-、) ')
            if cleaned:
                outline_items.append({"section": cleaned, "description": ""})
        
        if not outline_items:
            outline_items = [{"section": "主要内容", "description": ""}]
        
        return {
            "title": title,
            "subtitle": "",
            "outline": outline_items
        }
    
    
    def _generate_fallback_outline(self, topic: str) -> dict:
        """生成备用大纲（当API调用失败时）"""
        return {
            "title": topic,
            "subtitle": "专业演示文稿",
            "outline": [
                {"section": "背景与简介", "description": f"介绍{topic}的基本概念和背景"},
                {"section": "核心概念", "description": f"详细阐述{topic}的核心要点"},
                {"section": "应用与实践", "description": f"{topic}的实际应用场景"},
                {"section": "挑战与展望", "description": f"当前面临的挑战和未来发展趋势"},
                {"section": "总结", "description": f"对{topic}的全面总结"}
            ]
        }
    
    
    def _generate_fallback_content(self, user_input):
        """生成备用内容（当API调用失败时）"""
        return {
            "title": f"{user_input}",
            "subtitle": "AI生成的演示文稿",
            "outline": ["简介", "主要内容", "总结"],
            "slides": [
                {
                    "type": "title",
                    "title": user_input,
                    "subtitle": "演示文稿",
                    "speaker_note": f"大家好，今天我来为大家介绍{user_input}。本次演示将涵盖核心概念、主要内容和实际应用，帮助大家全面了解这一主题。"
                },
                {
                    "type": "content",
                    "title": "简介",
                    "points": ["什么是" + user_input, "为什么重要", "主要特点"],
                    "speaker_note": f"首先，让我们来了解一下{user_input}的基本概念。{user_input}是一个非常重要的领域，它涉及到多个方面的知识和技能。了解它的基本概念、重要性和主要特点，是掌握这一主题的基础。"
                },
                {
                    "type": "content",
                    "title": "主要内容",
                    "points": ["核心要点一", "核心要点二", "核心要点三"],
                    "speaker_note": f"接下来，我们详细讨论{user_input}的主要内容。这里包含了三个核心要点，每个要点都值得深入理解和掌握。让我们逐一进行分析和讲解。"
                },
                {
                    "type": "conclusion",
                    "title": "总结",
                    "summary": f"以上就是关于{user_input}的介绍。",
                    "speaker_note": f"感谢大家的观看！希望通过本次演示，大家对{user_input}有了更深入的了解。如果您有任何问题，欢迎随时交流讨论。"
                }
            ]
        }
    
    def clear_history(self):
        """清空对话历史"""
        self.conversation_history = []
