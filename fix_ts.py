import os
import re

frontend_path = os.path.join(os.path.dirname(__file__), 'frontend', 'src')

def fix_file(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original = content
    
    # 1. 修复从ant-design-vue导入类型的问题
    content = re.sub(
        r"import type \{ ([^}]+) \} from 'ant-design-vue'",
        lambda m: f"import {{ {m.group(1)} }} from 'ant-design-vue'",
        content
    )
    
    # 2. 修复单独导入Owner, House, Notice, Repair, Complaint, Payment类型
    types_to_fix = ['Owner', 'House', 'Notice', 'Repair', 'Complaint', 'Payment', 'TableProps']
    
    for t in types_to_fix:
        # 检查是否已经从@/types导入了
        if f"import type {{ {t}" in content or f"import {{ {t}" in content and "@/types" in content:
            continue
        
        # 如果从ant-design-vue导入了这些类型，移除它们
        content = re.sub(
            rf"import (\w+ )?{{[^}}]*\b{t}\b[^}}]*}} from 'ant-design-vue'",
            lambda m: m.group(0).replace(t + ', ', '').replace(', ' + t, '').replace(t, ''),
            content
        )
        
        # 添加到@/types的导入
        if 'from \'@/types\'' in content:
            content = re.sub(
                r"import type \{ ([^}]+) \} from '@/types'",
                lambda m: f"import type {{ {m.group(1)}, {t} }} from '@/types'" if t not in m.group(1) else m.group(0),
                content
            )
            content = re.sub(
                r"import \{ ([^}]+) \} from '@/types'",
                lambda m: f"import {{ {m.group(1)}, {t} }} from '@/types'" if t not in m.group(1) else m.group(0),
                content
            )
        else:
            # 添加新的导入语句
            content = re.sub(
                r"(import.*from '@/api')",
                rf"import type {{ {t} }} from '@/types'\n\1",
                content,
                count=1
            )
    
    # 3. 修复precision="2" 为 :precision="2"
    content = content.replace('precision="2"', ':precision="2"')
    
    # 4. 修复showInfo="false" 为 :show-info="false"
    content = content.replace('showInfo="false"', ':show-info="false"')
    
    # 5. 修复List组件的renderItem="renderItem" 属性
    content = content.replace('renderItem="renderItem"', '')
    
    # 6. 修复List插槽参数: item: Notice -> { item }: { item: Notice }
    content = re.sub(
        r'#renderItem="item: (\w+)"',
        r'#renderItem="{ item }: { item: \1 }"',
        content
    )
    
    # 7. 修复路由类型导入
    if 'RouteRecordRaw' in content:
        content = content.replace(
            'import { createRouter, createWebHistory, RouteRecordRaw } from \'vue-router\'',
            'import { createRouter, createWebHistory } from \'vue-router\'\nimport type { RouteRecordRaw } from \'vue-router\''
        )
    
    # 8. 修复handlePageChange函数签名
    # 先找到函数定义
    func_match = re.search(r'function handlePageChange\([^)]+\)', content)
    if func_match:
        old_func = func_match.group(0)
        if 'page: number, pageSize: number' in old_func:
            new_func = 'function handlePageChange(pagination: { current: number; pageSize: number })'
            content = content.replace(old_func, new_func)
            
            # 修复函数体内的引用
            content = content.replace(
                'pagination.value.current = page',
                'pagination.value.current = pagination.current'
            )
            content = content.replace(
                'pagination.value.pageSize = pageSize',
                'pagination.value.pageSize = pagination.pageSize'
            )
            content = content.replace(
                'loadData(page, pageSize)',
                'loadData(pagination.current, pagination.pageSize)'
            )
    
    # 9. 修复API响应访问: res.data.token -> res.data.data.token
    # 这个需要谨慎处理，先检查request.ts的响应拦截器
    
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
print('Fixing TypeScript errors...')
print('=' * 60)

fixed_count = 0
for file_rel in files_to_fix:
    file_path = os.path.join(frontend_path, file_rel)
    if os.path.exists(file_path):
        if fix_file(file_path):
            fixed_count += 1

print(f'\nTotal files fixed: {fixed_count}')
print('=' * 60)
