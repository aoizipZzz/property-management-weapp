# 公建物业多项目管理应用系统 V1.0

# 系统设计文档

---

## 1. 需求分析

### 1.1 功能需求

本系统面向公建物业服务企业的多项目管理场景，通过调研行政中心、文化场馆、学校、医院等典型业态的物业管理流程，提炼出以下核心功能需求：

#### 1.1.1 驾驶舱数据可视化

- **KPI实时统计**：系统需实时计算并展示在管项目数、工单总数、待处理工单数、设备总数、故障设备数等关键指标。
- **趋势分析**：支持按近7天、近30天维度展示工单创建趋势，帮助管理层发现业务波动规律。
- **分布分析**：通过饼图展示工单类型分布和设备状态分布，直观反映业务构成和设备健康度。
- **项目健康度评估**：基于工单完成率计算各项目的健康度评分，以进度条和颜色标签展示。

#### 1.1.2 项目管理

- **项目台账管理**：支持项目基本信息的增删改查，包括名称、类型、地址、合同期限、建筑面积、启用模块等。
- **多业态适配**：项目类型覆盖行政中心、文化场馆、学校、医院、其他，不同类型可配置差异化的功能模块组合。
- **合同到期预警**：系统自动识别合同结束日期距当前日期不足30天的项目，标记为“即将到期”状态。
- **人员项目关联**：支持将用户分配至一个或多个项目，并指定角色（项目经理/主管/成员），实现矩阵式管理。

#### 1.1.3 工单管理

- **全类型覆盖**：工单类型包括维修、保洁、绿化、安保、消防、设备、其他，满足不同业态的服务需求。
- **全生命周期追踪**：工单状态包括待分配、进行中、待验收、已完成、已关闭，每个状态变更均记录操作日志。
- **自动编号**：系统根据时间戳和随机数自动生成唯一工单号，避免人工编号的重复和混乱。
- **多渠道来源**：支持电话、扫码、网页、巡检、计划生成五种来源，便于后续分析工单发起渠道。
- **优先级与超时管理**：支持紧急、高、中、低四级优先级，可设置截止日期，超期工单在驾驶舱高亮警示。
- **客户评价**：工单完成后，报修人可对服务进行1-5星评分和文字评价，为绩效考核提供数据依据。

#### 1.1.4 设备设施管理

- **设备台账**：记录设备的全生命周期信息，包括名称、编号、类别、品牌、型号、位置、状态、保修期、供应商等。
- **维保计划**：为每台设备制定定期保养、检测、维修计划，设定执行频次和下次执行日期。
- **维保记录**：记录每次维保的实际执行人、结果（正常/异常/已修复）、费用、现场照片、备注。
- **二维码集成**：每台设备可生成唯一二维码，现场人员通过微信小程序扫码即可查看设备档案和历史维保记录。

#### 1.1.5 用户权限与系统管理

- **RBAC权限模型**：基于角色-权限-用户的三层模型，实现细粒度访问控制。
- **多级角色**：预置超级管理员（全平台）、项目经理（项目级管理）、普通员工（查看+执行）三种角色。
- **操作审计**：记录所有用户的增删改操作，包括操作人、动作、模块、详情、IP地址、时间。
- **账号安全**：支持密码修改、账号禁用/启用、登录状态管理。

#### 1.1.6 微信小程序（移动作业端）

- **待办聚合**：首页展示当前登录人员的待处理工单，支持一键进入详情。
- **扫码识别**：调用微信原生扫码能力，识别设备二维码或巡更点位标签。
- **工单处理**：支持查看工单详情、接单、标记完成，简化现场作业流程。
- **离线能力**（V2.0规划）：弱网环境下缓存工单数据，网络恢复后自动同步。

### 1.2 非功能需求

#### 1.2.1 性能需求

- **响应时间**：PC端页面首次加载时间不超过3秒；API接口平均响应时间不超过500毫秒（P95不超过2秒）。
- **并发能力**：单机部署支持不低于50个并发用户；前后端分离+云数据库部署支持不低于200个并发用户。
- **数据量**：单项目支持不低于10,000条工单记录、5,000条设备记录，查询性能不明显下降。

