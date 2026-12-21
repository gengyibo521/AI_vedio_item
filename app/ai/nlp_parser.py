"""
AI自然语言解析模块 - 基于DashScope大模型
"""
import json
import re
from typing import Dict, Any
from dashscope import Generation
from config.settings import DASHSCOPE_API_KEY


class NLPParser:
    """自然语言解析器"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or DASHSCOPE_API_KEY
        if not self.api_key or self.api_key == "your_api_key_here":
            raise ValueError("请先在config/settings.py中配置有效的DashScope API密钥")
        
        self.command_mappings = {
            "裁剪": "crop", "剪切": "crop", "截取": "crop", "剪取": "crop", "剪掉": "crop",
            "静音": "mute", "消音": "mute", "去掉声音": "mute",
            "淡入": "fade_in", "渐入": "fade_in",
            "淡出": "fade_out", "渐出": "fade_out",
            "加速": "speed_change", "减速": "speed_change", "慢放": "speed_change", "倍速": "speed_change"
        }
    
    @staticmethod
    def _chinese_to_number(text: str) -> str:
        """将中文数字替换为阿拉伯数字"""
        mapping = {
            '零': '0', '一': '1', '二': '2', '两': '2', '三': '3',
            '四': '4', '五': '5', '六': '6', '七': '7', '八': '8', '九': '9',
            '十': '10'
        }
        for cn, num in mapping.items():
            text = text.replace(cn, num)
        return text

    def parse_time(self, time_str: str) -> float:
        # 先转换中文数字
        time_str = self._chinese_to_number(time_str)
        
        if ':' in time_str:
            parts = time_str.split(':')
            if len(parts) == 3:
                return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
            elif len(parts) == 2:
                return int(parts[0]) * 60 + float(parts[1])
        
        total_seconds = 0.0
        patterns = [
            r'(\d+(?:\.\d+)?)\s*小时?', r'(\d+(?:\.\d+)?)\s*时',
            r'(\d+(?:\.\d+)?)\s*分钟?', r'(\d+(?:\.\d+)?)\s*分',
            r'(\d+(?:\.\d+)?)\s*秒'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, time_str)
            if match:
                value = float(match.group(1))
                if '小时' in pattern or '时' in pattern:
                    total_seconds += value * 3600
                elif '分钟' in pattern or '分' in pattern:
                    total_seconds += value * 60
                elif '秒' in pattern:
                    total_seconds += value
        
        return total_seconds if total_seconds > 0 else (float(time_str) if time_str.isdigit() else 0.0)
    
    def extract_parameters(self, text: str) -> Dict[str, Any]:
        params = {}
        # 统一转换中文数字，确保正则能匹配
        text = self._chinese_to_number(text)
        # 移除"第"前缀，使后续正则能匹配到数字（如"第5秒"→"5秒"）
        text_clean = re.sub(r'第(?=\d)', '', text)
        is_crop_operation = any(keyword in text for keyword in ["裁剪", "剪切", "截取", "剪取", "剪掉"])
        is_speed_operation = any(keyword in text for keyword in ["加速", "减速", "慢放", "倍速"])
        
        # 匹配 "从第X秒/X分/X时到第Y秒/Y分/Y时" 格式
        time_range_pattern = r'(?:从)?\s*第?\s*([\d:.]+)\s*(?:秒|分|分钟|时|小时)\s*到\s*第?\s*([\d:.]+)\s*(?:秒|分|分钟|时|小时)'
        match = re.search(time_range_pattern, text_clean)
        if match:
            params['start_time'] = self.parse_time(match.group(1))
            params['end_time'] = self.parse_time(match.group(2))
        
        # 匹配 "前X秒/分" 格式（剪掉前N秒）
        first_pattern = r'前\s*(\d+(?:\.\d+)?)\s*(秒|分|分钟|时|小时)'
        match = re.search(first_pattern, text_clean)
        if match:
            params['start_time'] = 0.0
            params['end_time'] = self.parse_time(match.group(1) + match.group(2))
        
        # 匹配 "后X秒/分" 或 "最后X秒/分" 格式（剪掉末尾N秒）
        last_pattern = r'(?:最后|后)\s*(\d+(?:\.\d+)?)\s*(秒|分|分钟|时|小时)'
        match = re.search(last_pattern, text_clean)
        if match:
            params['trim_last'] = self.parse_time(match.group(1) + match.group(2))
        
        # 匹配淡入淡出时长
        effect_duration_pattern = r'(?:淡入|淡出)\s*(\d+(?:\.\d+)?)\s*(秒|分|分钟)'
        match = re.search(effect_duration_pattern, text_clean)
        if match:
            params['duration'] = self.parse_time(match.group(1) + match.group(2))
        
        # 匹配加速/减速倍数：如"加速2倍"、"减速到0.5倍"、"0.5倍速"
        speed_pattern = r'(\d+(?:\.\d+)?)\s*倍'
        match = re.search(speed_pattern, text_clean)
        if match and is_speed_operation:
            params['factor'] = float(match.group(1))
        
        if not is_crop_operation and 'duration' not in params:
            duration_pattern = r'(\d+(?:\.\d+)?)\s*(秒|分|分钟|时|小时)'
            match = re.search(duration_pattern, text_clean)
            if match and 'end_time' not in params:
                params['duration'] = self.parse_time(match.group(0))
        
        # 如果没有指定倍数，默认加速2倍或减速0.5倍
        if is_speed_operation and 'factor' not in params:
            if '加速' in text or '倍速' in text:
                params['factor'] = 2.0
            elif '减速' in text or '慢放' in text:
                params['factor'] = 0.5
        
        return params
    
    def detect_command_type(self, text: str) -> str:
        for keyword, command in self.command_mappings.items():
            if keyword in text:
                return command
        return "unknown"
    
    def parse_natural_language(self, text: str) -> Dict[str, Any]:
        command_type = self.detect_command_type(text)
        params = self.extract_parameters(text)
        
        return {
            "command_type": command_type,
            "parameters": params,
            "original_text": text
        }
    
    def query_llm(self, text: str) -> Dict[str, Any]:
        prompt = f"""
