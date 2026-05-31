from flask import jsonify
import json


def success_response(data=None, message='success', code=200):
    return jsonify({
        'code': code,
        'message': message,
        'data': data
    }), 200


def error_response(message='error', code=400):
    http_code = code if code in (401, 403, 404, 500) else 200
    return jsonify({
        'code': code,
        'message': message,
        'data': None
    }), http_code


def encode_identity(identity_dict):
    return json.dumps(identity_dict, ensure_ascii=False)


def decode_identity(identity_str):
    return json.loads(identity_str)
