import os
import re

frontend_path = os.path.join(os.path.dirname(__file__), 'frontend', 'src')

def fix_file(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original = content
    
    # 找到<script setup>标签的位置
    script_match = re.search(r'<script setup lang="ts">', content)
    if not script_match:
        return False
    
    script_start = script_match.end()
    
    # 提取script标签之前的导入语句
    before_script = content[:script_match.start()]
    imports_outside = []
    
    # 找出所有在script外面的import语句
    lines = before_script.split('\n')
    for line in lines:
        stripped = line.strip()
        if stripped.startswith('import ') and '@/types' in stripped:
            imports_outside.append(stripped)
    
    if not imports_outside:
        return False
    
    # 移除script外面的导入语句
    new_before = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith('import ') and '@/types' in stripped:
            continue
        new_before.append(line)
    
    # 把导入语句移到script标签内部
    # 找到script内部的第一个空行或第一个非导入行
    script_content = content[script_start:]
    script_lines = script_content.split('\n')
    
    # 找到插入位置：跳过空行，找到第一个import或第一行代码
    insert_pos = 0
    for i, line in enumerate(script_lines):
        stripped = line.strip()
        if stripped and not stripped.startswith('import '):
            insert_pos = i
            break
    
    # 插入导入语句
    new_script_lines = script_lines[:insert_pos] + imports_outside + [''] + script_lines[insert_pos:]
    new_script_content = '\n'.join(new_script_lines)
    
    # 重新组合内容
    new_content = '\n'.join(new_before) + '<script setup lang="ts">' + new_script_content
    
    if new_content != original:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f'Fixed imports in: {os.path.relpath(file_path, frontend_path)}')
        return True
    return False

# 需要修复的文件列表
files_to_fix = [
    'pages/Login.vue',
    'pages/AdminLogin.vue',
    'pages/admin/Dashboard.vue',
    'pages/admin/Owners.vue',
    'pages/admin/Houses.vue',
    'pages/admin/Notices.vue',
    'pages/admin/Repairs.vue',
    'pages/admin/Complaints.vue',
    'pages/admin/Payments.vue',
    'pages/owner/Home.vue',
    'pages/owner/Notices.vue',
    'pages/owner/NoticeDetail.vue',
    'pages/owner/Repairs.vue',
    'pages/owner/Complaints.vue',
    'pages/owner/Payments.vue',
    'pages/owner/House.vue',
]

print('=' * 60)
print('Fixing import statements outside script tags...')
print('=' * 60)

fixed_count = 0
for file_rel in files_to_fix:
    file_path = os.path.join(frontend_path, file_rel)
    if os.path.exists(file_path):
        if fix_file(file_path):
            fixed_count += 1

print(f'\nTotal files fixed: {fixed_count}')
print('=' * 60)
