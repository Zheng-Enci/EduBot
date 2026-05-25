import inspect
import io
import os

import cv2
import requests
from flask import Blueprint, request, jsonify, send_file

from Tools import log_manager
from Tools.token_manager import verify_token
from blueprint_dao import show_video_processed_result_sql

show_video_processed_result_bp = Blueprint('show_video_processed_result_api', __name__, url_prefix = '/show_video_processed_result')


@show_video_processed_result_bp.route('/get_video_processed_result', methods = ['POST'])
def get_video_processed_result():
    token = request.form.get('token')
    if token is None or token.strip() == '':
        return {'TF': 'F', 'message': '未传入 token 值或 token 值为空'}

    result = verify_token(token)
    if result.get('TF') == 'F':
        return jsonify({'TF': 'F', 'message': 'token 已过期或 token 值不正确'})
    request_user_id = result['data']['id']

    video_id = request.form.get('video_id')
    if video_id is None or video_id.strip() == '':
        return {'TF': 'F', 'message': '未传入 video_id 值或 video_id 值为空'}
    if not video_id.isdigit():
        return {'TF': 'F', 'message': 'video_id 值不是数字'}
    video_id = int(video_id)

    result = show_video_processed_result_sql.get_user_id_by_video_id(video_id)
    if result['TF'] == 'F':
        print(result['error'])
        return jsonify({'TF': 'F', 'message': '服务器内部错误'})
    else:
        if not result['user_id']:
            return jsonify({'TF': 'F', 'message': '未找到该视频'})

    if request_user_id != result['user_id']:
        return jsonify({'TF': 'F', 'message': '无权访问该视频'})

    result = show_video_processed_result_sql.get_seconds_by_video_id(video_id)
    if result['TF'] == 'F':
        print(result['error'])
        return jsonify({'TF': 'F', 'message': '服务器内部错误'})
    seconds = result['seconds']

    result = show_video_processed_result_sql.get_video_processed_result_by_video_id(video_id)
    if result['TF'] == 'F':
        print(result['error'])
        return jsonify({'TF': 'F', 'message': '服务器内部错误'})
    else:
        processed_result = result['processed_result']
        processed_result = eval(processed_result)
        result = []

        if 'num_of_people' in processed_result:
            num_of_people = [{
                '时间点': (i + 1) * seconds,
                '总人数': processed_result['num_of_people'][i]
            } for i in range(len(processed_result['num_of_people']))]
            result.append(num_of_people)

        if 'stand' in processed_result:
            stand_num = [{
                '时间点': (i + 1) * seconds,
                '站立人数': processed_result['stand'][i]
            } for i in range(len(processed_result['stand']))]
            result.append(stand_num)

        if 'use_phone' in processed_result:
            play_phone_num = [{
                '时间点': (i + 1) * seconds,
                '使用手机人数': processed_result['use_phone'][i]
            } for i in range(len(processed_result['use_phone']))]
            result.append(play_phone_num)

        if 'head_on_desk' in processed_result:
            head_on_desk_num = [{
                '时间点': (i + 1) * seconds,
                '趴桌人数': processed_result['head_on_desk'][i]
            } for i in range(len(processed_result['head_on_desk']))]
            result.append(head_on_desk_num)

        if 'look_up' in processed_result:
            look_up_num = [{
                '时间点': (i + 1) * seconds,
                '抬头人数': processed_result['look_up'][i]
            } for i in range(len(processed_result['look_up']))]
            result.append(look_up_num)
        return jsonify({'TF': 'T', 'processed_result': result})

@show_video_processed_result_bp.route('/check_token', methods = ['POST'])
def check_token():
    token = request.form.get('token')
    if token is None or token.strip() == '':
        return {'TF': 'F', 'message': '未传入 token 值或 token 值为空'}

    result = verify_token(token)
    if result.get('TF') == 'F':
        return jsonify({'TF': 'F', 'message': 'token 已过期或 token 值不正确'})
    else:
        return jsonify({'TF': 'T'})

