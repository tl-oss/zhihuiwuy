from flask import Blueprint
from flask_jwt_extended import jwt_required, get_jwt_identity
from utils.db import db
from utils.common import success_response, error_response, decode_identity

stats_bp = Blueprint('stats', __name__, url_prefix='/api/stats')


@stats_bp.route('/overview', methods=['GET'])
@jwt_required()
def get_overview():
    current_user = decode_identity(get_jwt_identity())
    if current_user['role'] != 'admin':
        return error_response('无权限操作', 403)

    owner_count = db.fetchone('SELECT COUNT(*) as count FROM owner')['count']
    house_count = db.fetchone('SELECT COUNT(*) as count FROM house')['count']
    notice_count = db.fetchone('SELECT COUNT(*) as count FROM notice')['count']
    repair_pending = db.fetchone('SELECT COUNT(*) as count FROM repair WHERE status = "pending"')['count']
    repair_processing = db.fetchone('SELECT COUNT(*) as count FROM repair WHERE status = "processing"')['count']
    repair_completed = db.fetchone('SELECT COUNT(*) as count FROM repair WHERE status = "completed"')['count']
    complaint_pending = db.fetchone('SELECT COUNT(*) as count FROM complaint WHERE status = "pending"')['count']
    complaint_processing = db.fetchone('SELECT COUNT(*) as count FROM complaint WHERE status = "processing"')['count']
    complaint_replied = db.fetchone('SELECT COUNT(*) as count FROM complaint WHERE status = "replied"')['count']
    payment_unpaid = db.fetchone('SELECT COUNT(*) as count FROM payment WHERE status = "unpaid"')['count']
    payment_paid = db.fetchone('SELECT COUNT(*) as count FROM payment WHERE status = "paid"')['count']

    unpaid_amount = db.fetchone('SELECT IFNULL(SUM(amount), 0) as amount FROM payment WHERE status = "unpaid"')['amount']
    paid_amount = db.fetchone('SELECT IFNULL(SUM(amount), 0) as amount FROM payment WHERE status = "paid"')['amount']

    return success_response({
        'ownerCount': owner_count,
        'houseCount': house_count,
        'noticeCount': notice_count,
        'repairStats': {
            'pending': repair_pending,
            'processing': repair_processing,
            'completed': repair_completed
        },
        'complaintStats': {
            'pending': complaint_pending,
            'processing': complaint_processing,
            'replied': complaint_replied
        },
        'paymentStats': {
            'unpaid': payment_unpaid,
            'paid': payment_paid,
            'unpaidAmount': float(unpaid_amount),
            'paidAmount': float(paid_amount)
        }
    })
