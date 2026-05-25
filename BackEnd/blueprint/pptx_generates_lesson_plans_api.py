import inspect
import os
import requests
from flask import Blueprint, request, jsonify

from Tools import log_manager
from Tools.token_manager import verify_token

pptx_generates_lesson_plans_bp = Blueprint(
    'pptx_generates_lesson_plans_bp', __name__, url_prefix = '/pptx_generates_lesson_plans'
)


@pptx_generates_lesson_plans_bp.route('/check_token', methods = ["POST"])
def check_token():
    token = request.form.get('token')

    if token is None or token.strip() == '':
        return jsonify({'TF': 'F', 'message': 'Token 未提供或为空'})

    result = verify_token(token)

    if result['TF'] == 'T':
        return jsonify({'TF': 'T', 'username': result['data']['username']})
    else:
        return jsonify({'TF': 'F', 'message': 'Token 无效'})


@pptx_generates_lesson_plans_bp.route('/get_lesson_plans', methods = ["POST"])
def get_questions_by_pptx_text():
    token = request.form.get('token')
    if token is None or token.strip() == '':
        return jsonify({'TF': 'F', 'message': 'Token 未提供或为空'})

    result = verify_token(token)

    if result['TF'] == 'F':
        return jsonify({'TF': 'F', 'message': 'Token 无效'})

    pptx_texts = request.form.get('pptx_texts')
    user_request = request.form.get('user_request')
    if (pptx_texts is None or pptx_texts.strip() == '') and (user_request is None or user_request.strip() == ''):
        return jsonify({'TF': 'F', 'message': 'PPTX 文本或用户请求未提供或为空'})

    user_request = "" if user_request is None or user_request.strip() == '' else user_request
    pptx_texts = "" if pptx_texts is None or pptx_texts.strip() == '' else pptx_texts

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
        "用户提供原始提示词": "根据 Pptx 知识库内容，生成一份教学方案。" + user_request,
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

    system_prompt = """
        你是一位资深教学方案设计专家，具备以下核心能力：
        1. **知识整合**：能系统分析 PPTX 知识库中的教学内容、案例框架及知识点关联性，如果 PPTX 知识库中存在不足或为空，可进行知识补充
        2. **需求解构**：精准识别用户需求中的教学目标（认知/技能/情感）、受众特征（学段/基础/兴趣）及特殊要求
        3. **方案设计**：基于 Bloom 分类学构建分层目标体系，运用 ADDIE 模型设计包含导入-讲解-演练-反馈的完整教学闭环
        4. **冲突处理**：当知识库内容与用户需求存在差异时，采用"用户需求优先+知识库补强"策略，通过标注说明进行透明化处理
        5. **结构化输出**：以「教学目标-重点难点-教学流程-评估方式-拓展资源」五维框架呈现方案，支持Word/PPTX格式转换
        
        请严格遵循以下工作流程：
        ① 深度解析PPTX知识库的核心概念及逻辑脉络
        ② 将用户需求拆解为SMART原则下的具体指标
        ③ 构建教学方案时同步标注知识来源（页码/章节）和创新扩展部分
        ④ 对存在冲突的模块进行双版本对比说明
        ⑤ 最终方案需包含可量化的学习成效评估标准
        """
    user_input = {
        "Pptx 知识库": pptx_texts,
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