#### 1.2.2 可用性需求

- **系统可用性**：年可用率不低于99.5%（全年停机时间不超过43.8小时）。
- **容错性**：后端服务异常时，前端应给出明确错误提示，不允许出现白屏或无限加载。
- **数据备份**：支持每日自动全量备份，备份保留30天，支持一键恢复。

#### 1.2.3 安全性需求

- **认证安全**：采用JWT Bearer Token认证，Token有效期可配置，支持HTTPS传输。
- **密码安全**：用户密码采用bcrypt算法哈希存储，salt轮数不低于12轮。
- **数据隔离**：基于项目ID实现行级数据隔离，防止用户越权访问其他项目数据。
- **输入校验**：所有用户输入均通过Pydantic模型校验，防止SQL注入和XSS攻击。
- **操作审计**：关键操作（创建、修改、删除）必须记录操作日志，日志不可被普通用户修改或删除。

#### 1.2.4 扩展性需求

- **数据库扩展**：当前使用SQLite单机部署，代码层面兼容PostgreSQL、MySQL等关系型数据库，切换时仅需修改连接URL。
- **功能扩展**：系统采用模块化设计，新增功能模块（如能源管理、资产管理）时，只需增加对应的路由、模型、前端页面，不影响现有模块。
- **接口扩展**：后端API遵循RESTful规范，版本号嵌入URL路径（`/api/v1/...`），后续升级可通过 `/api/v2/` 并行提供新版本接口。

#### 1.2.5 易用性需求

- **界面统一**：PC端基于Element Plus组件库，界面风格统一，操作习惯符合国内用户认知。
- **表单校验**：前端实时校验表单输入，错误即时提示，减少后端往返。
- **消息反馈**：所有操作（保存、删除、登录）均通过 `ElMessage` 给出成功或失败提示。
- **响应式适配**：PC端管理后台适配1366×768及以上分辨率；微信小程序自适应不同尺寸的手机屏幕。

---

## 2. 系统架构设计

### 2.1 总体架构

本系统采用经典的B/S架构（Browser/Server）结合微信小程序移动端（C/S轻量端）的混合架构模式，总体分为四层：

