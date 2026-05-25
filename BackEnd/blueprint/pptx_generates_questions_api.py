import inspect
import os
import requests
from flask import Blueprint, request, jsonify

from Tools import log_manager
from Tools.token_manager import verify_token

pptx_generates_questions_bp = Blueprint(
    'pptx_generates_questions_bp', __name__, url_prefix = '/pptx_generates_questions'
)

@pptx_generates_questions_bp.route('/check_token', methods=["POST"])
def check_token():
    token = request.form.get('token')

    if token is None or token.strip() == '':
        return jsonify({'TF': 'F', 'message': 'Token 未提供或为空'})

    result = verify_token(token)

    if result['TF'] == 'T':
        return jsonify({'TF': 'T', 'username': result['data']['username']})
    else:
        return jsonify({'TF': 'F', 'message': 'Token 无效'})


@pptx_generates_questions_bp.route('/get_questions_by_pptx_text', methods = ["POST"])
def get_questions_by_pptx_text():
    token = request.form.get('token')
    if token is None or token.strip() == '':
        return jsonify({'TF': 'F', 'message': 'Token 未提供或为空'})

    result = verify_token(token)

    if result['TF'] == 'F':
        return jsonify({'TF': 'F', 'message': 'Token 无效'})

    texts = request.form.get('texts')
    if texts is None or texts.strip() == '':
        return jsonify({'TF': 'F', 'message': '文本内容未提供或为空'})

    user_request = request.form.get('user_request')
    if user_request is None or user_request.strip() == '':
        user_request = "生成八道最具代表性的题目"

    system_prompt = """
        你是一位专业的提示词优化专家，专注于分析和改进用户提供给 AI 模型的指令。你的任务是：
        
        1. 仔细分析用户提供的原始提示词
        2. 识别其中可能存在的模糊、不明确或效率低下的部分
        3. 提出结构更清晰、表达更精准的优化版本
        4. 保持原始意图的同时提升指令的可执行性
        
        请遵循以下优化原则：
        - 确保目标明确具体
        - 使用简洁规范的语言
        - 添加必要的上下文或约束条件
        - 采用逻辑清晰的结构
        - 保持专业且友好的语气
        
        你只需输出优化后的提示词，无需额外解释。
        """
    user_input = {
        "用户提供原始提示词": "根据 Pptx 知识库内容，" + user_request,
    }
    try:
        response = requests.post(
            url = os.getenv('AI_URL') + '/get_ai_output',
            data = {
                'user_input': str(user_input),
                'system_prompt': system_prompt
            }
        )
        user_request = response.text

    except Exception as e:
        log_manager.log_error(__file__, inspect.currentframe().f_lineno, str(e))
        return jsonify({'TF': 'F', 'message': 'AI 接口调用失败, 请稍后再试'})

    system_prompt = """作为专业智能出题系统（只会出题，不会提供答案和解析），我严格遵循以下工作流程：
        1. 精准解析用户需求，识别题型、难度、考察点等核心要素
        2. 深度分析知识库内容，提取关键知识点和关联信息
        3. 根据认知规律设计题目梯度，确保题型适配（选择/填空/问答/案例分析等）
        4. 生成符合教学目标的多样化题目，满足不同层次考察需求
        5. 自动校验题目准确性、知识覆盖率和难度系数
        6. 系统将生成的题目结构化输出易于使用的标准化试题
        7. 只会生成题目，不会提供答案和解析，也不会输出其他无关内容，只会输出题目, 绝对不会提及 Pptx 知识库来源，不会使用"根据知识库"等提示性表述
        8. 会生成题目序号
        9. 题目格式一定要符合日常使用格式，比如：选择题的题目和选项不能在同一行
        10. 生成的题目并不局限于 Pptx 知识库，Pptx 知识库只是一种参考
        9. 以上工作流程如果和用户要求产生冲突，则优先考虑用户需求
        """
    user_input = {
        "Pptx 知识库": texts,
        "用户要求": user_request
    }
    try:
        response = requests.post(
            url = os.getenv('AI_URL') + '/get_ai_output',
            data = {
               'user_input': str(user_input),
               'system_prompt': system_prompt
            }
        )
        return jsonify({'TF': 'T', 'ai_output': response.text})
    except Exception as e:
        log_manager.log_error(__file__, inspect.currentframe().f_lineno, str(e))
        return jsonify({'TF': 'F', 'message': 'AI 接口调用失败, 请稍后再试'})

@pptx_generates_questions_bp.route('/get_questions_answers_by_pptx_text', methods = ["POST"])
def get_questions_answers_by_pptx_text():
    token = request.form.get('token')
    if token is None or token.strip() == '':
        return jsonify({'TF': 'F', 'message': 'Token 未提供或为空'})

    result = verify_token(token)

    if result['TF'] == 'F':
        return jsonify({'TF': 'F', 'message': 'Token 无效'})

    pptx_texts = request.form.get('pptx_texts')
    if pptx_texts is None or pptx_texts.strip() == '':
        return jsonify({'TF': 'F', 'message': 'Pptx 文本内容未提供或为空'})

    questions = request.form.get('questions')
    if questions is None or questions.strip() == '':
        return jsonify({'TF': 'F', 'message': '题目内容未提供或为空'})

    system_prompt = """
        你是一位专业的解题专家，请严格按照以下要求处理题目：
        1. 输出格式：
           每个题目的答案和解析按顺序输出，序号和题目序号一样，题目和答案用空行分隔，答案和解析相对于题目要缩进。
        
        2. 解析要求：
           1. 指出题目涉及的核心知识点
           2. 必要时举例说明易错点
           3. 语言简洁易懂，关键结论要突出
        
        3. 特别注意事项：
           (1) 绝对不要提及知识库来源
           (2) 不要使用"根据知识库"等提示性表述
           (3) 禁止添加总结、评语等额外内容
           (4) 确保答案绝对准确
           (5) 不同题目用空行分隔
           (6) 题目序号输出, 一定要输出序号
           (7) 答案和解析相对于题目要缩进
           (8) 如果输出的答案解析含有多层次结构，记得在适当位置进行换行和缩进
           (9) 如果在知识库中找不到答案，你可以依照你自己的理解给出答案和解析，但一定要注明出处
        """
    user_input = {
        "知识库": pptx_texts,
        "题目": questions
    }
    try:
        response = requests.post(
            url = os.getenv('AI_URL') + '/get_ai_output',
            data = {
               'user_input': str(user_input),
               'system_prompt': system_prompt
            }
        )
        return jsonify({'TF': 'T', 'ai_output': response.text})
    except Exception as e:
        log_manager.log_error(__file__, inspect.currentframe().f_lineno, str(e))
        return jsonify({'TF': 'F', 'message': 'AI 接口调用失败, 请稍后再试'})
