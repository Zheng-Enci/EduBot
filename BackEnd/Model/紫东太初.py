import json

import requests
from flask import Flask, request


def get_ai_output_fun(user_input: str, system_prompt: str = ''):
    api = 'https://ai-maas.wair.ac.cn/maas/v1/chat/completions'
    params = {
        'model': 'taichu_llm',
        'messages': [
            {"role": "user", "content": user_input}
        ],
        'stream': False,
    }
    if system_prompt:
        params['messages'].append({"role": "system", "content": system_prompt})

    headers = {'Authorization': f'Bearer gdszeehcbhjrz84i5wfk2u9h'}
    response = requests.post(
        api,
        json = params,
        headers = headers,
        stream = False,
    )

    # 检查响应状态码
    if response.status_code == 200:
        response.encoding = 'utf-8'  # 设置响应编码
        return json.loads(response.text)['choices'][0]['message']['content']
    else:
        print(f'AI 接口调用失败，状态码：{response.status_code}')
        print(response.text)
        return 'AI 接口调用失败'

app = Flask(__name__)

@app.route('/get_ai_output', methods = ['POST'])
def get_ai_output():
    user_input = request.form.get('user_input')
    system_prompt = request.form.get('system_prompt')
    if system_prompt:
        return get_ai_output_fun(user_input, system_prompt)
    return get_ai_output_fun(user_input)

if __name__ == '__main__':
    app.run(
        debug = False,
        host = input('Please input the host you want to run:'),
        port = eval(input('Please input the port you want to run:'))
    )