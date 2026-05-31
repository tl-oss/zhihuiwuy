from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from utils.db import db
from utils.common import success_response, error_response, decode_identity

complaint_bp = Blueprint('complaint', __name__, url_prefix='/api/complaints')


@complaint_bp.route('', methods=['GET'])
@jwt_required()
def get_complaints():
    current_user = decode_identity(get_jwt_identity())
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('pageSize', 10))
    status = request.args.get('status', '')
    keyword = request.args.get('keyword', '')

    offset = (page - 1) * page_size
    params = []
    conditions = []

    if current_user['role'] == 'owner':
        conditions.append('c.owner_id = %s')
        params.append(current_user['id'])

    if status:
        conditions.append('c.status = %s')
        params.append(status)

    if keyword:
        conditions.append('(c.title LIKE %s OR o.name LIKE %s)')
        params.extend([f'%{keyword}%', f'%{keyword}%'])

    where_sql = ' WHERE ' + ' AND '.join(conditions) if conditions else ''

    sql = f'''
        SELECT c.*, o.name as owner_name, o.phone as owner_phone 
        FROM complaint c 
        LEFT JOIN owner o ON c.owner_id = o.id 
        {where_sql} 
        ORDER BY c.create_time DESC 
        LIMIT %s OFFSET %s
    '''
    params.extend([page_size, offset])
    complaints = db.fetchall(sql, params)

    count_sql = f'SELECT COUNT(*) as total FROM complaint c LEFT JOIN owner o ON c.owner_id = o.id {where_sql}'
    count_params = params[:-2] if where_sql else []
    total = db.fetchone(count_sql, count_params)['total']

    return success_response({
        'list': complaints,
        'total': total,
        'page': page,
        'pageSize': page_size
    })


@complaint_bp.route('/<int:id>', methods=['GET'])
@jwt_required()
def get_complaint(id):
    current_user = decode_identity(get_jwt_identity())

    sql = '''
        SELECT c.*, o.name as owner_name, o.phone as owner_phone 
        FROM complaint c 
        LEFT JOIN owner o ON c.owner_id = o.id 
        WHERE c.id = %s
    '''
    complaint = db.fetchone(sql, (id,))

    if not complaint:
        return error_response('投诉记录不存在')

    if current_user['role'] == 'owner' and complaint['owner_id'] != current_user['id']:
        return error_response('无权限查看', 403)

    return success_response(complaint)


@complaint_bp.route('', methods=['POST'])
@jwt_required()
def create_complaint():
    current_user = decode_identity(get_jwt_identity())
    if current_user['role'] != 'owner':
        return error_response('只有业主可以提交投诉', 403)

    data = request.get_json()
    title = data.get('title')
    content = data.get('content')
    type = data.get('type')

    if not title or not content or not type:
        return error_response('请填写完整信息')

    sql = 'INSERT INTO complaint (title, content, type, owner_id, status) VALUES (%s, %s, %s, %s, %s)'
    db.execute(sql, (title, content, type, current_user['id'], 'pending'))

    return success_response(None, '提交成功')


@complaint_bp.route('/<int:id>/status', methods=['PUT'])
@jwt_required()
def update_complaint_status(id):
    current_user = decode_identity(get_jwt_identity())
    if current_user['role'] != 'admin':
        return error_response('无权限操作', 403)

    sql = 'SELECT * FROM complaint WHERE id = %s'
    complaint = db.fetchone(sql, (id,))
    if not complaint:
        return error_response('投诉记录不存在')

    data = request.get_json()
    status = data.get('status')
    reply = data.get('reply')

    if not status:
        return error_response('请选择状态')

    update_fields = ['status = %s']
    update_params = [status]

    if reply:
        update_fields.append('reply = %s')
        update_params.append(reply)
        update_fields.append('reply_time = %s')
        update_params.append(datetime.now())

    update_fields_sql = ', '.join(update_fields)
    sql = f'UPDATE complaint SET {update_fields_sql} WHERE id = %s'
    update_params.append(id)
    db.execute(sql, update_params)

    return success_response(None, '回复成功')


@complaint_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
def update_complaint(id):
    current_user = decode_identity(get_jwt_identity())
    if current_user['role'] != 'admin':
        return error_response('无权限操作', 403)

    sql = 'SELECT * FROM complaint WHERE id = %s'
    complaint = db.fetchone(sql, (id,))
    if not complaint:
        return error_response('投诉记录不存在')

    data = request.get_json()
    status = data.get('status', complaint['status'])
    reply = data.get('reply', complaint['reply'])

    update_fields = []
    update_params = []

    if status != complaint['status']:
        update_fields.append('status = %s')
        update_params.append(status)
    if reply and reply != complaint['reply']:
        update_fields.append('reply = %s')
        update_params.append(reply)
        update_fields.append('reply_time = %s')
        update_params.append(datetime.now())

    if not update_fields:
        return success_response(None, '没有需要更新的内容')

    update_fields_sql = ', '.join(update_fields)
    sql = f'UPDATE complaint SET {update_fields_sql} WHERE id = %s'
    update_params.append(id)
    db.execute(sql, update_params)

    return success_response(None, '更新成功')


@complaint_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_complaint(id):
    current_user = decode_identity(get_jwt_identity())
    if current_user['role'] != 'admin':
        return error_response('无权限操作', 403)

    sql = 'DELETE FROM complaint WHERE id = %s'
    rows = db.execute(sql, (id,))

    if rows == 0:
        return error_response('投诉记录不存在')

    return success_response(None, '删除成功')
