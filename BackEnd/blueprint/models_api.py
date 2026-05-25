from flask import Blueprint, request, jsonify

from blueprint_dao import models_sql

models_bp = Blueprint('models', __name__, url_prefix = '/models')

@models_bp.route('/get_video_seconds_and_classes', methods = ['POST'])
def get_video_seconds():
    user_id = request.form.get('user_id', type = int)
    video_name = request.form.get('video_name')
    result = models_sql.get_video_seconds_and_classes(user_id, video_name)
    return jsonify(result)

@models_bp.route('/save_video_analysis_result', methods = ['POST'])
def save_video_analysis_result():
    user_id = request.form.get('user_id', type = int)
    video_name = request.form.get('video_name')
    video_analysis_result = request.form.get('video_analysis_result')
    result =  models_sql.get_video_id_by_user_id_and_video_name(user_id, video_name)

    if result['TF'] == 'F':
        print(result['error'])
        return jsonify({'TF': 'F', 'message': 'Server internal error'})
    else:
        video_id = result['video_id']

    result = models_sql.add_video_result(video_id, video_analysis_result)
    if result['TF'] == 'F':
        print(result['error'])
        return jsonify({'TF': 'F', 'message': 'Server internal error'})
    else:
        models_sql.update_video_is_processed_to_true(video_id)
        return jsonify({'TF': 'T'})

@models_bp.route('/get_the_not_processed_video_names', methods = ['GET'])
def get_the_not_processed_videos():
    result = models_sql.get_the_not_processed_video_names()

    if result['TF'] == 'F':
        print(result['error'])
        return jsonify({'TF': 'F', 'message': 'Server internal error'})
    else:
        return jsonify({'TF': 'T', 'video_names': result['video_names']})
