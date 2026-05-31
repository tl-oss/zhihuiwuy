from flask import Blueprint, request
from flask_jwt_extended import create_access_token
from werkzeug.security import check_password_hash
from utils.db import db
from utils.common import success_response, error_response, encode_identity

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')


@auth_bp.route('/login', methods=['POST'])
def owner_login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return error_response('用户名和密码不能为空')

    sql = 'SELECT * FROM owner WHERE username = %s'
    owner = db.fetchone(sql, (username,))

    if not owner:
        return error_response('用户不存在')

    if not check_password_hash(owner['password'], password):
        return error_response('密码错误')

    access_token = create_access_token(
        identity=encode_identity({'id': owner['id'], 'role': 'owner', 'username': owner['username'], 'name': owner['name']})
    )

    return success_response({
        'token': access_token,
        'user': {
            'id': owner['id'],
            'username': owner['username'],
            'name': owner['name'],
            'phone': owner['phone'],
            'role': 'owner'
        }
    }, '登录成功')


@auth_bp.route('/admin/login', methods=['POST'])
def admin_login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return error_response('用户名和密码不能为空')

    sql = 'SELECT * FROM admin WHERE username = %s'
    admin = db.fetchone(sql, (username,))

    if not admin:
        return error_response('管理员不存在')

    if not check_password_hash(admin['password'], password):
        return error_response('密码错误')

    access_token = create_access_token(
        identity=encode_identity({'id': admin['id'], 'role': 'admin', 'username': admin['username'], 'name': admin['name']})
    )

    return success_response({
        'token': access_token,
        'user': {
            'id': admin['id'],
            'username': admin['username'],
            'name': admin['name'],
            'phone': admin['phone'],
            'role': 'admin'
        }
    }, '登录成功')
