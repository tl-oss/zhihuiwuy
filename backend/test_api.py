import urllib.request
import urllib.parse
import json

def request(url, method='GET', data=None, headers=None):
    if headers is None:
        headers = {}
    headers['Content-Type'] = 'application/json'
    
    req = urllib.request.Request(url, method=method, headers=headers)
    
    if data is not None:
        req.data = json.dumps(data).encode('utf-8')
    
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, json.loads(resp.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode('utf-8'))

print('=' * 60)
print('API接口测试')
print('=' * 60)

# 1. 测试业主登录
print('\n1. 测试业主登录...')
status, data = request('http://localhost:5001/api/auth/login', 'POST', 
                       {'username': 'zhangsan', 'password': '111111'})
print(f'   状态码: {status}')
print(f'   响应: {json.dumps(data, ensure_ascii=False)[:200]}...')

# 2. 测试管理员登录
print('\n2. 测试管理员登录...')
status, data = request('http://localhost:5001/api/auth/admin/login', 'POST',
                       {'username': 'admin', 'password': '111111'})
print(f'   状态码: {status}')
print(f'   响应: {json.dumps(data, ensure_ascii=False)[:200]}...')

if status == 200 and data.get('code') == 200:
    token = data['data']['token']
    headers = {'Authorization': f'Bearer {token}'}
    
    # 3. 测试获取统计数据
    print('\n3. 测试获取统计数据...')
    status, data = request('http://localhost:5001/api/stats/overview', 'GET', headers=headers)
    print(f'   状态码: {status}')
    print(f'   响应: {json.dumps(data, ensure_ascii=False)[:300]}...')
    
    # 4. 测试获取业主列表
    print('\n4. 测试获取业主列表...')
    status, data = request('http://localhost:5001/api/owners?page=1&pageSize=5', 'GET', headers=headers)
    print(f'   状态码: {status}')
    print(f'   响应: {json.dumps(data, ensure_ascii=False)[:300]}...')
    
    # 5. 测试获取房屋列表
    print('\n5. 测试获取房屋列表...')
    status, data = request('http://localhost:5001/api/houses?page=1&pageSize=5', 'GET', headers=headers)
    print(f'   状态码: {status}')
    print(f'   响应: {json.dumps(data, ensure_ascii=False)[:300]}...')
    
    # 6. 测试获取通知列表
    print('\n6. 测试获取通知列表...')
    status, data = request('http://localhost:5001/api/notices?page=1&pageSize=5', 'GET', headers=headers)
    print(f'   状态码: {status}')
    print(f'   响应: {json.dumps(data, ensure_ascii=False)[:300]}...')
    
    # 7. 测试获取报修列表
    print('\n7. 测试获取报修列表...')
    status, data = request('http://localhost:5001/api/repairs?page=1&pageSize=5', 'GET', headers=headers)
    print(f'   状态码: {status}')
    if status == 200 and data.get('code') == 200:
        print(f'   第一条报修数据: {json.dumps(data["data"]["list"][0], ensure_ascii=False)[:200]}')
    
    # 8. 测试获取投诉列表
    print('\n8. 测试获取投诉列表...')
    status, data = request('http://localhost:5001/api/complaints?page=1&pageSize=5', 'GET', headers=headers)
    print(f'   状态码: {status}')
    if status == 200 and data.get('code') == 200:
        print(f'   第一条投诉数据: {json.dumps(data["data"]["list"][0], ensure_ascii=False)[:200]}')
    
    # 9. 测试获取缴费列表
    print('\n9. 测试获取缴费列表...')
    status, data = request('http://localhost:5001/api/payments?page=1&pageSize=5', 'GET', headers=headers)
    print(f'   状态码: {status}')
    if status == 200 and data.get('code') == 200:
        print(f'   第一条缴费数据: {json.dumps(data["data"]["list"][0], ensure_ascii=False)[:200]}')

print('\n' + '=' * 60)
print('测试完成!')
print('=' * 60)