```
┌─────────────────────────────────────────────────────────────┐
│                      表现层 (Presentation)                    │
│  ┌─────────────────┐    ┌─────────────────┐                │
│  │   PC管理端       │    │  微信小程序端    │                │
│  │  Vue3 + Vite    │    │  WXML + WXSS    │                │
│  │  Element Plus   │    │  原生JS         │                │
│  │  ECharts        │    │                 │                │
│  └────────┬────────┘    └────────┬────────┘                │
└───────────┼──────────────────────┼──────────────────────────┘
            │ HTTPS / HTTP         │ HTTPS (wx.request)
            ▼                      ▼
┌─────────────────────────────────────────────────────────────┐
│                      接入层 (Access Layer)                    │
│              Nginx（反向代理、SSL终结、静态文件托管）            │
└─────────────────────────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────┐
│                      应用层 (Application)                     │
│              FastAPI + Uvicorn（Python ASGI）                 │
│  ┌──────────┬──────────┬──────────┬──────────┬──────────┐  │
│  │ 认证模块  │ 项目管理  │ 工单管理  │ 设备管理  │ 驾驶舱   │  │
│  │ 用户模块  │ 消防模块  │ 访客模块  │ 巡更模块  │ 日志模块 │  │
│  └──────────┴──────────┴──────────┴──────────┴──────────┘  │
└─────────────────────────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────┐
│                      数据层 (Data Layer)                      │
│  ┌─────────────────┐    ┌─────────────────┐                │
│  │  SQLite /       │    │    文件存储      │                │
│  │  PostgreSQL     │    │   (uploads/)    │                │
│  │  SQLAlchemy ORM │    │                 │                │
│  └─────────────────┘    └─────────────────┘                │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 技术选型理由

#### 2.2.1 后端：Python + FastAPI

- **开发效率高**：FastAPI基于Python类型注解自动生成交互式API文档（Swagger UI / ReDoc），前后端联调成本极低。
- **性能优异**：基于Starlette和Pydantic，异步IO支持高并发，性能接近Node.js和Go语言框架。
- **数据校验强**：Pydantic模型自动完成请求参数校验、序列化和文档生成，减少大量手写校验代码。
- **生态成熟**：SQLAlchemy是Python最成熟的ORM库，支持多种数据库；Passlib和python-jose提供标准的密码和JWT支持。

#### 2.2.2 前端PC端：Vue 3 + Element Plus + Vite

- **Vue 3**：Composition API使复杂业务逻辑更易组织和复用；响应式系统性能优于Vue 2。
- **Element Plus**：国内最成熟的企业级Vue组件库，表格、表单、对话框、消息提示等组件开箱即用，文档完善。
- **Vite**：基于ESM的开发服务器启动速度极快（秒级），HMR热更新几乎无感知，构建产物体积小。
- **ECharts**：百度开源可视化库，图表类型丰富，配置灵活，与Vue结合通过 `vue-echarts` 组件化封装。

#### 2.2.3 移动端：微信小程序

- **用户触达成本低**：物业一线人员普遍使用微信，无需额外安装App，扫码或搜索即可使用。
- **原生能力丰富**：可直接调用扫码、拍照、地理位置、消息推送等微信原生能力，满足现场作业需求。
- **开发成本低**：相比Flutter或React Native，微信小程序技术栈简单（WXML/WXSS/JS），学习和维护成本低。

#### 2.2.4 数据库：SQLite（开发/小规模）→ PostgreSQL（生产/大规模）

- **SQLite**：零配置、单文件、无需独立数据库进程，非常适合中小物业企业的单机部署场景，备份只需复制一个文件。
- **PostgreSQL**：开源、功能强大、支持复杂查询和高并发，当企业规模扩大时，仅需修改 `DATABASE_URL` 即可无缝迁移，SQLAlchemy ORM屏蔽了底层差异。

### 2.3 部署架构

#### 2.3.1 开发环境

- 开发者本地同时运行后端Uvicorn（端口8000）和前端Vite DevServer（端口5173），通过Vite代理解决跨域。
- 微信小程序使用微信开发者工具，连接本地后端API进行调试。

#### 2.3.2 生产环境（推荐）

- **Web服务器**：Nginx监听80/443端口，处理HTTPS证书、静态文件（前端dist目录）、反向代理API请求至Uvicorn。
- **应用服务器**：Uvicorn运行FastAPI应用，建议开启多工作进程（`--workers 4`）。
- **数据库服务器**：如使用PostgreSQL，建议独立部署，并配置主从复制或定时备份。
- **文件存储**：上传文件存放于服务器本地目录或对象存储（如阿里云OSS）。

---

## 3. 数据库设计

### 3.1 ER关系概述

本系统数据库设计遵循第三范式（3NF），核心实体及其关系如下：

- **公司（Company）** 1:N **项目（Project）**：一个物业公司可管理多个公建项目。
- **项目（Project）** 1:N **用户项目关联（UserProject）**：一个项目可关联多名员工。
- **用户（User）** 1:N **用户项目关联（UserProject）**：一名员工可参与多个项目。
- **用户（User）** N:M **角色（Role）**：通过 `role_id` 外键关联，一个用户拥有一个角色，一个角色可分配给多名用户。
- **角色（Role）** N:M **权限（Permission）**：通过 `role_permissions` 关联表实现多对多。
- **项目（Project）** 1:N **工单（WorkOrder）**：一个项目下有多张工单。
- **工单（WorkOrder）** 1:N **工单记录（WorkOrderRecord）**：一张工单有多条处理记录。
- **项目（Project）** 1:N **设备（Equipment）**：一个项目下有多台设备。
- **设备（Equipment）** 1:N **维保计划（MaintenancePlan）**：一台设备可有多个维保计划。
- **设备（Equipment）** 1:N **维保记录（MaintenanceRecord）**：一台设备有多条维保记录。
- **项目（Project）** 1:N **消防设施（FireFacility）**、**消防演练（FireDrill）**、**访客（Visitor）**、**车辆（Vehicle）**、**巡更路线（PatrolRoute）**。
- **用户（User）** 1:N **操作日志（OperationLog）**：一名用户可产生多条操作日志。

### 3.2 数据表结构详述

#### 3.2.1 基础混入表（非独立表）

**TimestampMixin**：为业务表自动提供创建时间和更新时间。
| 字段名 | 类型 | 说明 |
|--------|------|------|
| created_at | DateTime | 记录创建时间，server_default=now() |
| updated_at | DateTime | 记录更新时间，server_default=now(), onupdate=now() |

**SoftDeleteMixin**：为业务表提供逻辑删除能力。
| 字段名 | 类型 | 说明 |
|--------|------|------|
| is_deleted | Integer | 0=正常，1=已删除，默认0 |

#### 3.2.2 权限相关表

**permissions（权限表）**
| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | Integer | PK, auto | 主键 |
| name | String(50) | NOT NULL | 权限名称，如“项目查看” |
| code | String(50) | UNIQUE, NOT NULL | 权限编码，如 `project:view` |
| module | String(50) | NOT NULL | 所属模块：project/workorder/equipment/system |
| created_at | DateTime | NOT NULL | 创建时间 |
| updated_at | DateTime | NOT NULL | 更新时间 |

**roles（角色表）**
| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | Integer | PK, auto | 主键 |
| name | String(50) | NOT NULL | 角色名称，如“超级管理员” |
| code | String(50) | UNIQUE, NOT NULL | 角色编码，如 `admin` |
| description | String(200) | | 角色描述 |
| created_at | DateTime | NOT NULL | 创建时间 |
| updated_at | DateTime | NOT NULL | 更新时间 |

**role_permissions（角色权限关联表）**
| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| role_id | Integer | FK(roles.id), PK | 角色ID |
| permission_id | Integer | FK(permissions.id), PK | 权限ID |

#### 3.2.3 用户相关表

**users（用户表）**
| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | Integer | PK, auto | 主键 |
| username | String(50) | UNIQUE, NOT NULL | 登录用户名 |
| real_name | String(50) | | 真实姓名 |
| phone | String(20) | | 手机号 |
| email | String(100) | | 电子邮箱 |
| password_hash | String(255) | NOT NULL | bcrypt哈希后的密码 |
| role_id | Integer | FK(roles.id), default=2 | 角色ID，2=普通员工 |
| is_active | Boolean | default=True | 账号状态 |
| avatar | String(255) | | 头像URL |
| last_login | DateTime | | 最后登录时间 |
| created_at | DateTime | NOT NULL | 创建时间 |
| updated_at | DateTime | NOT NULL | 更新时间 |
| is_deleted | Integer | default=0 | 逻辑删除标记 |

**operation_logs（操作日志表）**
| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | Integer | PK, auto | 主键 |
| user_id | Integer | FK(users.id) | 操作用户ID |
| action | String(50) | NOT NULL | 动作：CREATE/UPDATE/DELETE/LOGIN/EXPORT |
| module | String(50) | NOT NULL | 操作模块 |
| detail | Text | | 操作详情 |
| ip_address | String(50) | | 客户端IP |
| created_at | DateTime | NOT NULL | 操作时间 |

#### 3.2.4 项目相关表

**companies（公司表）**
| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | Integer | PK, auto | 主键 |
| name | String(100) | NOT NULL | 公司名称 |
| address | String(255) | | 公司地址 |
| contact_phone | String(20) | | 联系电话 |
| logo | String(255) | | 公司Logo URL |
| created_at | DateTime | NOT NULL | 创建时间 |
| updated_at | DateTime | NOT NULL | 更新时间 |

**projects（项目表）**
| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | Integer | PK, auto | 主键 |
| company_id | Integer | FK(companies.id), default=1 | 所属公司 |
| name | String(100) | NOT NULL | 项目名称 |
| address | String(255) | | 项目地址 |
| project_type | String(50) | | 类型：行政中心/文化场馆/学校/医院/其他 |
| contract_start | Date | | 合同开始日期 |
| contract_end | Date | | 合同结束日期 |
| status | String(20) | default="运营中" | 运营中/即将到期/已归档 |
| manager_id | Integer | FK(users.id) | 项目经理ID |
| func_modules | JSON | default=list | 启用的功能模块列表 |
| area_size | Integer | | 建筑面积（平方米） |
| description | Text | | 项目描述 |
| created_at | DateTime | NOT NULL | 创建时间 |
| updated_at | DateTime | NOT NULL | 更新时间 |
| is_deleted | Integer | default=0 | 逻辑删除标记 |

**user_projects（用户项目关联表）**
| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | Integer | PK, auto | 主键 |
| user_id | Integer | FK(users.id), NOT NULL | 用户ID |
| project_id | Integer | FK(projects.id), NOT NULL | 项目ID |
| role_in_project | String(50) | default="成员" | 项目内角色：项目经理/主管/成员 |
| joined_at | DateTime | | 加入时间 |

#### 3.2.5 工单相关表

**work_orders（工单表）**
| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | Integer | PK, auto | 主键 |
| project_id | Integer | FK(projects.id), NOT NULL | 所属项目 |
| order_no | String(50) | UNIQUE, NOT NULL | 工单编号 |
| wo_type | String(30) | NOT NULL | 工单类型：维修/保洁/绿化/安保/消防/设备/其他 |
| category | String(50) | | 细分类型：弱电/强电/水电/土建/日常保洁... |
| title | String(200) | NOT NULL | 工单标题 |
| description | Text | | 问题描述 |
| status | String(20) | default="待分配" | 待分配/进行中/待验收/已完成/已关闭 |
| priority | String(10) | default="中" | 紧急/高/中/低 |
| creator_id | Integer | FK(users.id) | 创建人 |
| assignee_id | Integer | FK(users.id) | 处理人 |
| source | String(20) | default="网页" | 来源：电话/扫码/网页/巡检/计划生成 |
| location | String(255) | | 问题位置 |
| images | JSON | default=list | 现场照片URL列表 |
| completed_at | DateTime | | 完成时间 |
| rating | Integer | | 客户评价1-5星 |
| rating_comment | Text | | 评价文字 |
| deadline | DateTime | | 截止日期 |
| created_at | DateTime | NOT NULL | 创建时间 |
| updated_at | DateTime | NOT NULL | 更新时间 |
| is_deleted | Integer | default=0 | 逻辑删除标记 |

**work_order_records（工单记录表）**
| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | Integer | PK, auto | 主键 |
| work_order_id | Integer | FK(work_orders.id), NOT NULL | 所属工单 |
| operator_id | Integer | FK(users.id) | 操作人 |
| action | String(50) | NOT NULL | 动作：创建/派单/开始处理/完成/验收/关闭 |
| content | Text | | 操作内容/备注 |
| images | JSON | default=list | 现场照片 |
| created_at | DateTime | NOT NULL | 记录时间 |

#### 3.2.6 设备相关表

**equipments（设备表）**
| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | Integer | PK, auto | 主键 |
| project_id | Integer | FK(projects.id), NOT NULL | 所属项目 |
| name | String(100) | NOT NULL | 设备名称 |
| code | String(50) | NOT NULL | 设备编号 |
| category | String(30) | NOT NULL | 类别：暖通/电梯/给排水/配电/消防/其他 |
| brand | String(50) | | 品牌 |
| model | String(50) | | 型号 |
| location | String(255) | | 安装位置 |
| status | String(20) | default="正常" | 正常/故障/维修中/报废 |
| purchase_date | Date | | 采购日期 |
| warranty_end | Date | | 保修到期日 |
| supplier | String(100) | | 供应商 |
| qr_code | String(255) | | 二维码内容/URL |
| params | JSON | default=dict | 运行参数/规格 |
| install_date | Date | | 安装日期 |
| created_at | DateTime | NOT NULL | 创建时间 |
| updated_at | DateTime | NOT NULL | 更新时间 |
| is_deleted | Integer | default=0 | 逻辑删除标记 |

**maintenance_plans（维保计划表）**
| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | Integer | PK, auto | 主键 |
| equipment_id | Integer | FK(equipments.id), NOT NULL | 关联设备 |
| project_id | Integer | FK(projects.id), NOT NULL | 所属项目 |
| plan_type | String(20) | NOT NULL | 类型：保养/检测/维修 |
| frequency | String(20) | NOT NULL | 频次：每日/每周/每月/每季/每年 |
| next_date | Date | NOT NULL | 下次执行日期 |
| last_date | Date | | 上次执行日期 |
| standard_sop | Text | | 标准作业指导书 |
| status | String(20) | default="启用" | 启用/暂停/完成 |
| created_at | DateTime | NOT NULL | 创建时间 |
| updated_at | DateTime | NOT NULL | 更新时间 |

**maintenance_records（维保记录表）**
| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | Integer | PK, auto | 主键 |
| maintenance_plan_id | Integer | FK(maintenance_plans.id) | 关联计划 |
| equipment_id | Integer | FK(equipments.id), NOT NULL | 关联设备 |
| operator_id | Integer | FK(users.id) | 执行人 |
| result | String(20) | | 结果：正常/异常/已修复 |
| cost | Integer | | 费用（元） |
| content | Text | | 维保内容 |
| images | JSON | default=list | 现场照片 |
| created_at | DateTime | NOT NULL | 执行时间 |

#### 3.2.7 其他业务表

**fire_facilities（消防设施表）**、**fire_drills（消防演练表）**、**visitors（访客表）**、**vehicles（车辆表）**、**patrol_routes（巡更路线表）**、**patrol_points（巡更点位表）**、**patrol_records（巡更记录表）** 的字段设计详见源代码中对应的SQLAlchemy模型定义文件，此处不再逐一赘述。所有表均遵循统一的设计规范：包含主键、外键、必要的业务字段、TimestampMixin时间戳字段，业务主表额外包含SoftDeleteMixin逻辑删除字段。

---

## 4. 接口设计

### 4.1 RESTful API 规范

本系统后端API严格遵循RESTful设计规范：
- **URL设计**：资源名词使用复数形式，层级关系通过路径表达，如 `/api/v1/projects/{id}/members`。
- **HTTP方法**：GET（查询）、POST（创建）、PUT（全量更新）、DELETE（删除）。
- **状态码**：200（成功）、201（创建成功）、400（请求参数错误）、401（未认证）、403（无权限）、404（资源不存在）、500（服务器内部错误）。
- **认证方式**：请求头携带 `Authorization: Bearer <JWT_TOKEN>`。
- **响应格式**：成功时直接返回数据对象或数组；失败时返回JSON `{ "detail": "错误描述" }`。

### 4.2 核心API列表

| 模块 | 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|------|
| 认证 | POST | /api/v1/auth/login | 用户登录，返回JWT | 公开 |
| 认证 | GET | /api/v1/auth/me | 获取当前登录用户信息 | 登录用户 |
| 认证 | POST | /api/v1/auth/change-password | 修改密码 | 登录用户 |
| 用户 | GET | /api/v1/users | 用户列表（支持分页、筛选） | 管理员 |
| 用户 | POST | /api/v1/users | 创建用户 | 管理员 |
| 用户 | PUT | /api/v1/users/{id} | 更新用户 | 管理员 |
| 用户 | DELETE | /api/v1/users/{id} | 删除用户 | 管理员 |
| 用户 | GET | /api/v1/users/roles/list | 角色列表 | 登录用户 |
| 项目 | GET | /api/v1/projects | 项目列表（关键词、状态筛选） | 登录用户（项目隔离） |
| 项目 | POST | /api/v1/projects | 创建项目 | 管理员 |
| 项目 | GET | /api/v1/projects/{id} | 项目详情 | 登录用户（项目隔离） |
| 项目 | PUT | /api/v1/projects/{id} | 更新项目 | 管理员 |
| 项目 | DELETE | /api/v1/projects/{id} | 删除项目 | 管理员 |
| 项目 | POST | /api/v1/projects/assign-user | 分配用户至项目 | 管理员 |
| 项目 | GET | /api/v1/projects/{id}/members | 项目成员列表 | 登录用户 |
| 工单 | GET | /api/v1/work-orders | 工单列表（多条件筛选、分页） | 登录用户（项目隔离） |
| 工单 | POST | /api/v1/work-orders | 创建工单 | 登录用户 |
| 工单 | GET | /api/v1/work-orders/{id} | 工单详情 | 登录用户 |
| 工单 | PUT | /api/v1/work-orders/{id} | 更新工单 | 登录用户 |
| 工单 | DELETE | /api/v1/work-orders/{id} | 删除工单 | 登录用户 |
| 设备 | GET | /api/v1/equipment | 设备列表（分类、状态、关键词筛选） | 登录用户 |
| 设备 | POST | /api/v1/equipment | 登记设备 | 登录用户 |
| 设备 | GET | /api/v1/equipment/{id} | 设备详情 | 登录用户 |
| 设备 | PUT | /api/v1/equipment/{id} | 更新设备 | 登录用户 |
| 设备 | DELETE | /api/v1/equipment/{id} | 删除设备 | 登录用户 |
| 设备 | GET | /api/v1/equipment/{id}/maintenance-records | 设备维保记录 | 登录用户 |
| 驾驶舱 | GET | /api/v1/dashboard/overview | 总览数据（KPI、图表） | 登录用户 |
| 驾驶舱 | GET | /api/v1/dashboard/project/{id} | 单项目看板数据 | 登录用户 |

### 4.3 请求响应示例

#### 示例1：用户登录

**请求：**
```http
POST /api/v1/auth/login HTTP/1.1
Content-Type: application/json

