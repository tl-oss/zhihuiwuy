import os
import re

files_to_fix = [
    'routes/owner.py',
    'routes/payment.py',
    'routes/complaint.py',
    'routes/repair.py',
    'routes/house.py',
    'routes/notice.py'
]

for file_path in files_to_fix:
    abs_path = os.path.join(os.path.dirname(__file__), file_path)
    print(f'Fixing {file_path}...')
    
    with open(abs_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 1. 添加decode_identity到import
    if 'decode_identity' not in content:
        content = content.replace(
            'from utils.common import success_response, error_response',
            'from utils.common import success_response, error_response, decode_identity'
        )
    
    # 2. 替换所有current_user = get_jwt_identity()
    content = content.replace(
        'current_user = get_jwt_identity()',
        'current_user = decode_identity(get_jwt_identity())'
    )
    
    with open(abs_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f'  Done!')

print('\nAll files fixed!')
