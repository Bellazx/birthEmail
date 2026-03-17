"""
藏头诗生成服务
使用MiniMax AI API生成藏头诗
"""
import requests
import os
import re
from typing import Optional

class PoemService:
    """藏头诗生成服务"""
    
    @staticmethod
    def normalize_poem_format(poem_text: str) -> str:
        """
        统一格式化藏头诗文本
        移除所有标点符号，但保留诗句的完整性（五言或七言）
        确保格式统一，方便页面展示
        
        注意：
        - 五言诗：每行5个字，移除标点后仍保持5个字
        - 七言诗：每行7个字，移除标点后仍保持7个字
        - 只移除标点符号，不改变中文字符的顺序和数量
        
        Args:
            poem_text: 原始藏头诗文本
            
        Returns:
            格式化后的藏头诗文本（每行一句，无标点符号，保持五言或七言结构）
        """
        if not poem_text:
            return ''
        
        # 按行分割
        lines = poem_text.split('\n')
        normalized_lines = []
        
        for line in lines:
            # 去除首尾空白
            original_line = line.strip()
            if not original_line:
                continue
            
            # 移除行首的序号、标点等（如：1.、一、）等）
            line = re.sub(r'^[0-9一二三四五六七八九十]+[.、）)\s]*', '', original_line).strip()
            if not line:
                continue
            
            # 统计原始行中的中文字符数量（用于验证五言或七言）
            chinese_chars = re.findall(r'[\u4e00-\u9fff]', line)
            original_char_count = len(chinese_chars)
            
            # 移除所有中文和英文标点符号，但保留中文字符、数字、字母
            # 注意：只移除标点，不改变字符顺序和字数
            # 五言诗：5个字；七言诗：7个字
            normalized_line = re.sub(r'[，。、；：！？,.;:!?！？，。；：\s]+', '', line)
            
            # 验证格式化后的字数（移除标点后，中文字符数量应该不变）
            normalized_chinese_chars = re.findall(r'[\u4e00-\u9fff]', normalized_line)
            normalized_char_count = len(normalized_chinese_chars)
            
            # 检查是否是有效的诗句
            # 五言：5个字；七言：7个字；也允许其他长度（如4、6、8等，可能是特殊格式）
            # 确保格式化后中文字符数量没有减少（标点被移除是正常的）
            if normalized_line and normalized_char_count >= 4 and normalized_char_count == original_char_count:
                normalized_lines.append(normalized_line)
            elif normalized_line and normalized_char_count >= 4:
                # 如果字符数量有变化，可能是格式问题，但仍然保留（至少4个字）
                normalized_lines.append(normalized_line)
        
        # 返回格式化后的文本（用换行符连接）
        return '\n'.join(normalized_lines)
    
    @staticmethod
    def generate_poem(name: str, gender: str = None) -> str:
        """
        使用MiniMax AI API生成藏头诗（Anthropic兼容接口）
        
        Args:
            name: 员工姓名
            gender: 员工性别（可选，如：'男'、'女'），用于生成更合适的诗句
            
        Returns:
            藏头诗文本（多行，用换行符分隔）
            
        Raises:
            Exception: 如果生成失败，抛出异常
        """
        # 硬编码的MiniMax API配置
        DEFAULT_API_KEY = 'eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.eyJHcm91cE5hbWUiOiJtaW5pbWF4IiwiVXNlck5hbWUiOiJtaW5pbWF4IiwiQWNjb3VudCI6IiIsIlN1YmplY3RJRCI6IjE3NTk0ODIxODAxMDAxNzAxODgiLCJQaG9uZSI6IjE3NTUxMDI3ODgzIiwiR3JvdXBJRCI6IjE3NTk0ODIxODAwOTU5NzU4ODQiLCJQYWdlTmFtZSI6IiIsIk1haWwiOiIiLCJDcmVhdGVUaW1lIjoiMjAyNS0xMi0xMCAxOToxMzo0MyIsIlRva2VuVHlwZSI6MSwiaXNzIjoibWluaW1heCJ9.vFoLedYwNyPdXmtLsU-3gMGRmCxszPIQUDrAzKFEA-WAW4yXEWlGidxDNQn2rSxD-4ex8ho6vrVu8d4Ch7_a9qepr2cXccVGlkdH0qSrsvPx59GfeulJVJc-vq9kLDpK1-3B7wBAxz9LHXObozpHZKP5OPGf6_nXq8McAKPyHiqTCdhCWJPvhceyUJtlM8q2hhqpcpoz9IJuVnsw16Sq57zrJkQxpcQLRBnDR4aiBcoglaQqnPffK9kIFv82EnU3p-6Gg7qiIjLhVPrjKkvvlPnax4mkTbjmo0PqnFIEAlzcaCKOhinLjnZrBEPJXAGJDi-idFzN4dI-LtZBsE_apQ'
        DEFAULT_GROUP_ID = '1759482180095975884'
        DEFAULT_API_URL = 'https://api.minimaxi.com/anthropic'
        
        api_key = DEFAULT_API_KEY
        api_url = DEFAULT_API_URL
        group_id = DEFAULT_GROUP_ID
        
        try:
            # MiniMax Anthropic兼容接口的请求格式
            headers = {
                'x-api-key': api_key,  # MiniMax使用x-api-key而不是Authorization
                'Content-Type': 'application/json'
            }
            
            # 如果有group_id，添加到headers
            if group_id:
                headers['Group-Id'] = group_id
            
            # 构建提示词
            prompt = f"请为{gender}性员工{name}生成一首藏头诗，即每行的第一个字一定是是姓名中的字，要求：\n1. 共{len(name)}行，每行一句，每行只能七个字，**每句字数必须完全相同**，不可混用五言与七言，输出前，请自行校验字数。每行第一个字分别是{name}的每个字，不同的行除了第一个字其余不要出现重复的字\n2. 内容要积极向上，语句要通顺，姓名中的字要和语句充分融合，组词要连贯，适合中文古文以及作诗的仄起平收等要求，适合生日祝福\n3.**自然融合**：藏头的每个字应作为诗句意境的核心，避免生硬嵌入，确保诗句流畅且有画面感。\n4. **主题统一**：全诗围绕一个连贯的主题（如山水、品格、志向等），姓名中的字可延伸为相关意象。\n5. **文学美感**：符合古诗的平仄与节奏感，用词凝练，避免直白解释姓名。\n6. **灵活处理**：若某字难以直接起句，可采用谐音，但不可以调整语序，确保名字中的字在诗句的第一个字。\n7.**韵律感（进阶要求）**：*   尽力兼顾第二、四句末尾字押韵（押平声韵为佳）。*   注意诗句内部的平仄节奏感，避免全是平声或仄声。\n8. 只返回诗句，不要其他说明文字。\n"
            
            # Anthropic兼容格式的请求体
            data = {
                'model': 'MiniMax-M2',  # 使用MiniMax-M2模型
                'max_tokens': 20000,
                'temperature': 1.0,  # 推荐使用1.0
                'system': '你是一位专业的诗人，擅长创作生日祝福藏头诗。根据给定的姓名和性别，创作一首符合古典诗歌规范的藏头诗。核心要求是：**藏头自然融合，风格适配，且格式严整。**',
                'messages': [
                    {
                        'role': 'user',
                        'content': [
                            {
                                'type': 'text',
                                'text': prompt
                            }
                        ]
                    }
                ]
            }
            
            # MiniMax Anthropic兼容接口的完整端点
            # base URL: https://api.minimaxi.com/anthropic
            # 完整端点: https://api.minimaxi.com/anthropic/v1/messages
            endpoint_url = api_url.rstrip('/') + '/v1/messages'
            
            print(f"调用MiniMax API生成藏头诗，员工: {name}, URL: {endpoint_url}")
            print(f"请求Headers: {headers}")
            print(f"请求Body: {data}")
            
            response = requests.post(endpoint_url, json=data, headers=headers, timeout=300)  # 300秒超时，适应AI生成较慢的情况
            print(f"响应状态码: {response.status_code}")
            print(f"响应Headers: {dict(response.headers)}")
            
            response.raise_for_status()
            
            result = response.json()
            print(f"MiniMax API完整响应: {result}")
            print(f"响应类型: {type(result)}")
            print(f"响应键: {result.keys() if isinstance(result, dict) else 'Not a dict'}")
            
            # 解析MiniMax API返回的文本（Anthropic兼容格式）
            poem_text = ''
            
            # 方式1: 检查是否有直接的content字段（Anthropic格式）
            if 'content' in result:
                print(f"找到content字段: {result['content']}")
                content = result['content']
                if isinstance(content, list):
                    for block in content:
                        print(f"处理内容块: {block}")
                        if isinstance(block, dict):
                            if block.get('type') == 'text' and 'text' in block:
                                poem_text += block['text']
                                print(f"提取到文本: {block['text']}")
                elif isinstance(content, str):
                    poem_text = content
                    print(f"content是字符串: {content}")
            
            # 方式2: 检查是否有choices字段（OpenAI格式）
            if not poem_text and 'choices' in result and len(result['choices']) > 0:
                print(f"找到choices字段: {result['choices']}")
                choice = result['choices'][0]
                if isinstance(choice, dict):
                    if 'message' in choice:
                        message = choice['message']
                        if isinstance(message, dict) and 'content' in message:
                            content = message['content']
                            if isinstance(content, list):
                                for block in content:
                                    if isinstance(block, dict) and block.get('type') == 'text' and 'text' in block:
                                        poem_text += block['text']
                            elif isinstance(content, str):
                                poem_text = content
                    elif 'text' in choice:
                        poem_text = choice['text']
            
            # 方式3: 检查是否有直接的text字段
            if not poem_text and 'text' in result:
                poem_text = result['text']
                print(f"找到text字段: {poem_text}")
            
            # 方式4: 检查是否有message字段
            if not poem_text and 'message' in result:
                message = result['message']
                if isinstance(message, dict):
                    if 'content' in message:
                        content = message['content']
                        if isinstance(content, list):
                            for block in content:
                                if isinstance(block, dict) and block.get('type') == 'text' and 'text' in block:
                                    poem_text += block['text']
                        elif isinstance(content, str):
                            poem_text = content
            
            print(f"最终提取的poem_text: {repr(poem_text)}")
            
            if poem_text:
                # 使用统一格式化函数处理诗句
                normalized_poem = PoemService.normalize_poem_format(poem_text)
                
                if normalized_poem:
                    # 按行分割，确保不超过姓名长度的行数
                    lines = normalized_poem.split('\n')
                    # 取前N行（N为姓名长度，最多4行）
                    max_lines = min(len(name), 4) if len(name) >= 2 else 4
                    final_poem = '\n'.join(lines[:max_lines])
                    
                    print(f"成功生成藏头诗（{name}）: {final_poem}")
                    return final_poem
                else:
                    # 如果解析失败，抛出异常
                    raise ValueError(f"AI返回格式不符合预期，返回内容: {poem_text[:200]}")
            else:
                # 如果AI API返回格式不符合预期，抛出异常
                raise ValueError(f"AI返回内容为空，响应: {result}")
                
        except requests.exceptions.RequestException as e:
            error_msg = f"AI API请求失败: {e}"
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_detail = e.response.json()
                    error_msg += f"，错误详情: {error_detail}"
                except:
                    error_msg += f"，错误响应: {e.response.text[:200]}"
            print(error_msg)
            raise Exception(error_msg)
        except Exception as e:
            import traceback
            error_msg = f"AI生成藏头诗失败: {e}\n{traceback.format_exc()}"
            print(error_msg)
            raise Exception(error_msg)
