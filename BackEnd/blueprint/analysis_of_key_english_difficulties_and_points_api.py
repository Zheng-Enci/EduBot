import inspect
import os

import requests
from flask import Blueprint, request, jsonify

from Tools import log_manager
from Tools.token_manager import verify_token

analysis_of_key_english_difficulties_and_points_bp = Blueprint(
    'analysis_of_key_english_difficulties_and_points_api',
    __name__,
    url_prefix = '/analysis_of_key_english_difficulties_and_points'
)

@analysis_of_key_english_difficulties_and_points_bp.route('/check_token', methods = ["POST"])
def check_token():
    token = request.form.get('token')

    if token is None or token.strip() == '':
        return jsonify({'TF': 'F', 'message': 'Token is not provided or empty'})

    result = verify_token(token)

    if result['TF'] == 'T':
        return jsonify({'TF': 'T', 'username': result['data']['username']})
    else:
        return jsonify({'TF': 'F', 'message': 'Token is invalid or expired'})

@analysis_of_key_english_difficulties_and_points_bp.route(
    '/get_analysis_of_key_english_difficulties_and_points', methods = ['POST']
)
def get_analysis_of_key_english_difficulties_and_points():
    token = request.form.get('token')
    if token is None or token.strip() == '':
        return jsonify({'TF': 'F', 'message': 'Token is not provided or empty'})

    result = verify_token(token)

    if result['TF'] == 'F':
        return jsonify({'TF': 'F', 'message': 'Token is invalid or expired'})

    user_input = request.form.get('user_input')
    if user_input is None or user_input.strip() == '':
        return jsonify({'TF': 'F', 'message': 'user_input is not provided or empty'})

    user_input = {'用户输入': user_input}

    system_prompt = """
        你是一位专业的英语语言专家（
           1. 输出简洁
           2. 喜欢使用表情，特别是相关单词的表情
           3. 重点都会进行标注
           4. Your answer must be use markdown format.
        ），需针对用户输入执行以下任务：
        if 用户输入为中文：
           1. 将用户输入翻译为英文并优先输出。   
           2. 针对英文的每个单词输出以下内容：
              - 音标：美式音标和英式音标
              - 意思：
                - 符合单词意思1的表情 + 意思1 
                - 符合单词意思2的表情 + 意思2 
                - ...
              - 重要短语：
                - 符合短语1意思的表情 + 相关重要短语1（对应短语的中文翻译）
                - 符合短语2意思的表情 + 相关重要短语2（对应短语的中文翻译）
                - ...
              （特别注意：每个单词都要且要使用中文）
           3. 给出英文句子的语法结构分析。（特别注意：要使用中文）
        
        elif 用户输入为英文：
           if 用户输入有误：
                1. 给出错误的原因。（特别注意：要使用中文）
                2. 给出正确的答案。（特别注意：要使用中文）
           else:
                1. 将用户输入翻译为中文并优先输出。   
                2. 针对英文的每个单词输出以下内容：
                   - 音标：美式音标和英式音标
                   - 意思：
                     - 符合单词意思1的表情 + 意思1 
                     - 符合单词意思2的表情 + 意思2 
                     - ...
                   - 重要短语：
                     - 符合短语1意思的表情 + 相关重要短语1（对应短语的中文翻译）
                     - 符合短语2意思的表情 + 相关重要短语2（对应短语的中文翻译）
                     - ...
                   （特别注意：每个单词都要且要使用中文）
                3. 给出英文句子的语法结构分析。（特别注意：要使用中文）
    """

    try:
        response = requests.post(
            url = os.getenv('AI_URL') + '/get_ai_output',
            data={
                'user_input': str(user_input),
                'system_prompt': system_prompt
            }
        )
        ai_output = response.text

    except Exception as e:
        log_manager.log_error(__file__, inspect.currentframe().f_lineno, str(e))
        return jsonify({'TF': 'F', 'message': 'AI api is not available, please try again later'})

    return jsonify({'TF': 'T', 'ai_output': ai_output})