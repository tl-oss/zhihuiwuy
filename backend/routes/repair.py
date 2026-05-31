from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from utils.db import db
from utils.common import success_response, error_response, decode_identity

repair_bp = Blueprint('repair', __name__, url_prefix='/api/repairs')


@repair_bp.route('', methods=['GET'])
@jwt_required()
def get_repairs():
    current_user = decode_identity(get_jwt_identity())
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('pageSize', 10))
    status = request.args.get('status', '')
    keyword = request.args.get('keyword', '')

    offset = (page - 1) * page_size
    params = []
    conditions = []

    if current_user['role'] == 'owner':
        conditions.append('r.owner_id = %s')
        params.append(current_user['id'])

    if status:
        conditions.append('r.status = %s')
        params.append(status)

    if keyword:
        conditions.append('(r.title LIKE %s OR o.name LIKE %s)')
        params.extend([f'%{keyword}%', f'%{keyword}%'])

    where_sql = ' WHERE ' + ' AND '.join(conditions) if conditions else ''

    sql = f'''
        SELECT r.*, o.name as owner_name, o.phone as owner_phone,
               h.building, h.unit, h.room_number
        FROM repair r 
        LEFT JOIN owner o ON r.owner_id = o.id 
        LEFT JOIN house h ON o.house_id = h.id
        {where_sql} 
        ORDER BY r.create_time DESC 
        LIMIT %s OFFSET %s
    '''
    params.extend([page_size, offset])
    repairs = db.fetchall(sql, params)

    count_sql = f'SELECT COUNT(*) as total FROM repair r LEFT JOIN owner o ON r.owner_id = o.id {where_sql}'
    count_params = params[:-2] if where_sql else []
    total = db.fetchone(count_sql, count_params)['total']

    return success_response({
        'list': repairs,
        'total': total,
        'page': page,
        'pageSize': page_size
    })


@repair_bp.route('/<int:id>', methods=['GET'])
@jwt_required()
def get_repair(id):
    current_user = decode_identity(get_jwt_identity())

    sql = '''
        SELECT r.*, o.name as owner_name, o.phone as owner_phone 
        FROM repair r 
        LEFT JOIN owner o ON r.owner_id = o.id 
        WHERE r.id = %s
    '''
    repair = db.fetchone(sql, (id,))

    if not repair:
        return error_response('报修记录不存在')

    if current_user['role'] == 'owner' and repair['owner_id'] != current_user['id']:
        return error_response('无权限查看', 403)

    return success_response(repair)


@repair_bp.route('', methods=['POST'])
@jwt_required()
def create_repair():
    current_user = decode_identity(get_jwt_identity())
    if current_user['role'] != 'owner':
        return error_response('只有业主可以提交报修', 403)

    data = request.get_json()
    title = data.get('title')
    description = data.get('description')
    type = data.get('type')

    if not title or not description or not type:
        return error_response('请填写完整信息')

    sql = 'INSERT INTO repair (title, description, type, owner_id, status) VALUES (%s, %s, %s, %s, %s)'
    db.execute(sql, (title, description, type, current_user['id'], 'pending'))

    return success_response(None, '提交成功')


@repair_bp.route('/<int:id>/status', methods=['PUT'])
@jwt_required()
def update_repair_status(id):
    current_user = decode_identity(get_jwt_identity())
    if current_user['role'] != 'admin':
        return error_response('无权限操作', 403)

    sql = 'SELECT * FROM repair WHERE id = %s'
    repair = db.fetchone(sql, (id,))
    if not repair:
        return error_response('报修记录不存在')

    data = request.get_json()
    status = data.get('status')
    result = data.get('result')

    if not status:
        return error_response('请选择状态')

    update_fields = ['status = %s', 'update_time = %s']
    update_params = [status, datetime.now()]

    if result:
        update_fields.append('result = %s')
        update_params.append(result)

    update_fields_sql = ', '.join(update_fields)
    sql = f'UPDATE repair SET {update_fields_sql} WHERE id = %s'
    update_params.append(id)
    db.execute(sql, update_params)

    return success_response(None, '更新成功')


@repair_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
def update_repair(id):
    current_user = decode_identity(get_jwt_identity())
    if current_user['role'] != 'admin':
        return error_response('无权限操作', 403)

    sql = 'SELECT * FROM repair WHERE id = %s'
    repair = db.fetchone(sql, (id,))
    if not repair:
        return error_response('报修记录不存在')

    data = request.get_json()
    status = data.get('status', repair['status'])
    result = data.get('result', repair['result'])

    update_fields = []
    update_params = []

    if status != repair['status']:
        update_fields.append('status = %s')
        update_params.append(status)
    if result and result != repair['result']:
        update_fields.append('result = %s')
        update_params.append(result)
        update_fields.append('update_time = %s')
        update_params.append(datetime.now())

    if not update_fields:
        return success_response(None, '没有需要更新的内容')

    update_fields_sql = ', '.join(update_fields)
    sql = f'UPDATE repair SET {update_fields_sql} WHERE id = %s'
    update_params.append(id)
    db.execute(sql, update_params)

    return success_response(None, '更新成功')


@repair_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_repair(id):
    current_user = decode_identity(get_jwt_identity())
    if current_user['role'] != 'admin':
        return error_response('无权限操作', 403)

    sql = 'DELETE FROM repair WHERE id = %s'
    rows = db.execute(sql, (id,))

    if rows == 0:
        return error_response('报修记录不存在')

    return success_response(None, '删除成功')
