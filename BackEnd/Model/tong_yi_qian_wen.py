import json

from flask import Flask, request
from openai import OpenAI

client = OpenAI(
    # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key="sk-xxx",
    api_key='sk-ws-H.EMMMYHL.K4e5.MEUCIFHOhi-MTp3M1QZUNyPsJjvAL4PRXO-mTXoCIKNUtKwOAiEAwOjBwgaTZfSLT04kMj6zHU9OiB5Ru0JXxxQc5CvQxxk',
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)


def get_ai_output_fun(user_input: str, system_prompt: str = ''):
    if not system_prompt:
        message = [{"role": "user", "content": user_input}]
    else:
        message = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_input},
        ]
    completion = client.chat.completions.create(
        # 模型列表：https://help.aliyun.com/zh/model-studio/getting-started/models
        model="qwen-turbo",
        messages=message
        # Qwen3模型通过enable_thinking参数控制思考过程（开源版默认True，商业版默认False）
        # 使用Qwen3开源版模型时，若未启用流式输出，请将下行取消注释，否则会报错
        # extra_body={"enable_thinking": False},
    )
    result = json.loads(completion.model_dump_json())[
        'choices'][0]['message']['content']
    return result


app = Flask(__name__)


@app.route('/get_ai_output', methods=['POST'])
def get_ai_output():
    user_input = request.form.get('user_input')
    system_prompt = request.form.get('system_prompt')
    if system_prompt:
        return get_ai_output_fun(user_input, system_prompt)
    return get_ai_output_fun(user_input)


if __name__ == '__main__':
    app.run(
        debug=False,
        host=input('Please input the host you want to run:'),
        port=int(input('Please input the port you want to run:'))
    )
