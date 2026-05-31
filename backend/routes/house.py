from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from utils.db import db
from utils.common import success_response, error_response, decode_identity

house_bp = Blueprint('house', __name__, url_prefix='/api/houses')


@house_bp.route('', methods=['GET'])
@jwt_required()
def get_houses():
    current_user = decode_identity(get_jwt_identity())
    if current_user['role'] != 'admin':
        return error_response('无权限操作', 403)

    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('pageSize', 10))
    keyword = request.args.get('keyword', '')
    unassigned = request.args.get('unassigned', '0')

    offset = (page - 1) * page_size
    params = []
    conditions = []

    if keyword:
        conditions.append('(h.building LIKE %s OR h.unit LIKE %s OR h.room_number LIKE %s)')
        params.extend([f'%{keyword}%', f'%{keyword}%', f'%{keyword}%'])

    if unassigned == '1':
        conditions.append('h.owner_id IS NULL')

    where_sql = ' WHERE ' + ' AND '.join(conditions) if conditions else ''

    sql = f'''
        SELECT h.*, o.name as owner_name, o.phone as owner_phone 
        FROM house h 
        LEFT JOIN owner o ON h.owner_id = o.id 
        {where_sql} 
        ORDER BY h.building, h.unit, h.room_number 
        LIMIT %s OFFSET %s
    '''
    params.extend([page_size, offset])
    houses = db.fetchall(sql, params)

    count_sql = f'SELECT COUNT(*) as total FROM house h {where_sql}'
    count_params = params[:-2] if where_sql else []
    total = db.fetchone(count_sql, count_params)['total']

    return success_response({
        'list': houses,
        'total': total,
        'page': page,
        'pageSize': page_size
    })


@house_bp.route('', methods=['POST'])
@jwt_required()
def create_house():
    current_user = decode_identity(get_jwt_identity())
    if current_user['role'] != 'admin':
        return error_response('无权限操作', 403)

    data = request.get_json()
    building = data.get('building')
    unit = data.get('unit')
    room_number = data.get('room_number')
    area = data.get('area')
    owner_id = data.get('owner_id')

    if not building or not unit or not room_number or not area:
        return error_response('请填写完整信息')

    sql = 'INSERT INTO house (building, unit, room_number, area, owner_id) VALUES (%s, %s, %s, %s, %s)'
    db.execute(sql, (building, unit, room_number, area, owner_id))

    return success_response(None, '创建成功')


@house_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
def update_house(id):
    current_user = decode_identity(get_jwt_identity())
    if current_user['role'] != 'admin':
        return error_response('无权限操作', 403)

    sql = 'SELECT * FROM house WHERE id = %s'
    house = db.fetchone(sql, (id,))
    if not house:
        return error_response('房屋不存在')

    data = request.get_json()
    building = data.get('building', house['building'])
    unit = data.get('unit', house['unit'])
    room_number = data.get('room_number', house['room_number'])
    area = data.get('area', house['area'])
    owner_id = data.get('owner_id', house['owner_id'])

    sql = 'UPDATE house SET building = %s, unit = %s, room_number = %s, area = %s, owner_id = %s WHERE id = %s'
    db.execute(sql, (building, unit, room_number, area, owner_id, id))

    return success_response(None, '更新成功')


@house_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_house(id):
    current_user = decode_identity(get_jwt_identity())
    if current_user['role'] != 'admin':
        return error_response('无权限操作', 403)

    sql = 'DELETE FROM house WHERE id = %s'
    rows = db.execute(sql, (id,))

    if rows == 0:
        return error_response('房屋不存在')

    return success_response(None, '删除成功')
