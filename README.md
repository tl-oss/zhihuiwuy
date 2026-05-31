# 智慧物业管理系统

一个面向小区业主和物业工作人员的智慧物业管理系统，基于前后端分离架构开发。

## 功能特性

### 业主端功能
- 🏠 **首页概览**：快捷功能入口、最新通知、报修和投诉状态一目了然
- 📢 **通知公告**：查看小区通知、政策法规、活动通知等
- 🔧 **报修管理**：提交报修申请、查看报修记录和处理进度
- 💬 **投诉建议**：反馈问题和建议、查看处理回复
- 🏡 **房屋信息**：查看个人房屋基本信息
- 💰 **缴费记录**：查看物业费、水电费等缴费明细和待缴账单

### 管理员端功能
- 📊 **数据概览**：业主总数、房屋总数、报修/投诉/缴费统计图表
- 👥 **业主管理**：业主信息的增删改查，支持绑定房屋
- 🏢 **房屋管理**：房屋信息的增删改查，支持绑定业主
- 📢 **通知管理**：发布、编辑、删除通知公告
- 🔧 **报修管理**：处理报修申请、更新处理状态和结果
- 💬 **投诉管理**：处理投诉建议、回复业主反馈
- 💰 **缴费管理**：生成账单、标记已缴、缴费记录管理

## 技术栈

### 后端
- **语言**：Python 3.9+
- **框架**：Flask 3.0.0
- **数据库**：MySQL 8.0+
- **ORM**：PyMySQL (原生SQL)
- **认证**：Flask-JWT-Extended
- **跨域**：Flask-CORS
- **密码加密**：Werkzeug (scrypt算法)

### 前端
- **框架**：Vue 3 + TypeScript
- **构建工具**：Vite
- **UI组件库**：Ant Design Vue 4.x
- **状态管理**：Pinia
- **路由**：Vue Router 4
- **HTTP客户端**：Axios
- **日期处理**：Day.js
- **样式**：Tailwind CSS

## 项目结构

```
智慧物业管理系统/
├── backend/                    # 后端项目
│   ├── app.py                  # Flask主应用入口
│   ├── config.py               # 配置文件
│   ├── requirements.txt        # Python依赖
│   ├── .env                    # 环境变量
│   ├── routes/                 # API路由
│   │   ├── __init__.py
│   │   ├── auth.py             # 认证接口
│   │   ├── owner.py            # 业主管理接口
│   │   ├── house.py            # 房屋管理接口
│   │   ├── notice.py           # 通知管理接口
│   │   ├── repair.py           # 报修管理接口
│   │   ├── complaint.py        # 投诉管理接口
│   │   ├── payment.py          # 缴费管理接口
│   │   └── stats.py            # 数据统计接口
│   └── utils/                  # 工具模块
│       ├── db.py               # 数据库连接封装
│       └── common.py           # 通用响应函数
├── frontend/                   # 前端项目
│   ├── src/
│   │   ├── api/                # API接口封装
│   │   ├── layouts/            # 布局组件
│   │   ├── pages/              # 页面组件
│   │   │   ├── owner/          # 业主端页面
│   │   │   └── admin/          # 管理员端页面
│   │   ├── router/             # 路由配置
│   │   ├── stores/             # Pinia状态管理
│   │   ├── types/              # TypeScript类型定义
│   │   └── main.ts             # 应用入口
│   └── package.json            # 前端依赖
├── database/                   # 数据库脚本
│   └── init.sql                # 数据库初始化脚本（含测试数据）
└── README.md                   # 项目说明文档
```

## 快速开始

### 环境要求

- Python 3.9+
- Node.js 16+
- MySQL 8.0+
- npm 或 yarn

### 1. 数据库初始化

首先确保MySQL服务已启动，然后执行数据库脚本：

```bash
# Windows PowerShell
mysql -u root -p111111 < database\init.sql

# 或手动登录MySQL后执行
mysql -u root -p111111
source database/init.sql;
```

脚本会自动创建：
- 数据库：`property_management`
- 7张数据表和完整的测试数据

### 2. 后端启动

#### 创建虚拟环境并安装依赖（Windows PowerShell）

```powershell
# 进入后端目录
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
.\venv\Scripts\Activate.ps1

# 安装依赖
pip install -r requirements.txt
```

#### 配置环境变量

后端目录下的 `.env` 文件已默认配置：

```env
# 数据库配置
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=111111
DB_NAME=property_management

# JWT配置
JWT_SECRET_KEY=your-secret-key-change-in-production

# 服务配置
PORT=5000
```

#### 启动后端服务

```powershell
# 确保已激活虚拟环境
python app.py
```

后端服务将在 `http://localhost:5001` 启动

### 3. 前端启动

```powershell
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端服务将在 `http://localhost:5173` 启动

## 默认账号

### 管理员账号
- 用户名：`admin`
- 密码：`111111`
- 登录地址：`http://localhost:5173/admin/login`

### 测试业主账号（密码均为 111111）
| 用户名 | 姓名 | 手机号 | 房屋 |
|--------|------|--------|------|
| zhangsan | 张三 | 13800138001 | 1号楼1单元101 |
| lisi | 李四 | 13800138002 | 1号楼1单元201 |
| wangwu | 王五 | 13800138003 | 1号楼2单元301 |
| zhaoliu | 赵六 | 13800138004 | 2号楼1单元101 |
| qianqi | 钱七 | 13800138005 | 2号楼1单元201 |
- 业主登录地址：`http://localhost:5173/login`