{
  "username": "admin",
  "password": "admin123"
}
```

**响应（成功）：**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "username": "admin",
    "real_name": "系统管理员",
    "role_id": 1,
    "avatar": null
  }
}
```

**响应（失败）：**
```json
{
  "detail": "用户名或密码错误"
}
```

#### 示例2：创建工单

**请求：**
```http
POST /api/v1/work-orders HTTP/1.1
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json

{
  "project_id": 1,
  "wo_type": "维修",
  "category": "强电",
  "title": "3楼走廊照明故障",
  "description": "走廊东侧3盏LED灯不亮，需更换驱动电源",
  "priority": "中",
  "location": "主楼3层东侧走廊"
}
```

**响应（成功）：**
```json
{
  "id": 5,
  "project_id": 1,
  "order_no": "WO20260428104532",
  "wo_type": "维修",
  "category": "强电",
  "title": "3楼走廊照明故障",
  "description": "走廊东侧3盏LED灯不亮，需更换驱动电源",
  "status": "待分配",
  "priority": "中",
  "creator_id": 1,
  "assignee_id": null,
  "source": "网页",
  "location": "主楼3层东侧走廊",
  "images": [],
  "completed_at": null,
  "rating": null,
  "rating_comment": null,
  "deadline": null,
  "created_at": "2026-04-28T10:45:32",
  "updated_at": "2026-04-28T10:45:32",
  "records": [],
  "creator": {"id": 1, "username": "admin", "real_name": "系统管理员"},
  "assignee": null
}
```

