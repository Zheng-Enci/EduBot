import inspect
import json

from flask import Blueprint, request, jsonify

from Tools import log_manager
from Tools.token_manager import verify_token
from Model.pptx_mind_map_info import generate_mind_map  # 直接导入思维导图生成函数

pptx_generates_mind_maps_bp = Blueprint(
    'pptx_generates_mind_maps_bp', __name__, url_prefix='/pptx_generates_mind_maps')


@pptx_generates_mind_maps_bp.route('/check_token', methods=["POST"])
def check_token():
    token = request.form.get('token')

    if token is None or token.strip() == '':
        return jsonify({'TF': 'F', 'message': 'Token 未提供或为空'})

    result = verify_token(token)

    if result['TF'] == 'T':
        return jsonify({'TF': 'T', 'username': result['data']['username']})
    else:
        return jsonify({'TF': 'F', 'message': 'Token 无效'})


@pptx_generates_mind_maps_bp.route('/get_pptx_mind_maps', methods=["POST"])
def upload_ppts_file():
    token = request.form.get('token')
    if token is None or token.strip() == '':
        return jsonify({'TF': 'F', 'message': 'Token 未提供或为空'})

    result = verify_token(token)

    if result['TF'] == 'F':
        return jsonify({'TF': 'F', 'message': 'Token 无效'})

    texts = request.form.get('texts')
    if texts is None or texts.strip() == '':
        return jsonify({'TF': 'F', 'message': '文本内容未提供或为空'})

    try:
        mind_map = generate_mind_map(texts)  # 直接调用思维导图生成函数
        return jsonify({'TF': 'T', 'ai_output': mind_map})
    except Exception as e:
        log_manager.log_error(
            __file__, inspect.currentframe().f_lineno, str(e))
        return jsonify({'TF': 'F', 'error': '生成思维导图接口调用失败'})
