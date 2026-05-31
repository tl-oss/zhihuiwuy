from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from utils.db import db
from utils.common import success_response, error_response, decode_identity

payment_bp = Blueprint('payment', __name__, url_prefix='/api/payments')


@payment_bp.route('', methods=['GET'])
@jwt_required()
def get_payments():
    current_user = decode_identity(get_jwt_identity())
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('pageSize', 10))
    status = request.args.get('status', '')
    keyword = request.args.get('keyword', '')

    offset = (page - 1) * page_size
    params = []
    conditions = []

    if current_user['role'] == 'owner':
        conditions.append('p.owner_id = %s')
        params.append(current_user['id'])

    if status:
        conditions.append('p.status = %s')
        params.append(status)

    if keyword:
        conditions.append('(o.name LIKE %s OR o.username LIKE %s)')
        params.extend([f'%{keyword}%', f'%{keyword}%'])

    where_sql = ' WHERE ' + ' AND '.join(conditions) if conditions else ''

    sql = f'''
        SELECT p.*, o.name as owner_name, o.phone as owner_phone,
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

    count_sql = f'''
        SELECT COUNT(*) as total FROM payment p 
        LEFT JOIN owner o ON p.owner_id = o.id 
        {where_sql}
    '''
    count_params = params[:-2] if where_sql else []
    total = db.fetchone(count_sql, count_params)['total']

    return success_response({
        'list': payments,
        'total': total,
        'page': page,
        'pageSize': page_size
    })


@payment_bp.route('/<int:id>', methods=['GET'])
@jwt_required()
def get_payment(id):
    current_user = decode_identity(get_jwt_identity())

    sql = '''
        SELECT p.*, o.name as owner_name, o.phone as owner_phone,
               h.building, h.unit, h.room_number
        FROM payment p 
        LEFT JOIN owner o ON p.owner_id = o.id 
        LEFT JOIN house h ON o.house_id = h.id
        WHERE p.id = %s
    '''
    payment = db.fetchone(sql, (id,))

    if not payment:
        return error_response('缴费记录不存在')

    if current_user['role'] == 'owner' and payment['owner_id'] != current_user['id']:
        return error_response('无权限查看', 403)

    return success_response(payment)


@payment_bp.route('', methods=['POST'])
@jwt_required()
def create_payment():
    current_user = decode_identity(get_jwt_identity())
    if current_user['role'] != 'admin':
        return error_response('无权限操作', 403)

    data = request.get_json()
    owner_id = data.get('owner_id')
    type = data.get('type', 'property')
    amount = data.get('amount')
    billing_month = data.get('billing_month')
    status = data.get('status', 'unpaid')

    if not owner_id or not amount or not billing_month:
        return error_response('请填写完整信息')

    sql = '''
        SELECT * FROM payment 
        WHERE owner_id = %s AND type = %s AND billing_month = %s
    '''
    exists = db.fetchone(sql, (owner_id, type, billing_month))
    if exists:
        return error_response('该缴费记录已存在')

    sql = 'INSERT INTO payment (owner_id, type, amount, billing_month, status) VALUES (%s, %s, %s, %s, %s)'
    db.execute(sql, (owner_id, type, amount, billing_month, status))

    return success_response(None, '创建成功')


@payment_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
def update_payment(id):
    current_user = decode_identity(get_jwt_identity())
    if current_user['role'] != 'admin':
        return error_response('无权限操作', 403)

    sql = 'SELECT * FROM payment WHERE id = %s'
    payment = db.fetchone(sql, (id,))
    if not payment:
        return error_response('缴费记录不存在')

    data = request.get_json()
    owner_id = data.get('owner_id', payment['owner_id'])
    type = data.get('type', payment['type'])
    amount = data.get('amount', payment['amount'])
    billing_month = data.get('billing_month', payment['billing_month'])
    status = data.get('status', payment['status'])

    update_fields = [
        'owner_id = %s',
        'type = %s',
        'amount = %s',
        'billing_month = %s',
        'status = %s'
    ]
    update_params = [owner_id, type, amount, billing_month, status]

    if status == 'paid' and payment['status'] != 'paid':
        update_fields.append('payment_time = %s')
        update_params.append(datetime.now())
    elif status == 'unpaid' and payment['status'] == 'paid':
        update_fields.append('payment_time = %s')
        update_params.append(None)

    update_fields_sql = ', '.join(update_fields)
    sql = f'UPDATE payment SET {update_fields_sql} WHERE id = %s'
    update_params.append(id)
    db.execute(sql, update_params)

    return success_response(None, '更新成功')


@payment_bp.route('/<int:id>/paid', methods=['PUT'])
@jwt_required()
def mark_paid(id):
    current_user = decode_identity(get_jwt_identity())
    if current_user['role'] != 'admin':
        return error_response('无权限操作', 403)

    sql = 'SELECT * FROM payment WHERE id = %s'
    payment = db.fetchone(sql, (id,))
    if not payment:
        return error_response('缴费记录不存在')

    if payment['status'] == 'paid':
        return error_response('该账单已缴费')

    sql = 'UPDATE payment SET status = %s, payment_time = %s WHERE id = %s'
    db.execute(sql, ('paid', datetime.now(), id))

    return success_response(None, '已标记为已缴费')


@payment_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_payment(id):
    current_user = decode_identity(get_jwt_identity())
    if current_user['role'] != 'admin':
        return error_response('无权限操作', 403)

    sql = 'DELETE FROM payment WHERE id = %s'
    rows = db.execute(sql, (id,))

    if rows == 0:
        return error_response('缴费记录不存在')

    return success_response(None, '删除成功')
