from flask import Blueprint, jsonify
from flask import request
from Tools.password_manager import get_hashed_password, check_password
from Tools.token_manager import create_token, verify_token
from blueprint_dao import login_register_sql

login_register_api = Blueprint('login_register_api', __name__, url_prefix = '/login_register')


@login_register_api.route('/register', methods=['POST'])
def register():
    username = request.form.get('username')
    password = request.form.get('password')

    if username is None or username.strip() == '':
        return jsonify({'code': 0, 'message': '用户名未提供或为空'})

    if len(username) > 16:
        return jsonify({'code': 0, 'message': '用户名长度不能超过 16 个字符'})
    if len(password) > 32:
        return jsonify({'code': 0, 'message': '密码长度不能超过 32 个字符'})

    if password is None or password.strip() == '':
        return jsonify({'code': 0, 'message': '密码未提供或为空'})

    is_user_in_db_result = login_register_sql.is_user_in_db(username)

    if is_user_in_db_result == 1:
        return jsonify({'code': 0, 'message': '用户名已存在'})
    elif is_user_in_db_result == 2:
        return jsonify({'code': 0, 'message': '服务器内部错误'})

    user = {'username': username, 'password': password}
    user['password'] = get_hashed_password(user['password'])

    if login_register_sql.add_user_to_db(user):
        return jsonify({'code': 1,'message': '注册成功'})
    else:
        return jsonify({'code': 0, 'message': '服务器内部错误'})


@login_register_api.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')
    password = request.form.get('password')

    if username is None or username.strip() == '':
        return jsonify({'error': '用户名未提供或为空'}), 400

    if password is None or password.strip() == '':
        return jsonify({'error': '密码未提供或为空'}), 400

    if login_register_sql.is_user_in_db(username) == 0:
        return jsonify({'error': '用户名错误'}), 400

    result = login_register_sql.get_hashed_password_by_name(username)

    if result['code'] == 1:
        return jsonify({'error': '服务器内部错误'}), 500

    hashed_password = result['hashed_password']

    result = login_register_sql.get_id_by_name(username)
    if result['TF'] == 'F':
        return jsonify({'error': '服务器内部错误'}), 500
    user_id = int(result['id'])

    if check_password(password, hashed_password):
        token = create_token(user_id, username, password, 24 * 60 * 60)
        return jsonify({'token': token}), 200
    else:
        return jsonify({'error': '密码错误'}), 400

@login_register_api.route('/check_token', methods=['POST'])
def check_token():
    token = request.form.get('token')

    if token is None or token.strip() == '':
        return jsonify({'TF': 'F', 'error': 'Token 未提供或为空'})
    result = verify_token(token)

    if result['TF'] == 'T':
        return jsonify({'TF': 'T', 'message': 'Token 有效'})

    return jsonify({'TF': 'F', 'message': 'Token 是无效的'})


