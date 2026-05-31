import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from datetime import timedelta

from config import Config
from routes import auth_bp, notice_bp, repair_bp, complaint_bp, owner_bp, house_bp, payment_bp, stats_bp
from utils.common import error_response

app = Flask(__name__)

app.config['JWT_SECRET_KEY'] = Config.JWT_SECRET_KEY
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(seconds=Config.JWT_ACCESS_TOKEN_EXPIRES)

CORS(app, resources={r"/api/*": {"origins": "*"}})

jwt = JWTManager(app)


@jwt.unauthorized_loader
def unauthorized_callback(callback):
    return error_response('未登录或登录已过期', 401)


@jwt.invalid_token_loader
def invalid_token_callback(callback):
    return error_response('无效的Token', 401)


@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    return error_response('登录已过期，请重新登录', 401)


app.register_blueprint(auth_bp)
app.register_blueprint(notice_bp)
app.register_blueprint(repair_bp)
app.register_blueprint(complaint_bp)
app.register_blueprint(owner_bp)
app.register_blueprint(house_bp)
app.register_blueprint(payment_bp)
app.register_blueprint(stats_bp)


@app.route('/api/health', methods=['GET'])
def health_check():
    return {'code': 200, 'message': 'ok', 'data': {'status': 'running'}}


@app.errorhandler(400)
def bad_request(e):
    return jsonify({'code': 400, 'message': '请求参数错误', 'data': None}), 200


@app.errorhandler(404)
def not_found(e):
    return jsonify({'code': 404, 'message': '接口不存在', 'data': None}), 200


@app.errorhandler(500)
def server_error(e):
    return jsonify({'code': 500, 'message': '服务器内部错误', 'data': None}), 200


if __name__ == '__main__':
    print('=' * 60)
    print('  智慧物业管理系统 - 后端服务')
    print(f'  服务地址: http://localhost:{Config.PORT}')
    print(f'  数据库: {Config.DB_NAME}')
    print('=' * 60)
    app.run(host='0.0.0.0', port=Config.PORT, debug=Config.DEBUG)
