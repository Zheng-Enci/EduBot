from flask import Blueprint, request, jsonify

from Tools.password_manager import get_hashed_password
from Tools.token_manager import verify_token, create_token
from blueprint_dao.personal_center_sql import update_password, update_username

personal_center_bp = Blueprint(
    'personal_center_bp', __name__,
    url_prefix = '/personal_center'
)
@personal_center_bp.route('/check_token', methods = ['POST'])
def check_token():
    token = request.form.get('token')

    if token == '' or token is None:
        return jsonify({'TF': 'F', 'message': 'Token 未提供'})

    result = verify_token(token)

    if result['TF'] == 'F':
        return jsonify({'TF': 'F','message': 'Token 无效'})
    return jsonify({'TF': 'T','message': 'Token 有效', 'username': result['data']['username']})

@personal_center_bp.route('/change_password', methods = ['POST'])
def change_password():
    token = request.form.get('token')
    old_password = request.form.get('old_password')
    new_password = request.form.get('new_password')

    if token == '' or token is None:
        return jsonify({'TF': 'F', 'message': 'Token 未提供'})

    result = verify_token(token)

    if result['TF'] == 'F':
        return jsonify({'TF': 'F','message': 'Token 无效'})

    if old_password == '' or old_password is None:
        return jsonify({'TF': 'F', 'message': '旧密码未提供'})
    if new_password == '' or new_password is None:
        return jsonify({'TF': 'F', 'message': '新密码未提供'})

    if len(new_password) > 32 or len(new_password) < 1:
        return jsonify({'TF': 'F', 'message': '新密码长度必须在 1-32 位之间'})

    if old_password != result['data']['password']:
        return jsonify({'TF': 'F', 'message': '旧密码错误'})

    user_id, username = result['data']['id'], result['data']['username']
    new_hashed_password = get_hashed_password(new_password)
    result = update_password(user_id = user_id, new_hashed_password = new_hashed_password)

    if result['TF'] == 'T':
        token = create_token(id = user_id, username = username, password = new_password, expire_in = 60 * 60 * 24)
        return jsonify({'TF': 'T','message': '密码更新成功', 'token': token})
    return jsonify({
        'TF': 'F',
        'message': result['message'] # 该用户 ID 不存在 或 数据库操作失败
    })

@personal_center_bp.route('/change_username', methods = ['POST'])
def change_username():
    token = request.form.get('token')
    new_username = request.form.get('new_username')
    password = request.form.get('password')

    if token == '' or token is None:
        return jsonify({'TF': 'F', 'message': 'Token 未提供'})

    result = verify_token(token)

    if result['TF'] == 'F':
        return jsonify({'TF': 'F','message': 'Token 无效'})

    if new_username == '' or new_username is None:
        return jsonify({'TF': 'F', 'message': '用户名未提供'})
    if len(new_username) > 16:
        return jsonify({'TF': 'F', 'message': '用户名长度不能超过 16 位'})

    if password == '' or password is None:
        return jsonify({'TF': 'F', 'message': '密码未提供'})

    if password != result['data']['password']:
        return jsonify({'TF': 'F', 'message': '密码错误'})

    user_id = result['data']['id']

    result = update_username(user_id = user_id, new_username = new_username)

    if result['TF'] == 'T':
        token = create_token(id = user_id, username = new_username, password = password, expire_in = 60 * 60 * 24)
        return jsonify({'TF': 'T','message': '用户名更新成功', 'token': token})

    return jsonify({
        'TF': 'F',
        'message': result['message'] # 该用户 ID 不存在 或 用户名已存在 或 数据库操作失败
    })