from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash
from utils.db import db
from utils.common import success_response, error_response, decode_identity

owner_bp = Blueprint('owner', __name__, url_prefix='/api/owners')


@owner_bp.route('/house', methods=['GET'])
@jwt_required()
def get_owner_house():
    current_user = decode_identity(get_jwt_identity())
    if current_user['role'] != 'owner':
        return error_response('无权限操作', 403)

    sql = '''
        SELECT h.*, o.name as owner_name, o.phone as owner_phone 
        FROM house h 
        LEFT JOIN owner o ON h.owner_id = o.id 
        WHERE h.owner_id = %s
    '''
    house = db.fetchone(sql, (current_user['id'],))

    return success_response(house)


@owner_bp.route('/payments', methods=['GET'])
@jwt_required()
def get_owner_payments():
    current_user = decode_identity(get_jwt_identity())
    if current_user['role'] != 'owner':
        return error_response('无权限操作', 403)

    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('pageSize', 10))
    status = request.args.get('status', '')

    offset = (page - 1) * page_size
    params = [current_user['id']]
    conditions = ['p.owner_id = %s']

    if status:
        conditions.append('p.status = %s')
        params.append(status)

    where_sql = ' WHERE ' + ' AND '.join(conditions)

    sql = f'''
        SELECT p.*, o.name as owner_name,
               h.building, h.unit, h.room_number
        FROM payment p 
        LEFT JOIN owner o ON p.owner_id = o.id 
        LEFT JOIN house h ON o.house_id = h.id
        {where_sql} 
        ORDER BY p.billing_month DESC, p.create_time DESC
        LIMIT %s OFFSET %s
    '''
    params.extend([page_size, offset])
    payments = db.fetchall(sql, params)

    count_sql = f'SELECT COUNT(*) as total FROM payment p {where_sql}'
    count_params = params[:-2]
    total = db.fetchone(count_sql, count_params)['total']

    return success_response({
        'list': payments,
        'total': total,
        'page': page,
        'pageSize': page_size
    })


@owner_bp.route('', methods=['GET'])
@jwt_required()
def get_owners():
    current_user = decode_identity(get_jwt_identity())
    if current_user['role'] != 'admin':
        return error_response('无权限操作', 403)

    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('pageSize', 10))
    keyword = request.args.get('keyword', '')

    offset = (page - 1) * page_size

    if keyword:
        sql = '''
            SELECT o.id, o.username, o.name, o.phone, o.id_card, o.create_time,
                   h.id as house_id, h.building, h.unit, h.room_number 
            FROM owner o 
            LEFT JOIN house h ON o.id = h.owner_id 
            WHERE o.name LIKE %s OR o.username LIKE %s OR o.phone LIKE %s 
            ORDER BY o.create_time DESC 
            LIMIT %s OFFSET %s
        '''
        count_sql = 'SELECT COUNT(*) as total FROM owner WHERE name LIKE %s OR username LIKE %s OR phone LIKE %s'
        keyword_param = f'%{keyword}%'
        owners = db.fetchall(sql, (keyword_param, keyword_param, keyword_param, page_size, offset))
        total = db.fetchone(count_sql, (keyword_param, keyword_param, keyword_param))['total']
    else:
        sql = '''
            SELECT o.id, o.username, o.name, o.phone, o.id_card, o.create_time,
                   h.id as house_id, h.building, h.unit, h.room_number 
            FROM owner o 
            LEFT JOIN house h ON o.id = h.owner_id 
            ORDER BY o.create_time DESC 
            LIMIT %s OFFSET %s
        '''
        count_sql = 'SELECT COUNT(*) as total FROM owner'
        owners = db.fetchall(sql, (page_size, offset))
        total = db.fetchone(count_sql)['total']

    return success_response({
        'list': owners,
        'total': total,
        'page': page,
        'pageSize': page_size
    })


@owner_bp.route('', methods=['POST'])
@jwt_required()
def create_owner():
    current_user = decode_identity(get_jwt_identity())
    if current_user['role'] != 'admin':
        return error_response('无权限操作', 403)

    data = request.get_json()
    username = data.get('username')
    password = data.get('password', '111111')
    name = data.get('name')
    phone = data.get('phone')
    id_card = data.get('id_card', '')
    house_id = data.get('house_id')

    if not username or not name or not phone:
        return error_response('请填写完整信息')

    sql = 'SELECT * FROM owner WHERE username = %s'
    exists = db.fetchone(sql, (username,))
    if exists:
        return error_response('用户名已存在')

    hashed_password = generate_password_hash(password)

    sql = 'INSERT INTO owner (username, password, name, phone, id_card) VALUES (%s, %s, %s, %s, %s)'
    db.execute(sql, (username, hashed_password, name, phone, id_card))

    if house_id:
        owner_id = db.fetchone('SELECT LAST_INSERT_ID() as id')['id']
        sql = 'UPDATE house SET owner_id = %s WHERE id = %s'
        db.execute(sql, (owner_id, house_id))

    return success_response(None, '创建成功')


@owner_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
def update_owner(id):
    current_user = decode_identity(get_jwt_identity())
    if current_user['role'] != 'admin':
        return error_response('无权限操作', 403)

    sql = 'SELECT * FROM owner WHERE id = %s'
    owner = db.fetchone(sql, (id,))
    if not owner:
        return error_response('业主不存在')

    data = request.get_json()
    username = data.get('username', owner['username'])
    name = data.get('name', owner['name'])
    phone = data.get('phone', owner['phone'])
    id_card = data.get('id_card', owner['id_card'])
    house_id = data.get('house_id')
    password = data.get('password')

    update_fields = ['username = %s', 'name = %s', 'phone = %s', 'id_card = %s']
    update_params = [username, name, phone, id_card]

    if password:
        hashed_password = generate_password_hash(password)
        update_fields.append('password = %s')
        update_params.append(hashed_password)

    update_fields_sql = ', '.join(update_fields)
    sql = f'UPDATE owner SET {update_fields_sql} WHERE id = %s'
    update_params.append(id)
    db.execute(sql, update_params)

    if house_id:
        sql = 'UPDATE house SET owner_id = NULL WHERE owner_id = %s'
        db.execute(sql, (id,))
        sql = 'UPDATE house SET owner_id = %s WHERE id = %s'
        db.execute(sql, (id, house_id))

    return success_response(None, '更新成功')


@owner_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_owner(id):
    current_user = decode_identity(get_jwt_identity())
    if current_user['role'] != 'admin':
        return error_response('无权限操作', 403)

    sql = 'UPDATE house SET owner_id = NULL WHERE owner_id = %s'
    db.execute(sql, (id,))

    sql = 'DELETE FROM payment WHERE owner_id = %s'
    db.execute(sql, (id,))

    sql = 'DELETE FROM repair WHERE owner_id = %s'
    db.execute(sql, (id,))

    sql = 'DELETE FROM complaint WHERE owner_id = %s'
    db.execute(sql, (id,))

    sql = 'DELETE FROM owner WHERE id = %s'
    rows = db.execute(sql, (id,))

    if rows == 0:
        return error_response('业主不存在')

    return success_response(None, '删除成功')
