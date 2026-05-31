import urllib.request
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

print('测试管理员登录...')
status, data = request('http://localhost:5001/api/auth/admin/login', 'POST',
                       {'username': 'admin', 'password': '111111'})
print(f'状态码: {status}')
print(f'响应: {json.dumps(data, ensure_ascii=False)}')

if status == 200 and data.get('code') == 200:
    token = data['data']['token']
    print(f'\nToken: {token[:100]}...')
    
    headers = {'Authorization': f'Bearer {token}'}
    
    print('\n测试获取统计数据...')
    status, data = request('http://localhost:5001/api/stats/overview', 'GET', headers=headers)
    print(f'状态码: {status}')
    print(f'响应: {json.dumps(data, ensure_ascii=False)}')
    
    print('\n测试获取业主列表...')
    status, data = request('http://localhost:5001/api/owners?page=1&pageSize=3', 'GET', headers=headers)
    print(f'状态码: {status}')
    print(f'响应: {json.dumps(data, ensure_ascii=False, indent=2)[:500]}')
