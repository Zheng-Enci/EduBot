import inspect

from flask import Blueprint, request, jsonify

from Tools import log_manager
from Tools.token_manager import verify_token
from Model.image_processing import process_image_fun  # 直接导入图片处理函数

image_processing_bp = Blueprint(
    'image_processing_api', __name__, url_prefix='/image_processing')


@image_processing_bp.route('/process_image', methods=['POST'])
def process_image():
    token = request.form.get('token')
    if token is None or token.strip() == '':
        return jsonify({'TF': 'F', 'message': '未传入 token 值或 token 值为空'})
    result = verify_token(token)
    if result.get('TF') == 'F':
        return jsonify({'TF': 'F', 'message': 'token 已过期或 token 值不正确'})

    classes = request.form.get('classes')
    if classes is None or classes.strip() == '':
        return jsonify({'TF': 'F', 'message': '未传入 classes 值或 classes 值为空'})

    try:
        if type(eval(classes)) is not list:
            return jsonify({'TF': 'F', 'message': 'classes 值不是列表类型'})
    except Exception as e:
        return jsonify({'TF': 'F', 'message': 'classes 值不是列表类型 ' + str(e)})

    image_file = request.files.get('image')
    if not image_file:
        return jsonify({'TF': 'F', 'message': '未传入 image 文件'})

    image_data = image_file.read()  # 读取图片二进制数据
    try:
        result = process_image_fun(image_data, eval(classes))  # 直接调用图片处理函数
        return jsonify({'TF': 'T', 'data': result})
    except Exception as e:
        log_manager.log_error(
            __file__, inspect.currentframe().f_lineno, str(e))
        return jsonify({'TF': 'F', 'message': '图片处理服务失败 ' + str(e)})


@image_processing_bp.route('/check_token', methods=['POST'])
def check_token():
    token = request.form.get('token')

    if token is None or token.strip() == '':
        return jsonify({'TF': 'F', 'message': '未传入 token 值或 token 值为空'})

    result = verify_token(token)

    if result['TF'] == 'T':
        return jsonify({'TF': 'T'})
    else:
        return jsonify({'TF': 'F', 'message': 'token 已过期或 token 值不正确'})