@show_video_processed_result_bp.route('/get_ai_analysis_result', methods = ['POST'])
def get_ai_analysis_result():
    token = request.form.get('token')
    if token is None or token.strip() == '':
        return {'TF': 'F', 'message': '未传入 token 值或 token 值为空'}

    result = verify_token(token)
    if result.get('TF') == 'F':
        return jsonify({'TF': 'F', 'message': 'token 已过期或 token 值不正确'})

    text = request.form.get('text')
    if text is None or text.strip() == '':
        return {'TF': 'F', 'message': '未传入 text 值或 text 值为空'}

    user_input = {
        '你的身份': '善于分析课堂数据的智能助手小智',
        '课堂数据': text,
        '要求': '''
                1.以小智的身份, 对课堂数据进行详细的分析，指出优缺点，并给出建议。
                2.你的输出不能是 Markdown 格式。
            '''
    }
    try:
        response = requests.post(url = os.getenv('AI_URL') + '/get_ai_output', data = {'user_input': str(user_input)})
        return jsonify(response.text)
    except Exception as e:
        log_manager.log_error(__file__, inspect.currentframe().f_lineno, str(e))
        return jsonify('AI 接口调用失败')

@show_video_processed_result_bp.route('/get_video', methods = ['POST'])
def get_video():
    token = request.form.get('token')
    if token is None or token.strip() == '':
        return jsonify({'message': '未传入 token 值或 token 值为空'})
    result = verify_token(token)
    if result.get('TF') == 'F':
        return jsonify({'message': 'token 已过期或 token 值不正确'})
    user_id = result['data']['id']

    video_id = request.form.get('video_id')
    if video_id is None or video_id.strip() == '':
        return jsonify({'message': '未传入 video_id 值或 video_id 值为空'})
    if not video_id.isdigit():
        return jsonify({'message': 'video_id 值不是数字'})
    video_id = int(video_id)

    result = show_video_processed_result_sql.get_video_name_by_video_id(video_id)
    if not result['TF']:
        return jsonify({'message': result['message']})

    video_name = result['video_name']
    video_path = os.path.join('static/videos', str(user_id) + '_' + video_name)

    if not os.path.exists(video_path):
        return jsonify({'message': '该视频文件不存在'})

    return send_file(video_path)

@show_video_processed_result_bp.route('/get_video_image_paths', methods = ['POST'])
def get_video_image_paths():
    token = request.form.get('token')
    if token is None or token.strip() == '':
        return jsonify({'TF': 'F', 'message': '未传入 token 值或 token 值为空'})
    result = verify_token(token)
    if result.get('TF') == 'F':
        return jsonify({'TF': 'F', 'message': 'token 已过期或 token 值不正确'})
    user_id = result['data']['id']

    video_id = request.form.get('video_id')
    if video_id is None or video_id.strip() == '':
        return jsonify({'TF': 'F','message': '未传入 video_id 值或 video_id 值为空'})
    if not video_id.isdigit():
        return jsonify({'TF': 'F','message': 'video_id 值不是数字'})
    video_id = int(video_id)

    result = show_video_processed_result_sql.get_video_name_by_video_id(video_id)
    if not result['TF']:
        return jsonify({'TF': 'F','message': result['message']})

    video_name = result['video_name']
    image_dir_path = os.path.join('static/video_images', str(user_id) + '_' + video_name[:video_name.rfind('.')])

    if not os.path.exists(image_dir_path):
        return jsonify({'TF': 'F','message': '未找到该视频的图片文件'})

    image_paths = []
    for file_name in os.listdir(image_dir_path):
        image_paths.append(os.path.join(image_dir_path, file_name))

    return jsonify({'TF': 'T', 'image_paths': image_paths})