## 测试数据说明

数据库初始化脚本已插入以下测试数据：
- 5个业主账号
- 8套房屋信息
- 5条通知公告
- 5条报修记录（待处理、处理中、已完成状态均有）
- 5条投诉记录（待处理、处理中、已回复状态均有）
- 25条缴费记录（物业费、水费、电费、燃气费等，覆盖多个月份）

## API接口文档

所有接口均采用 RESTful 风格，统一响应格式：

```json
{
  "code": 200,
  "message": "success",
  "data": {}
}
```

### 认证接口
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/auth/login` | 业主登录 |
| POST | `/api/auth/admin/login` | 管理员登录 |

### 业务接口（需要JWT认证）
| 模块 | 方法 | 路径 | 说明 |
|------|------|------|------|
| 业主 | GET | `/api/owners` | 获取业主列表 |
| 业主 | POST | `/api/owners` | 新增业主 |
| 业主 | PUT | `/api/owners/:id` | 更新业主 |
| 业主 | DELETE | `/api/owners/:id` | 删除业主 |
| 业主 | GET | `/api/owners/house` | 业主查询自己的房屋 |
| 业主 | GET | `/api/owners/payments` | 业主查询自己的缴费记录 |
| 房屋 | GET | `/api/houses` | 获取房屋列表 |
| 房屋 | POST | `/api/houses` | 新增房屋 |
| 房屋 | PUT | `/api/houses/:id` | 更新房屋 |
| 房屋 | DELETE | `/api/houses/:id` | 删除房屋 |
| 通知 | GET | `/api/notices` | 获取通知列表 |
| 通知 | GET | `/api/notices/:id` | 获取通知详情 |
| 通知 | POST | `/api/notices` | 新增通知 |
| 通知 | PUT | `/api/notices/:id` | 更新通知 |
| 通知 | DELETE | `/api/notices/:id` | 删除通知 |
| 报修 | GET | `/api/repairs` | 获取报修列表 |
| 报修 | POST | `/api/repairs` | 提交报修 |
| 报修 | PUT | `/api/repairs/:id` | 更新报修 |
| 报修 | PUT | `/api/repairs/:id/status` | 更新报修状态 |
| 报修 | DELETE | `/api/repairs/:id` | 删除报修 |
| 投诉 | GET | `/api/complaints` | 获取投诉列表 |
| 投诉 | POST | `/api/complaints` | 提交投诉 |
| 投诉 | PUT | `/api/complaints/:id` | 更新投诉 |
| 投诉 | PUT | `/api/complaints/:id/status` | 更新投诉状态（回复） |
| 投诉 | DELETE | `/api/complaints/:id` | 删除投诉 |
| 缴费 | GET | `/api/payments` | 获取缴费列表 |
| 缴费 | POST | `/api/payments` | 新增缴费账单 |
| 缴费 | PUT | `/api/payments/:id` | 更新缴费账单 |
| 缴费 | PUT | `/api/payments/:id/paid` | 标记已缴费 |
| 缴费 | DELETE | `/api/payments/:id` | 删除缴费记录 |
| 统计 | GET | `/api/stats/overview` | 获取首页概览统计 |

## 系统截图

### 业主端
- 首页：快捷功能卡片 + 最新通知列表
- 通知列表：支持搜索和分页，点击查看详情
- 报修列表：可按状态筛选，查看处理进度
- 提交报修：表单支持选择报修类型、上传描述
- 投诉建议：类似报修流程
- 房屋信息：展示业主绑定的房屋详情
- 缴费记录：待缴/已缴统计卡片 + 账单列表

### 管理员端
- 数据概览：6个统计卡片 + 3组进度条图表 + 最新动态列表
- 业主管理：表格展示，支持搜索、新增、编辑、删除
- 房屋管理：支持绑定/解绑业主
- 通知管理：富文本编辑、草稿/发布状态管理
- 报修管理：查看详情、更新处理状态和结果
- 投诉管理：查看详情、回复业主、更新状态
- 缴费管理：生成账单、标记已缴、金额统计

## 常见问题

### 1. 虚拟环境无法激活（Windows）
如果遇到执行策略限制，请以管理员身份运行PowerShell，执行：
```powershell
Set-ExecutionPolicy RemoteSigned
```

### 2. 数据库连接失败
请检查：
- MySQL服务是否启动
- 端口是否为3306
- 密码是否为111111
- 防火墙是否阻止连接

### 3. 前端API请求失败
请确保后端服务已启动，并检查 `frontend/src/api/request.ts` 中的 `baseURL` 配置是否正确。

## 开发说明

### 后端添加新接口
1. 在 `backend/routes/` 目录下创建新的路由文件
2. 在 `backend/routes/__init__.py` 中导出蓝图
3. 在 `backend/app.py` 中注册蓝图

### 前端添加新页面
1. 在 `frontend/src/pages/` 目录下创建新页面组件
2. 在 `frontend/src/router/index.ts` 中添加路由配置
3. 如需要，在 `frontend/src/api/index.ts` 中添加API接口

## 许可证

MIT License

## 联系方式

如有问题，请提交 Issue 或联系开发人员。
