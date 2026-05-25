from flask import Blueprint, request, jsonify, render_template
import os
from Tools.token_manager import verify_token

navigation_api = Blueprint('navigation_api', __name__, url_prefix = '/navigation')

@navigation_api.route('/check_token', methods = ['POST'])
def check_token():
    token = request.form.get('token')

    if token is None or token.strip() == '':
        return jsonify({'TF': 'F', 'message': 'Token 不能为空'})

    result = verify_token(token)

    if result['TF'] == 'T':
        return jsonify({'TF': 'T', 'message': 'Token 是有效的'})
    else:
        return jsonify({'TF': 'F', 'message': 'Token 是无效的'})