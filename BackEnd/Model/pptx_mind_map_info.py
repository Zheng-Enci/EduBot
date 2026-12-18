from flask import Flask, request, jsonify
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate
from openai import OpenAI
from pydantic import BaseModel, Field
from typing import List, Optional
import requests
import json
import re
import os

client = OpenAI(
        api_key = os.environ.get("DASHSCOPE_API_KEY", ""),
        base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1",
    )

class MindMapNode(BaseModel):
    id: str = Field(..., description = "节点唯一标识")
    topic: str = Field(..., description = "节点显示内容")
    children: Optional[List['MindMapNode']] = Field(
        None,
        description = "子节点列表（可选）"
    )

def get_ai_output_fun_by_tong_yi_qian_wen(user_input: str):

    message = [{"role": "user", "content": user_input}]

    completion = client.chat.completions.create(
        # 模型列表：https://help.aliyun.com/zh/model-studio/getting-started/models
        model = "qwen-turbo",
        messages = message
        # Qwen3模型通过enable_thinking参数控制思考过程（开源版默认True，商业版默认False）
        # 使用Qwen3开源版模型时，若未启用流式输出，请将下行取消注释，否则会报错
        # extra_body={"enable_thinking": False},
    )
    result = json.loads(completion.model_dump_json())['choices'][0]['message']['content']
    try:
        return json.loads(result)
    except json.JSONDecodeError:
        json_match = re.search(r'```json\s*({.*?})\s*```', result, re.DOTALL)
        return json.loads(json_match.group(1)) if json_match else ""

def get_ai_output_fun_by_zi_dong_tai_chu(user_input: str) -> str or dict:
    api = 'https://ai-maas.wair.ac.cn/maas/v1/chat/completions'
    params = {
        'model': 'taichu_llm',
        'messages': [{"role": "user", "content": user_input}],
        'stream': False,
    }
    headers = {'Authorization': 'Bearer pkt0eo9iu35q4sz16q3e2vw7'}
    response = requests.post(api, json = params, headers = headers, stream = False)

    if response.status_code == 200:
        ai_output = response.json()['choices'][0]['message']['content']
        try:
            return json.loads(ai_output)
        except json.JSONDecodeError:
            json_match = re.search(r'```json\s*({.*?})\s*```', ai_output, re.DOTALL)
            return json.loads(json_match.group(1)) if json_match else ""
    else:
        return ""

def generate_mind_map(texts: list) -> dict:
    parser = PydanticOutputParser(pydantic_object = MindMapNode)
    prompt_template = """
    你是一个专业的数据结构化专家，根据PPT内容生成思维导图结构。

    PPT文本内容：
    {texts}

    请严格按照以下要求生成：
    1. 必须是树形JSON结构
    2. 包含id、topic、children字段
    3. 使用合理的层级结构
    4. 保持专业的技术文档风格

    {format_instructions}
    """
    full_prompt = PromptTemplate(
        template = prompt_template,
        input_variables = ["texts"],
        partial_variables = {"format_instructions": parser.get_format_instructions()}
    ).format(texts = texts)

    for _ in range(4):
        try:
            ai_output = get_ai_output_fun_by_tong_yi_qian_wen(full_prompt)
            validated_data = MindMapNode(**ai_output)
            return validated_data.model_dump()
        except Exception as e:
            with open('pptx_mind_map_info.log', 'a') as f:  # 使用英文日志文件名
                f.write(f"{str(e)}\n")
            continue
    return {"id": "root", "topic": "生成失败", "children": []}

app = Flask(__name__)

@app.route('/get_pptx_mind_maps', methods = ['POST'])
def get_ppts_mind_maps():
    texts = request.form.get('texts')
    texts = texts
    mind_map = generate_mind_map(texts)
    return jsonify(mind_map)

if __name__ == '__main__':
    app.run(
        debug = False,
        host = input('Please input the host you want to use: '),
        port = eval(input('Please input the port number you want to use: '))
    )

