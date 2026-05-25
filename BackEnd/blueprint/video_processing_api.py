import os

import cv2
from flask import Blueprint, request, jsonify
from Tools.token_manager import verify_token
from blueprint_dao.video_processing_sql import add_video_to_db, is_video_name_not_in_db_by_user_id

video_processing_bp = Blueprint('video_processing_api', __name__, url_prefix = '/video_processing')

@video_processing_bp.route('/check_token', methods = ['POST'])
def check_token():
    token = request.form.get('token')

    if token is None or token.strip() == '':
        return jsonify({'TF': 'F', 'message': 'Token 未提供或为空'})

    result = verify_token(token)

    if result['TF'] == 'T':
        return jsonify({'TF': 'T', 'message': 'Token 有效'})
    else:
        return jsonify({'TF': 'F', 'message': 'Token 无效'})

@video_processing_bp.route('/process_video', methods = ['POST'])
def process_video():
    token = request.form.get('token')
    result = verify_token(token)
    if result['TF'] == 'F':
        return jsonify({'TF': 'F', 'message': 'Token 无效'})

    video = request.files.get('video')
    classes = request.form.getlist('classes') # 数据示例['stand', 'head_on_desk', 'use_phone', 'look_up']
    seconds = request.form.get('seconds', type = int) # 数据示例'30'

    if video is None:
        return jsonify({'TF': 'F', 'message': '视频未上传'})

    if len(video.filename) > 64:
        return jsonify({'TF': 'F', 'message': '视频名称过长，不能超过 64 个字符'})

    if len(classes) == 0 or classes[0] == '':
        return jsonify({'TF': 'F', 'message': '要检测的类别不能为空'})
    classes = classes[0]
    classes = classes.split(',')

    for c in classes:
        if c not in ['stand', 'head_on_desk', 'use_phone', 'look_up']:
            return jsonify({'TF': 'F', 'message': '要检测的类别不合法'})

    if seconds is None or seconds == 0:
        return jsonify({'TF': 'F', 'message': '帧提取间隔（秒）未提供或为 0'})
    seconds = int(seconds)

    user_id = result['data']['id']
    video_name = str(user_id) + '_' + video.filename

    i = 0
    while True:
        result = is_video_name_not_in_db_by_user_id(
            user_id, video.filename
            if i == 0
            else video.filename[:video.filename.rfind('.')] + '_' + str(i) + video.filename[video.filename.rfind('.'):]
        )
        if result['TF'] == 'T':
            break
        elif result['error'] is None:
            i += 1
        else:
            print(result['error'])
            return jsonify({'TF': 'F', 'message': '服务器内部错误'})

    video_name = video_name if i == 0 else video_name[:video_name.rfind('.')] + '_' + str(i) + video_name[video_name.rfind('.'):]
    images_dir_path = os.path.join('static', 'video_images', video_name[:video_name.rfind('.')])
    os.makedirs(images_dir_path, exist_ok = True)
    video_path = os.path.join('static', 'videos', video_name)
    video.save(video_path)

    cap, i = cv2.VideoCapture(video_path), 1
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        image_name = os.path.join(images_dir_path, f'{i}.jpg')
        cv2.imwrite(image_name, frame)
        i += 1
    cap.release()

    result = add_video_to_db(user_id, video_name[video_name.find('_') + 1:], str(classes), seconds, False)

    if result['TF'] == 'T':
        return jsonify({'TF': 'T'})
    else:
        print(result['error'])
        os.remove(video_path)
        os.remove(images_dir_path)
        return jsonify({'TF': 'F', 'message': '服务器内部错误'})



