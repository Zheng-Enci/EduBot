from flask import Blueprint, request, jsonify
from flask import render_template
import os
from Tools.token_manager import verify_token
from blueprint_dao.video_precessing_result_sql import get_video_messages_by_user_id

video_processing_result_bp = Blueprint('video_processing_result', __name__, url_prefix = '/video_processing_result')


@video_processing_result_bp.route('/check_token', methods = ['POST'])
def check_token():
    token = request.form.get('token')

    if token is None or token.strip() == '':
        return jsonify({'TF': 'F', 'message': 'Token 未提供'})

    result = verify_token(token)

    if result['TF'] == 'F':
        return jsonify({'TF': 'F'})
    else:
        return jsonify({'TF': 'T'})

@video_processing_result_bp.route('/get_video_messages', methods = ['POST'])
def get_videos_id_name_and_is_processed():
    token = request.form.get('token')
    if token is None or token.strip() == '':
        return jsonify({'TF': 'F', 'message': 'Token 未提供'})
    result = verify_token(token)

    if result['TF'] == 'F':
        return jsonify({'TF': 'F', 'message': result['error']})

    user_id = result['data']['id']
    # 数据示例[{'id': 1, 'user_id': 1, 'video_name': 'video1', class: [stand,head_on_desk,use_phone,look_up], 'seconds': 10, is_processed': 1}]
    result = get_video_messages_by_user_id(user_id)
    if result['TF'] == 'F':
        print(result['error'])
        return jsonify({'TF': 'F', 'message': '服务器内部错误'})
    else:
        result = result['videos']

    for i in result:
        for j in range(len(i['classes'])):
            if i['classes'][j] == 'stand':
                i['classes'][j] = '站立'
            if i['classes'][j] == 'head_on_desk':
                i['classes'][j] = '趴桌'
            if i['classes'][j] == 'use_phone':
                i['classes'][j] = '使用手机'
            if i['classes'][j] == 'look_up':
                i['classes'][j] = '抬头'

        if i['is_processed'] == 1:
            i['is_processed'] = '已分析'
        else:
            i['is_processed'] = '正在分析'

    return jsonify({'TF': 'T', 'data': result})