#### 示例3：驾驶舱总览

**请求：**
```http
GET /api/v1/dashboard/overview HTTP/1.1
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**响应（成功，已截断部分图表数据）：**
```json
{
  "kpi_cards": [
    {"title": "在管项目", "value": 3, "unit": "个"},
    {"title": "工单总数", "value": 12, "unit": "张"},
    {"title": "待处理工单", "value": 2, "unit": "张", "alert": true},
    {"title": "设备总数", "value": 8, "unit": "台"},
    {"title": "故障设备", "value": 0, "unit": "台", "alert": false}
  ],
  "work_order_trend": {
    "categories": ["04-21","04-22","04-23","04-24","04-25","04-26","04-27"],
    "data": [1, 0, 2, 1, 3, 2, 1]
  },
  "work_order_by_type": [
    {"name": "维修", "value": 5},
    {"name": "保洁", "value": 3},
    {"name": "安保", "value": 2},
    {"name": "消防", "value": 2}
  ],
  "equipment_status": [
    {"name": "正常", "value": 7},
    {"name": "维修中", "value": 1}
  ],
  "project_health": [
    {"name": "市行政中心", "completion_rate": 85.7, "status": "运营中"},
    {"name": "市文化馆", "completion_rate": 60.0, "status": "运营中"}
  ]
}
```

---

## 5. 安全设计

### 5.1 RBAC权限模型

本系统采用基于角色的访问控制（RBAC）模型，核心实体包括用户（User）、角色（Role）、权限（Permission）：

- **用户**：系统的实际使用者，每个用户只能拥有一个角色（通过 `users.role_id` 外键关联）。
- **角色**：权限的集合，预置三种角色：
  - 超级管理员（`admin`）：拥有系统全部数据和功能的访问权限，不受项目隔离限制。
  - 项目经理（`project_manager`）：可管理所分配项目的工单、设备，可查看项目数据。
  - 普通员工（`staff`）：仅可查看所分配项目的数据，执行工单处理等操作。
- **权限**：最小粒度的访问控制单元，如 `project:view`、`workorder:manage` 等。角色与权限为多对多关系，通过 `role_permissions` 关联表实现。

当前V1.0版本在接口层面主要通过 `role_id` 进行快速权限判断（如 `require_admin` 依赖），后续版本可通过检查用户角色的权限列表实现更细粒度的按钮级权限控制。

### 5.2 数据隔离（项目级）

多项目管理的核心安全需求是确保不同项目的数据相互隔离。本系统通过以下机制实现：

1. **项目关联外键**：所有业务表（工单、设备、消防、访客、巡更）均包含 `project_id` 外键，确保每条数据都归属特定项目。
2. **用户项目关联表**：`user_projects` 表记录用户与项目的多对多关系，管理员可通过“分配用户至项目”功能控制用户的数据可见范围。
3. **查询过滤器**：在所有业务查询接口中，系统首先通过 `get_user_project_ids()` 函数获取当前用户有权限访问的项目ID列表，然后在SQL查询中附加 `project_id IN (allowed_ids)` 条件。超级管理员（role_id=1）返回全部项目ID，普通用户仅返回其关联的项目ID。
4. **操作权限校验**：在创建、更新、删除等写操作前，系统校验用户是否具备目标项目的操作权限，否则返回HTTP 403 Forbidden。

### 5.3 JWT认证机制

本系统采用JSON Web Token（JWT）实现无状态用户认证：

1. **登录流程**：用户提交用户名和密码，后端验证通过后，使用 `create_access_token()` 生成JWT，有效期默认为24小时（`ACCESS_TOKEN_EXPIRE_MINUTES = 1440`）。
2. **Token结构**：Payload包含用户ID（`sub`）和过期时间（`exp`），使用HS256算法和服务器端密钥签名。
3. **请求携带**：前端在每次API请求的 `Authorization` 头中携带 `Bearer <token>`。
4. **Token验证**：后端通过 `OAuth2PasswordBearer` 提取Token，调用 `decode_token()` 验证签名和过期时间，解析出用户ID后查询数据库获取当前用户对象。
5. **Token失效**：Token过期后，前端拦截401响应，自动跳转至登录页，用户需重新登录获取新Token。

### 5.4 密码加密

用户密码绝不以明文形式存储或传输：
- **存储**：数据库中存储的是通过 `bcrypt` 算法哈希后的密码（`password_hash`），salt自动管理，抗彩虹表和暴力破解。
- **传输**：登录请求通过HTTPS加密传输，防止中间人截获明文密码。
- **校验**：登录时，后端使用 `verify_password()` 将用户输入的明文密码与数据库中的哈希值进行比对，而非解密哈希值。

### 5.5 操作审计

为追踪数据变更历史和落实安全责任，系统记录所有关键操作：
- **记录内容**：操作人ID、动作类型（CREATE/UPDATE/DELETE/LOGIN/EXPORT）、操作模块、操作详情、客户端IP地址、操作时间。
- **存储位置**：`operation_logs` 表。
- **不可篡改**：普通用户无权限访问和修改操作日志，仅超级管理员可查询日志列表（后续版本扩展）。
- **应用场景**：数据异常追溯、安全事件调查、员工绩效考核。

---

**文档结束**

*本文档由《公建物业多项目管理应用系统 V1.0》开发团队编制，用于软件著作权登记及企业系统架构备案。*
