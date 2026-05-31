import os
import re

frontend_path = os.path.join(os.path.dirname(__file__), 'frontend', 'src')

def clean_imports(content):
    """清理重复的类型导入"""
    lines = content.split('\n')
    new_lines = []
    type_imports = set()
    value_imports = set()
    
    for line in lines:
        # 处理类型导入
        type_match = re.match(r"import type \{ ([^}]+) \} from '@/types'", line)
        if type_match:
            for t in type_match.group(1).split(','):
                t = t.strip()
                if t:
                    type_imports.add(t)
            continue
        
        # 处理值导入（包含statusMap）
        value_match = re.match(r"import \{ ([^}]+) \} from '@/types'", line)
        if value_match:
            for v in value_match.group(1).split(','):
                v = v.strip()
                if v and v != 'TableProps':
                    if v == 'statusMap':
                        value_imports.add(v)
                    else:
                        type_imports.add(v)
            continue
        
        # 处理从ant-design-vue导入的业务类型
        ant_match = re.match(r"import \{ (Notice|Repair|Complaint|Payment|Owner|House) \} from 'ant-design-vue'", line)
        if ant_match:
            type_imports.add(ant_match.group(1))
            continue
        
        # 处理其他从ant-design-vue的导入
        if "from 'ant-design-vue'" in line and 'TableProps' in line:
            line = line.replace('TableProps, ', '').replace(', TableProps', '')
        
        new_lines.append(line)
    
    # 重新构建导入语句
    import_lines = []
    if value_imports:
        import_lines.append(f"import {{ {', '.join(sorted(value_imports))} }} from '@/types'")
    if type_imports:
        import_lines.append(f"import type {{ {', '.join(sorted(type_imports))} }} from '@/types'")
    
    # 插入到第一个非导入行之前
    result = []
    inserted = False
    for line in new_lines:
        if not inserted and not line.startswith('import ') and line.strip():
            result.extend(import_lines)
            inserted = True
        result.append(line)
    
    return '\n'.join(result)

def fix_handle_page_change(content, filename):
    """修复handlePageChange函数的参数名冲突"""
    if 'function handlePageChange(pagination:' in content:
        # 修改参数名为p，避免与ref pagination冲突
        content = content.replace(
            'function handlePageChange(pagination: { current: number; pageSize: number })',
            'function handlePageChange(p: { current: number; pageSize: number })'
        )
        content = content.replace(
            'pagination.value.current = pagination.current',
            'pagination.value.current = p.current'
        )
        content = content.replace(
            'pagination.value.pageSize = pagination.pageSize',
            'pagination.value.pageSize = p.pageSize'
        )
        content = content.replace(
            'loadData(pagination.current, pagination.pageSize)',
            'loadData(p.current, p.pageSize)'
        )
    return content

def fix_option_filter(content):
    """修复option?.children?.toLowerCase()问题"""
    if 'option?.children?.toLowerCase()' in content:
        content = content.replace(
            'option?.children?.toLowerCase()',
            'String(option?.children || "").toLowerCase()'
        )
    return content

def fix_status_type(content):
    """修复Payment status类型问题"""
    if "status: 'unpaid'" in content and 'formData.value' in content:
        content = content.replace(
            "status: 'unpaid'",
            "status: 'unpaid' as const"
        )
    return content

def fix_file(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original = content
    
    # 1. 清理导入
    content = clean_imports(content)
    
    # 2. 修复handlePageChange
    content = fix_handle_page_change(content, os.path.basename(file_path))
    
    # 3. 修复option filter
    content = fix_option_filter(content)
    
    # 4. 修复status类型
    content = fix_status_type(content)
    
    if content != original:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f'Fixed: {os.path.relpath(file_path, frontend_path)}')
        return True
    return False

# 需要修复的文件列表
files_to_fix = [
    'api/request.ts',
    'router/index.ts',
    'layouts/AdminLayout.vue',
    'layouts/OwnerLayout.vue',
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
print('Fixing remaining TypeScript errors...')
print('=' * 60)

fixed_count = 0
for file_rel in files_to_fix:
    file_path = os.path.join(frontend_path, file_rel)
    if os.path.exists(file_path):
        if fix_file(file_path):
            fixed_count += 1

print(f'\nTotal files fixed: {fixed_count}')
print('=' * 60)