你是一个专业的视频剪辑指令解析专家。请将用户的自然语言描述转换为结构化的剪辑指令JSON。

支持的命令类型及其参数要求:
- crop: 裁剪视频（支持 start_time/end_time 截取片段；支持 trim_last 剪掉末尾时长，单位为秒）
- mute: 静音处理（无需参数）
- fade_in: 淡入效果（需要 duration，默认1秒）
- fade_out: 淡出效果（需要 duration，默认1秒）
- speed_change: 变速处理（需要 start_time/end_time 指定范围，factor 速度倍数，>1加速，<1减速）

时间参数提取规则（**非常重要，请严格遵循**）：
1. 用户可能使用 "第X秒"、"第X分钟"、"第X分"、"第X时" 等带"第"前缀的表述，提取数字部分作为时间秒数
2. 中文数字也要转换（如"两"→2，"五"→5）
3. 所有时间参数**必须转换为秒（float类型）**
4. 速度倍数格式："X倍"、"X倍速"，提取数字作为 factor

常见的用户输入示例及对应输出：
示例1："从第5秒到第10秒截取"
  → {{"command_type": "crop", "parameters": {{"start_time": 5.0, "end_time": 10.0}}, "description": "裁剪视频第5秒到第10秒的片段"}}

示例2："剪掉前10秒"
  → {{"command_type": "crop", "parameters": {{"start_time": 0.0, "end_time": 10.0}}, "description": "剪掉前10秒"}}

示例3："从第1分钟5秒到第2分30秒截取"
  → {{"command_type": "crop", "parameters": {{"start_time": 65.0, "end_time": 150.0}}, "description": "裁剪视频第1分5秒到第2分30秒的片段"}}

示例4："添加2秒淡入效果"
  → {{"command_type": "fade_in", "parameters": {{"duration": 2.0}}, "description": "添加2秒淡入效果"}}

示例5："从第5秒到第15秒加速2倍"
  → {{"command_type": "speed_change", "parameters": {{"start_time": 5.0, "end_time": 15.0, "factor": 2.0}}, "description": "第5秒到第15秒加速2倍"}}

示例6："从第10秒开始减速到0.5倍"
  → {{"command_type": "speed_change", "parameters": {{"start_time": 10.0, "factor": 0.5}}, "description": "第10秒开始减速到0.5倍"}}

用户输入: {text}

请输出严格的JSON格式，不要包含其他内容:
{{
    "command_type": "命令类型",
    "parameters": {{参数对象}},
    "description": "操作描述"
}}
"""
        
        try:
            response = Generation.call(
                model="qwen-turbo",
                prompt=prompt,
                api_key=self.api_key,
                max_tokens=500,
                temperature=0.1
            )
            
            if response.status_code == 200:
                result = response.output.choices[0].message.content
                try:
                    parsed = json.loads(result)
                    return {
                        "command_type": parsed.get("command_type", "unknown"),
                        "parameters": parsed.get("parameters", {}),
                        "original_text": text,
                        "description": parsed.get("description", "")
                    }
                except json.JSONDecodeError:
                    return self.parse_natural_language(text)
            else:
                return self.parse_natural_language(text)
        
        except Exception:
            return self.parse_natural_language(text)
    
    def parse(self, text: str, use_llm: bool = True) -> Dict[str, Any]:
        if use_llm:
            result = self.query_llm(text)
            # LLM返回空parameters时的正则回退逻辑
            if not result.get("parameters") or not any(k in result["parameters"] for k in ("start_time", "end_time", "trim_last", "duration", "factor")):
                fallback = self.extract_parameters(text)
                if fallback:
                    fallback.update(result.get("parameters", {}))
                    result["parameters"] = fallback
            return result
        else:
            return self.parse_natural_language(text)
