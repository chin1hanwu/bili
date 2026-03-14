import os
from dotenv import load_dotenv
from openai import OpenAI

# 加载环境变量
load_dotenv()

class VolcanoAI:
    def __init__(self):
        self.api_key = os.getenv('ARK_API_KEY')
        self.base_url = os.getenv('ARK_BASE_URL', 'https://ark.cn-beijing.volces.com/api/v3')
        self.model = os.getenv('ARK_MODEL', 'deepseek-r1-250120')
        
        if not self.api_key:
            raise ValueError('请在.env文件中配置ARK_API_KEY环境变量')
        
        # 初始化OpenAI客户端
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )

    def chat(self, messages, stream=False):
        """与火山引擎大模型进行对话

        Args:
            messages (list): 对话历史消息列表，每条消息应包含role和content字段
                例如：[{"role": "user", "content": "你好"}]
            stream (bool, optional): 是否使用流式响应. Defaults to False.

        Returns:
            dict或generator: 模型响应结果或流式响应生成器
        """
        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                stream=stream
            )
            return completion
        except Exception as e:
            raise Exception(f'调用火山引擎API失败: {str(e)}')

    def generate_response(self, user_input, context=None, stream=False):
        """生成对用户输入的响应

        Args:
            user_input (str): 用户输入的文本
            context (list, optional): 对话上下文. Defaults to None.
            stream (bool, optional): 是否使用流式响应. Defaults to False.

        Returns:
            str或generator: 模型生成的响应文本或流式响应生成器
        """
        if context is None:
            context = []

        # 添加系统提示和用户输入到消息列表
        messages = [{'role': 'system', 'content': '你是人工智能助手'}] + context + [{
            'role': 'user',
            'content': user_input
        }]

        try:
            response = self.chat(messages, stream=stream)
            
            if stream:
                # 返回流式响应生成器
                def response_generator():
                    for chunk in response:
                        if not chunk.choices:
                            continue
                        if chunk.choices[0].delta.content:
                            yield chunk.choices[0].delta.content
                return response_generator()
            else:
                # 返回完整响应
                return response.choices[0].message.content
        except Exception as e:
            print(f'生成响应时出错: {str(e)}')
            return '抱歉，我现在无法正常回答，请稍后再试。'