@show_video_processed_result_bp.route('/get_video_image', methods = ['POST'])
def get_video_image():
    token = request.form.get('token')
    if token is None or token.strip() == '':
        return jsonify({'message': '未传入 token 值或 token 值为空'})
    result = verify_token(token)
    if result.get('TF') == 'F':
        return jsonify({'message': 'token 已过期或 token 值不正确'})

    image_path = request.form.get('image_path')
    if image_path is None or image_path.strip() == '':
        return jsonify({'message': '未传入 image_path 值或 image_path 值为空'})
    if not os.path.exists(image_path):
        return jsonify({'message': '图片文件不存在'})

    return send_file(image_path)

@show_video_processed_result_bp.route('/process_image', methods = ['POST'])
def process_image():
    token = request.form.get('token')
    if token is None or token.strip() == '':
        return jsonify({'TF': 'F', 'message': '未传入 token 值或 token 值为空'})
    result = verify_token(token)
    if result.get('TF') == 'F':
        return jsonify({'TF': 'F','message': 'token 已过期或 token 值不正确'})

    classes = request.form.get('classes')
    if classes is None or classes.strip() == '':
        return jsonify({'TF': 'F', 'message': '未传入 classes 值或 classes 值为空'})

    try:
        if type(eval(classes)) is not list:
            return jsonify({'TF': 'F','message': 'classes 值不是列表类型'})
    except Exception as e:
        return jsonify({'TF': 'F','message': 'classes 值不是列表类型 ' + str(e)})

    image_file = request.files.get('image')
    if not image_file:
        return jsonify({'TF': 'F','message': '未传入 image 文件'})

    image_data = image_file.read()
    files = {
        'image': (image_file.filename, io.BytesIO(image_data), image_file.mimetype)
    }
    data = {'classes': classes}
    try:
        response = requests.post(os.getenv('IMAGE_PROCESSING_BASE_API_URL') + '/process_image', files = files, data = data)
        return jsonify({'TF': 'T','data': response.json()})
    except Exception as e:
        log_manager.log_error(__file__, inspect.currentframe().f_lineno, str(e))
        return jsonify({'TF': 'F','message': '请求图片处理服务失败 '+ str(e)})

@show_video_processed_result_bp.route('/get_video_classes', methods = ['POST'])
def get_video_classes():
    token = request.form.get('token')
    if token is None or token.strip() == '':
        return jsonify({'TF': 'F', 'message': '未传入 token 值或 token 值为空'})
    result = verify_token(token)
    if result.get('TF') == 'F':
        return jsonify({'TF': 'F','message': 'token 已过期或 token 值不正确'})

    video_id = request.form.get('video_id')
    if video_id is None or video_id.strip() == '':
        return jsonify({'TF': 'F','message': '未传入 video_id 值或 video_id 值为空'})
    if not video_id.isdigit():
        return jsonify({'TF': 'F','message': 'video_id 值不是数字'})
    video_id = int(video_id)

    result = show_video_processed_result_sql.get_video_classes_by_video_id(video_id)
    if not result['TF']:
        return jsonify({'TF': 'F','message': result['message']})
    return jsonify({'TF': 'T', 'classes': result['classes']})

@show_video_processed_result_bp.route('/get_video_seconds', methods = ['POST'])
def get_video_seconds():
    token = request.form.get('token')
    if token is None or token.strip() == '':
        return jsonify({'TF': 'F', 'message': '未传入 token 值或 token 值为空'})
    result = verify_token(token)
    if result.get('TF') == 'F':
        return jsonify({'TF': 'F','message': 'token 已过期或 token 值不正确'})

    video_id = request.form.get('video_id')
    if video_id is None or video_id.strip() == '':
        return jsonify({'TF': 'F','message': '未传入 video_id 值或 video_id 值为空'})
    if not video_id.isdigit():
        return jsonify({'TF': 'F','message': 'video_id 值不是数字'})
    video_id = int(video_id)

    result = show_video_processed_result_sql.get_seconds_by_video_id(video_id)
    if result['TF'] == 'F':
        return jsonify({'TF': 'F','message': result['message']})
    return jsonify({'TF': 'T','seconds': result['seconds']})

