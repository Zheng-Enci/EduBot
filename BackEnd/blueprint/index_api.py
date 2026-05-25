from flask import Blueprint, send_from_directory

index_bp = Blueprint('index_bp', __name__, url_prefix = '/index')

@index_bp.route('/get_all_people_image/<string:image_name>')
def get_all_people_image(image_name: str):
    return send_from_directory('uploadable_static_files/index_page_static/all_people_images', image_name)

@index_bp.route('/get_icon/<string:icon_name>')
def get_icon(icon_name: str):
    return send_from_directory('uploadable_static_files/index_page_static/icons', icon_name)

@index_bp.route('/get_qr_code/<string:qr_code_name>')
def get_qr_code(qr_code_name: str):
    return send_from_directory('uploadable_static_files/index_page_static/qr_codes', qr_code_name)

@index_bp.route('/get_edubot_teacher_image/<string:teacher_name>')
def get_edubot_teacher_image(teacher_name: str):
    return send_from_directory('uploadable_static_files/index_page_static/edubot_teacher_images', teacher_name)

