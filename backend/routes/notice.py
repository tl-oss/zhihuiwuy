from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from utils.db import db
from utils.common import success_response, error_response, decode_identity

notice_bp = Blueprint('notice', __name__, url_prefix='/api/notices')


@notice_bp.route('', methods=['GET'])
@jwt_required()
def get_notices():
    current_user = decode_identity(get_jwt_identity())
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('pageSize', 10))
    keyword = request.args.get('keyword', '')

    offset = (page - 1) * page_size

    if keyword:
        sql = 'SELECT * FROM notice WHERE title LIKE %s ORDER BY publish_time DESC LIMIT %s OFFSET %s'
        count_sql = 'SELECT COUNT(*) as total FROM notice WHERE title LIKE %s'
        notices = db.fetchall(sql, (f'%{keyword}%', page_size, offset))
        total = db.fetchone(count_sql, (f'%{keyword}%',))['total']
    else:
        sql = 'SELECT * FROM notice ORDER BY publish_time DESC LIMIT %s OFFSET %s'
        count_sql = 'SELECT COUNT(*) as total FROM notice'
        notices = db.fetchall(sql, (page_size, offset))
        total = db.fetchone(count_sql)['total']

    return success_response({
        'list': notices,
        'total': total,
        'page': page,
        'pageSize': page_size
    })


@notice_bp.route('/<int:id>', methods=['GET'])
@jwt_required()
def get_notice(id):
    sql = 'SELECT * FROM notice WHERE id = %s'
    notice = db.fetchone(sql, (id,))

    if not notice:
        return error_response('通知不存在')

    return success_response(notice)


@notice_bp.route('', methods=['POST'])
@jwt_required()
def create_notice():
    current_user = decode_identity(get_jwt_identity())
    if current_user['role'] != 'admin':
        return error_response('无权限操作', 403)

    data = request.get_json()
    title = data.get('title')
    content = data.get('content')
    publisher = data.get('publisher', '物业管理处')
    status = data.get('status', 'published')

    if not title or not content:
        return error_response('标题和内容不能为空')

    sql = 'INSERT INTO notice (title, content, publisher, status) VALUES (%s, %s, %s, %s)'
    db.execute(sql, (title, content, publisher, status))

    return success_response(None, '创建成功')


@notice_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
def update_notice(id):
    current_user = decode_identity(get_jwt_identity())
    if current_user['role'] != 'admin':
        return error_response('无权限操作', 403)

    sql = 'SELECT * FROM notice WHERE id = %s'
    notice = db.fetchone(sql, (id,))
    if not notice:
        return error_response('通知不存在')

    data = request.get_json()
    title = data.get('title', notice['title'])
    content = data.get('content', notice['content'])
    publisher = data.get('publisher', notice['publisher'])
    status = data.get('status', notice['status'])

    sql = 'UPDATE notice SET title = %s, content = %s, publisher = %s, status = %s WHERE id = %s'
    db.execute(sql, (title, content, publisher, status, id))

    return success_response(None, '更新成功')


@notice_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_notice(id):
    current_user = decode_identity(get_jwt_identity())
    if current_user['role'] != 'admin':
        return error_response('无权限操作', 403)

    sql = 'DELETE FROM notice WHERE id = %s'
    rows = db.execute(sql, (id,))

    if rows == 0:
        return error_response('通知不存在')

    return success_response(None, '删除成功')
