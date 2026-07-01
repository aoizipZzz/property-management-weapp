# 公建物业多项目管理应用系统

> 一套面向公共建筑物业管理场景的数字化管理平台，支持多项目并行管理、工单全生命周期跟踪、设备设施运维、消防安全管控、访客车辆管理等功能，并配套微信小程序实现移动化作业。

---

## 目录

- [项目介绍](#项目介绍)
- [技术架构](#技术架构)
- [功能模块](#功能模块)
- [快速启动](#快速启动)
- [默认账号](#默认账号)
- [微信小程序](#微信小程序)
- [扩展与部署](#扩展与部署)
- [项目结构](#项目结构)
- [API 文档](#api-文档)

---

## 项目介绍

本系统是为公建物业（行政中心、文化场馆、学校、医院等）设计的多项目综合管理系统。通过数字化手段实现物业项目的集中管控、工单流程的标准化处理、设备设施的预防性维护、消防安全的常态化管理，以及访客车辆的智能化登记，全面提升物业管理效率和服务质量。

**核心特性**：

- **多项目管理**：支持一个物业公司同时管理多个不同类型项目，独立核算、统一视图
- **角色权限体系**：超级管理员 / 项目经理 / 普通员工三级权限，基于 RBAC 精细化控制
- **工单全生命周期**：从创建、派单、处理、验收到评价的完整闭环
- **设备设施管理**：设备台账、保养计划、维保记录、二维码巡检
- **数据驾驶舱**：ECharts 可视化大屏，实时展示关键运营指标
- **移动端作业**：微信小程序支持扫码报修、工单处理、个人工作台

---

## 技术架构

### 后端 (Backend)

| 技术栈 | 版本 | 说明 |
|--------|------|------|
| Python | 3.10+ | 编程语言 |
| FastAPI | 0.110.0 | 高性能异步 Web 框架 |
| SQLAlchemy | 2.0.28 | ORM 数据库操作 |
| SQLite | - | 默认嵌入式数据库（开发/演示） |
| Alembic | 1.13.1 | 数据库迁移工具 |
| Pydantic | 2.6.4 | 数据校验与配置管理 |
| Passlib + bcrypt | - | 密码加密 |
| python-jose | - | JWT Token 认证 |
| APScheduler | 3.10.4 | 定时任务调度 |
| Uvicorn | 0.29.0 | ASGI 服务器 |

### 前端 (Frontend)

| 技术栈 | 版本 | 说明 |
|--------|------|------|
| Vue.js | 3.4.21 | 渐进式前端框架 |
| Vue Router | 4.3.0 | 路由管理 |
| Pinia | 2.1.7 | 状态管理 |
| Element Plus | 2.6.1 | UI 组件库 |
| ECharts | 5.5.0 | 数据可视化图表 |
| Vite | 5.2.0 | 构建工具 |
| Axios | 1.6.8 | HTTP 客户端 |

### 微信小程序 (WeApp)

| 技术栈 | 说明 |
|--------|------|
| 微信原生小程序 | WXML + WXSS + JS |
| 微信扫码 API | 设备二维码扫描识别 |
| 微信本地存储 | Token 持久化 |

---

## 功能模块

系统共包含 **6 大核心模块**：

### 1. 驾驶舱看板（Dashboard）

- 全局运营数据总览：项目总数、工单统计、设备完好率、人员分布
- 单项目深度看板：按项目维度展示工单趋势、设备状态、消防安全指标
- ECharts 图表：折线图、饼图、柱状图等多维度可视化

### 2. 项目管理（Project Management）

- 公司信息管理：物业集团/公司基础档案
- 项目档案管理：项目名称、类型、地址、合同周期、建筑面积、服务模块
- 项目成员分配：指定项目经理、配置项目团队成员
- 项目状态追踪：运营中 / 即将到期 / 已归档

### 3. 工单管理（Work Order Management）

- 工单类型：维修、保洁、绿化、安保、消防、设备、其他
- 工单来源：电话报修、扫码报修、网页填报、巡检发现、计划生成
- 工单状态流：待分配 → 进行中 → 待验收 → 已完成 → 已关闭
- 优先级管理：紧急 / 高 / 中 / 低
- 工单流转记录：每一步操作留痕，支持图片附件
- 客户评价：完工后星级评分与文字评价

### 4. 设备设施管理（Equipment Management）

- 设备台账：名称、编码、分类、品牌型号、位置、状态
- 设备分类：暖通、电梯、给排水、配电、消防、其他
- 保养计划：按日/周/月/季/年制定周期性保养任务
- 维保记录：每次保养/检测/维修的详细记录与费用
- 二维码管理：设备绑定二维码，扫码快速查看详情与报修

### 5. 消防安全管理（Fire Safety Management）

- 消防设施设备：灭火器、消防栓、喷淋、烟感、主机等
- 设施状态监控：正常 / 待检 / 过期 / 故障
- 检查周期管理：自动计算下次检查日期
- 消防演练记录：演练主题、日期、参与人数、总结报告

### 6. 访客车辆管理（Visitor & Vehicle Management）

- 访客登记：姓名、电话、身份证、来访事由、被访人
- 访客状态：预约 / 在访 / 已离开 / 已取消
- 访客二维码：生成临时通行二维码
- 车辆管理：车牌号、车主、车辆类型、有效期、状态

### 系统管理

- 用户管理：账号增删改查、角色分配、启用/禁用
- 角色权限：RBAC 权限模型，支持自定义角色与权限组合
- 操作日志：记录关键操作的用户、时间、IP、内容

---

## 快速启动

### 环境要求

- Python 3.10+
- Node.js 18+
- 微信开发者工具（小程序调试）

### 后端启动

```bash
# 1. 进入后端目录
cd backend

# 2. 创建虚拟环境（推荐）
python -m venv venv

# Windows 激活虚拟环境
venv\Scripts\activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 初始化数据库（创建表结构 + 默认数据）
python init_db.py

# 5. 启动服务
python run.py
# 或使用 uvicorn 直接启动
# uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

服务启动后，访问：

- API 根地址：`http://127.0.0.1:8000/`
- 自动 API 文档（Swagger UI）：`http://127.0.0.1:8000/docs`
- 备选 API 文档（ReDoc）：`http://127.0.0.1:8000/redoc`

### 前端启动

```bash
# 1. 进入前端目录
cd frontend

# 2. 安装依赖
npm install

# 3. 启动开发服务器
npm run dev
```

前端默认运行在 `http://localhost:5173`，已通过 Vite 代理将 `/api` 请求转发至后端 `http://127.0.0.1:8000`。

### 微信小程序启动

1. 下载并安装 [微信开发者工具](https://developers.weixin.qq.com/miniprogram/dev/devtools/download.html)
2. 打开微信开发者工具，选择 "导入项目"
3. 选择 `weapp/` 目录作为项目目录
4. 填入你的小程序 AppID（测试号也可以）
5. 在 `weapp/app.js` 中修改 `apiBase` 为实际后端地址
6. 点击 "编译" 即可预览

> **注意**：微信小程序需要 `weapp/assets/` 目录下的图标文件，请按 `weapp/assets/README.md` 准备。

---

## 默认账号

运行 `init_db.py` 后会自动创建以下账号和初始数据：

| 账号 | 密码 | 角色 | 说明 |
|------|------|------|------|
| `admin` | `admin123` | 超级管理员 | 全部权限，可管理用户和系统配置 |

> **安全提示**：生产环境请务必修改默认密码，并重新生成 `SECRET_KEY`。

### 初始化数据内容

- **权限**：项目查看/管理、工单查看/管理、设备查看/管理、用户管理、系统配置
- **角色**：超级管理员（全部权限）、项目经理（项目级管理）、普通员工（查看和执行）
- **示例公司**：示例物业集团（北京市朝阳区）
- **示例项目**：市行政中心、市文化馆、第一实验小学
- **示例设备**：中央空调主机、客梯、消防泵、配电柜
- **示例工单**：照明故障、地面打蜡、巡逻异常、灭火器检查

---

## 微信小程序

小程序端定位为 **"物业作业端"**，主要面向一线工作人员，提供移动化的工单处理和设备巡检能力。

### 页面结构

| 页面 | 路径 | 功能 |
|------|------|------|
| 首页 | `pages/index/index` | 个人工作台、待办工单统计、快捷入口 |
| 工单 | `pages/workorder/workorder` | 工单列表、工单处理、进度更新 |
| 扫码 | `pages/scan/scan` | 设备二维码扫描、扫码报修 |
| 我的 | `pages/profile/profile` | 个人信息、退出登录 |

### TabBar 图标要求

小程序底部导航需要以下图标文件（放在 `weapp/assets/` 目录）：

- `home.png` / `home-active.png` — 首页
- `order.png` / `order-active.png` — 工单
- `scan.png` / `scan-active.png` — 扫码
- `user.png` / `user-active.png` — 我的

图标尺寸建议：**81px × 81px**，PNG 格式，透明背景。

---

## 扩展与部署

### 数据库切换：SQLite → PostgreSQL

当前默认使用 SQLite，适合单机开发和演示。生产环境建议切换至 PostgreSQL：

1. 安装 PostgreSQL 并创建数据库
2. 修改后端 `.env` 文件中的 `DATABASE_URL`：

```env
DATABASE_URL=postgresql://username:password@localhost:5432/property_mgmt
```

3. SQLAlchemy 会自动适配 PostgreSQL，无需修改模型代码
4. 重新运行 `init_db.py` 或使用 Alembic 迁移初始化表结构

### 生产环境部署（Linux 服务器）

#### 后端部署

```bash
# 1. 克隆代码到服务器
git clone <repo-url> /opt/property-mgmt
cd /opt/property-mgmt/backend

# 2. 创建虚拟环境并安装依赖
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 3. 配置环境变量
cp .env.example .env
# 编辑 .env：关闭 DEBUG、修改 SECRET_KEY、配置 PostgreSQL、关闭 SQL echo

# 4. 使用 Alembic 初始化/迁移数据库
alembic upgrade head

# 5. 使用 Gunicorn + Uvicorn 启动
pip install gunicorn
gunicorn app.main:app -k uvicorn.workers.UvicornWorker -w 4 -b 0.0.0.0:8000
```

#### 前端部署

```bash
cd /opt/property-mgmt/frontend
npm install
npm run build
```

构建产物在 `frontend/dist/` 目录，可使用 Nginx 托管：

```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        root /opt/property-mgmt/frontend/dist;
        index index.html;
        try_files $uri $uri/ /index.html;
    }
    
    location /api {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

#### 微信小程序发布

1. 在 `weapp/app.js` 中将 `apiBase` 改为生产环境 HTTPS 域名
2. 在微信开发者工具中上传代码
3. 登录 [微信公众平台](https://mp.weixin.qq.com/) 提交审核
4. 审核通过后发布上线

### 安全建议

- 修改默认 `SECRET_KEY`（建议 32 位以上随机字符串）
- 生产环境关闭 `DEBUG` 模式
- 使用 HTTPS 部署前后端
- 配置 CORS 白名单，不要允许 `*`
- 定期备份数据库
- 配置操作日志审计策略

---

## 项目结构

```
property-mgmt/
├── backend/                 # FastAPI 后端
│   ├── alembic/             # 数据库迁移
│   │   ├── env.py
│   │   └── versions/
│   ├── app/
│   │   ├── main.py          # FastAPI 应用入口
│   │   ├── config.py        # 配置管理（Pydantic Settings）
│   │   ├── database.py      # 数据库引擎与 Session
│   │   ├── models/          # SQLAlchemy 数据模型
│   │   ├── routers/         # API 路由（按模块划分）
│   │   ├── schemas/         # Pydantic 校验模型
│   │   ├── services/        # 业务逻辑层
│   │   └── utils/           # 工具函数（认证、依赖等）
│   ├── init_db.py           # 数据库初始化脚本
│   ├── run.py               # 服务启动脚本
│   ├── requirements.txt     # Python 依赖
│   └── .env.example         # 环境变量模板
├── frontend/                # Vue3 前端
│   ├── src/
│   │   ├── api/             # 接口请求封装
│   │   ├── assets/          # 静态资源
│   │   ├── components/      # 公共组件
│   │   ├── router/          # 路由配置
│   │   ├── stores/          # Pinia 状态管理
│   │   ├── views/           # 页面视图
│   │   ├── App.vue
│   │   └── main.js
│   ├── package.json
│   ├── vite.config.js
│   └── index.html
├── weapp/                   # 微信小程序
│   ├── assets/              # 图标资源（需自行准备）
│   ├── pages/               # 页面代码
│   ├── app.js
│   ├── app.json
│   └── app.wxss
└── README.md                # 本文件
```

---

## API 文档

后端基于 FastAPI 自动生成 OpenAPI 文档，启动服务后可直接访问：

| 文档类型 | 地址 |
|----------|------|
| Swagger UI | `http://127.0.0.1:8000/docs` |
| ReDoc | `http://127.0.0.1:8000/redoc` |
| OpenAPI JSON | `http://127.0.0.1:8000/openapi.json` |

### 主要 API 模块

| 模块 | 路由前缀 | 说明 |
|------|----------|------|
| 认证 | `/api/v1/auth` | 登录、获取当前用户、修改密码 |
| 用户 | `/api/v1/users` | 用户 CRUD、角色列表 |
| 项目 | `/api/v1/projects` | 项目 CRUD、成员分配 |
| 工单 | `/api/v1/work-orders` | 工单 CRUD |
| 设备 | `/api/v1/equipment` | 设备 CRUD、维保记录 |
| 消防 | `/api/v1/fire` | 消防设施、演练记录 |
| 访客 | `/api/v1/visitors` | 访客登记、车辆管理 |
| 看板 | `/api/v1/dashboard` | 统计数据接口 |

---

## 开发者信息

- **项目名称**：公建物业多项目管理应用系统
- **版本**：v1.0.0
- **许可证**：MIT（或根据实际要求填写）

如有问题或建议，欢迎提交 Issue 或联系开发团队。
