# 个人智能账单多维度统计分析系统

一个功能完善的个人财务管理系统，支持收支记账、分类管理、预算提醒、多维度统计分析和图表可视化。

---

## 📋 目录

- [功能特性](#功能特性)
- [技术栈](#技术栈)
- [数据库设计](#数据库设计)
- [安装运行](#安装运行)
- [使用指南](#使用指南)
- [项目结构](#项目结构)
- [权限系统](#权限系统)

---

## ✨ 功能特性

### 核心功能

| 功能模块 | 功能描述 |
|---------|---------|
| **收支记账** | 支持收入/支出两种类型，支持多分类标签 |
| **分类管理** | 预设默认分类，支持自定义分类标签 |
| **预算管理** | 支持月度总预算和分类预算，超额提醒 |
| **统计分析** | 月度/年度统计、趋势分析、分类占比分析 |
| **检索筛选** | 支持关键词、日期、金额、分类等多条件搜索 |
| **图表展示** | 柱状图、折线图、饼图可视化统计数据 |
| **备份恢复** | 支持数据备份和恢复，防止数据丢失 |
| **权限管理** | 管理员/普通用户两级权限系统 |

### 特色功能

- **预算提醒机制**：预算使用超过80%时提醒，超过100%时严重提醒
- **消费趋势分析**：支持环比增长率计算、峰值分析
- **多维度统计**：分类排行、每日统计、月度明细、TOP10分析
- **数据可视化**：matplotlib生成专业图表，支持中文显示
- **数据安全**：bcrypt密码加密，SQLite本地存储

---

## 🛠️ 技术栈

| 技术 | 版本 | 用途 |
|-----|------|-----|
| Python | 3.7+ | 主编程语言 |
| SQLAlchemy | 2.0+ | ORM数据库框架 |
| SQLite | 3.0+ | 本地数据库 |
| bcrypt | 4.0+ | 密码加密 |
| matplotlib | 3.8+ | 图表可视化 |
| rich | 13.0+ | 命令行美化（可选） |
| numpy | 1.26+ | 数据计算 |

---

## 📊 数据库设计

### 数据库概述

系统采用 SQLite 数据库，通过 SQLAlchemy ORM 进行数据管理。数据库文件位于 `data/billing_system.db`。

### 数据表结构

#### 1. 用户表 (users)

存储系统用户信息，支持角色区分（管理员/普通用户）。

| 字段名 | 类型 | 约束 | 说明 |
|-------|------|------|------|
| id | Integer | PRIMARY KEY | 用户ID（自增） |
| username | String(50) | UNIQUE, NOT NULL | 用户名（唯一） |
| password_hash | String(255) | NOT NULL | 密码哈希值（bcrypt加密） |
| role | String(20) | NOT NULL, DEFAULT 'user' | 角色：admin/user |
| real_name | String(50) | NULLABLE | 真实姓名 |
| email | String(100) | NULLABLE | 电子邮箱 |
| is_active | Boolean | DEFAULT True | 是否活跃 |
| created_at | DateTime | DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DateTime | ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

**索引说明：**
- `username`：唯一索引，用于快速登录查询
- `is_active`：普通索引，用于筛选活跃用户

#### 2. 分类表 (categories)

存储收支分类，支持系统分类和用户自定义分类。

| 字段名 | 类型 | 约束 | 说明 |
|-------|------|------|------|
| id | Integer | PRIMARY KEY | 分类ID（自增） |
| name | String(50) | NOT NULL | 分类名称 |
| type | String(20) | NOT NULL | 类型：income/expense |
| icon | String(10) | DEFAULT '📁' | 图标（emoji） |
| is_system | Boolean | DEFAULT False | 是否系统分类 |
| user_id | Integer | FOREIGN KEY | 所属用户ID（NULL为系统分类） |
| description | String(200) | NULLABLE | 分类描述 |
| created_at | DateTime | DEFAULT CURRENT_TIMESTAMP | 创建时间 |

**索引说明：**
- `(user_id, type)`：复合索引，用于快速查询用户的收入/支出分类
- `is_system`：普通索引，用于区分系统分类和自定义分类

**默认分类：**

收入分类（5个）：
- 工资 💼、奖金 🎁、投资收益 📈、兼职收入 💻、其他收入 💵

支出分类（10个）：
- 餐饮 🍽️、交通 🚗、购物 🛒、娱乐 🎮、医疗 🏥、
- 教育 📚、住房 🏠、水电 💡、通讯 📱、其他支出 💰

#### 3. 交易记录表 (transactions)

存储所有收支交易记录，是系统的核心数据表。

| 字段名 | 类型 | 约束 | 说明 |
|-------|------|------|------|
| id | Integer | PRIMARY KEY | 交易ID（自增） |
| amount | DECIMAL(12,2) | NOT NULL | 交易金额（精确到分） |
| type | String(20) | NOT NULL | 类型：income/expense |
| description | String(200) | NULLABLE | 交易描述 |
| transaction_date | Date | NOT NULL | 交易日期 |
| user_id | Integer | FOREIGN KEY, NOT NULL | 所属用户ID |
| category_id | Integer | FOREIGN KEY | 分类ID |
| created_at | DateTime | DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DateTime | ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

**索引说明：**
- `(user_id, transaction_date)`：复合索引，用于按月/按年查询
- `(user_id, type)`：复合索引，用于统计收入/支出
- `category_id`：普通索引，用于分类统计
- `created_at`：普通索引，用于时间范围查询

**金额精度：**
- 使用 DECIMAL(12,2) 类型，确保金额计算精确
- 支持范围：0.01 ~ 9999999999.99（约100亿）

#### 4. 预算表 (budgets)

存储用户设置的预算信息，支持总预算和分类预算。

| 字段名 | 类型 | 约束 | 说明 |
|-------|------|------|------|
| id | Integer | PRIMARY KEY | 预算ID（自增） |
| amount | DECIMAL(12,2) | NOT NULL | 预算金额 |
| year | Integer | NOT NULL | 年份 |
| month | Integer | NULLABLE | 月份（NULL表示年度预算） |
| user_id | Integer | FOREIGN KEY, NOT NULL | 所属用户ID |
| category_id | Integer | FOREIGN KEY | 分类ID（NULL表示总预算） |
| created_at | DateTime | DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DateTime | ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

**索引说明：**
- `(user_id, year, month, category_id)`：唯一复合索引，防止重复设置
- `user_id`：普通索引，用于查询用户预算

**预算类型：**

| 类型 | month | category_id | 说明 |
|-----|-------|-------------|------|
| 月度总预算 | 非空 | NULL | 某个月的总支出预算 |
| 年度总预算 | NULL | NULL | 某一年的总支出预算 |
| 月度分类预算 | 非空 | 非空 | 某个月某个分类的预算 |
| 年度分类预算 | NULL | 非空 | 某一年某个分类的预算 |

### 实体关系图 (ER图)

```
┌─────────────┐       ┌─────────────┐
│    users    │       │  categories │
├─────────────┤       ├─────────────┤
│ id (PK)     │◄──┐   │ id (PK)     │
│ username    │   │   │ name        │
│ password_hash   │   │ type        │
│ role        │   │   │ icon        │
│ real_name   │   │   │ is_system   │
│ email       │   │   │ user_id (FK)├───┐
│ is_active   │   │   └─────────────┘   │
└─────────────┘   │         │           │
        │         │         │           │
        │         │         │           │
        ▼         ▼         ▼           │
┌─────────────────────────────┐         │
│         transactions        │         │
├─────────────────────────────┤         │
│ id (PK)                     │         │
│ amount                      │         │
│ type                        │         │
│ description                 │         │
│ transaction_date            │         │
│ user_id (FK) ───────────────┘         │
│ category_id (FK) ─────────────────────┘
└─────────────────────────────┘
        │
        ▼
┌─────────────────────────────┐
│          budgets            │
├─────────────────────────────┤
│ id (PK)                     │
│ amount                      │
│ year                        │
│ month                       │
│ user_id (FK) ───────────────┘
│ category_id (FK) ─────────────────────
└─────────────────────────────┘
```

### 数据字典

#### 交易类型 (type)

| 常量值 | 说明 |
|-------|------|
| 'income' | 收入 |
| 'expense' | 支出 |

#### 用户角色 (role)

| 常量值 | 说明 | 权限 |
|-------|------|------|
| 'admin' | 管理员 | 查看/管理所有用户、全量备份恢复、系统管理 |
| 'user' | 普通用户 | 仅管理自己的数据、个人备份恢复 |

#### 预算提醒阈值

| 阈值 | 常量名 | 说明 |
|------|-------|------|
| 80% | BUDGET_WARNING_THRESHOLD | 预算使用超过80%时警告提醒 |
| 100% | BUDGET_CRITICAL_THRESHOLD | 预算使用超过100%时严重提醒 |

---

## 🚀 安装运行

### 环境要求

- Python 3.7 或更高版本
- pip 包管理器
- 操作系统：Windows / macOS / Linux

### 安装步骤

#### 1. 下载项目

将项目文件下载到本地目录，例如 `d:\ai_code\029`

#### 2. 创建虚拟环境（推荐）

```bash
# 进入项目目录
cd d:\ai_code\029

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

#### 3. 安装依赖

```bash
pip install -r requirements.txt
```

依赖列表：

| 包名 | 版本 | 用途 |
|-----|------|-----|
| SQLAlchemy | 2.0.23 | ORM数据库框架 |
| bcrypt | 4.1.2 | 密码加密 |
| python-dateutil | 2.8.2 | 日期处理 |
| matplotlib | 3.8.2 | 图表可视化 |
| numpy | 1.26.2 | 数据计算 |
| rich | 13.7.0 | 命令行美化 |
| pydantic | 2.5.2 | 数据验证 |

#### 4. 运行系统

```bash
python main.py
```

### 首次运行

首次运行系统会自动：

1. 创建必要的目录结构：
   - `data/` - 数据库存储目录
   - `backups/` - 备份文件目录
   - `logs/` - 日志目录

2. 初始化 SQLite 数据库
3. 创建默认数据表
4. 创建默认管理员账户：
   - 用户名：`admin`
   - 密码：`admin123`
5. 为管理员创建默认分类

---

## 📖 使用指南

### 启动界面

运行程序后，显示欢迎菜单：

```
╔══════════════════════════════════════════════════════════════════════╗
║                                                                          ║
║    💰 个人智能账单多维度统计分析系统 💰                                ║
║                                                                          ║
║    版本: 1.0.0                                                           ║
║    功能: 收支记账 | 分类管理 | 统计分析 | 预算提醒 | 备份恢复         ║
║                                                                          ║
╚══════════════════════════════════════════════════════════════════════╝

======================================================================
欢迎使用个人智能账单多维度统计分析系统
======================================================================

【请选择操作】
========================================
  1. 用户登录
  2. 用户注册
  0. 退出系统
========================================
请选择 (0-2): 
```

### 用户注册

新用户可以通过注册功能创建账户：

```
======================================================================
用户注册
======================================================================

用户名 (3-20字符): testuser
密码 (至少6字符): 123456
确认密码: 123456
真实姓名 (可选): 张三
电子邮箱 (可选): zhangsan@example.com

[SUCCESS] 注册成功！请使用新账户登录。
```

注册成功后，系统会自动为新用户创建默认分类。

### 用户登录

使用用户名和密码登录：

```
======================================================================
用户登录
======================================================================

用户名: admin
密码: admin123

[SUCCESS] 欢迎回来, 系统管理员!
```

登录成功后，会自动检查本月预算提醒。

### 主菜单

登录后显示主菜单：

```
======================================================================
当前用户: 系统管理员 | 角色: 管理员
======================================================================

【主菜单】
========================================
  1. 收支记账管理
  2. 分类标签管理
  3. 预算管理与提醒
  4. 多维度统计分析
  5. 账单检索筛选
  6. 图表统计展示
  7. 数据备份与恢复
  8. 账户设置
  9. 管理员功能
  0. 退出登录
========================================
请选择功能 (0-9): 
```

### 功能模块详解

#### 1. 收支记账管理

**添加收支记录：**

```
======================================================================
【添加收支记录】
======================================================================

请选择交易类型:
  1. 收入
  2. 支出
请选择 (1-2): 2

【支出分类列表】
  1. 🍽️ 餐饮
  2. 🚗 交通
  3. 🛒 购物
  4. 🎮 娱乐
  5. 🏥 医疗
  6. 📚 教育
  7. 🏠 住房
  8. 💡 水电
  9. 📱 通讯
  10. 💰 其他支出
请选择分类: 1

支出金额: 58.50

描述 (可选): 午餐

交易日期 (留空使用今天 2025-01-15)
日期 (YYYY-MM-DD): 

[SUCCESS] 支出记录添加成功！
  金额: 58.50 元
  分类: 餐饮
  日期: 2025-01-15
```

**查看账单：**
- 近期账单：查看最近N条记录
- 月度账单：按月份查看并显示汇总
- 年度账单：按年份查看并显示汇总

#### 2. 分类标签管理

- 查看所有分类：显示收入分类和支出分类
- 添加自定义分类：创建新的收入或支出分类
- 编辑分类：修改分类名称、图标、描述
- 删除分类：只能删除没有交易记录的分类

#### 3. 预算管理与提醒

**设置月度总预算：**

```
======================================================================
【设置月度总预算】
======================================================================

年份 (默认 2025): 
月份 (默认 1): 
预算金额: 5000.00

[SUCCESS] 2025年1月总预算设置成功: 5000.00 元
```

**查看预算：**

```
【支出分类占比】(总计: 2358.50 元)
---------------------------------------------------
排名    分类        金额        占比    累计占比
---------------------------------------------------
1     餐饮        856.00      36.3%   36.3%
2     交通        420.00      17.8%   54.1%
3     购物        380.00      16.1%   70.2%
4     娱乐        280.00      11.9%   82.1%
5     住房        200.00      8.5%    90.6%
6     通讯        120.00      5.1%    95.7%
7     水电        85.50       3.6%    99.3%
8     其他支出    17.00       0.7%    100.0%
```

**预算提醒示例：**

```
--------------------------------------------------
⚠️  预算提醒:
  ⚠️  月度总预算已使用 85.5%，请注意控制支出！
  ❌ 餐饮分类预算已使用 105.0%，已超出预算！
--------------------------------------------------
```

#### 4. 多维度统计分析

**月度统计详情：**
- 收入/支出汇总
- 净结余和交易笔数
- 支出分类排行（金额、占比）
- 每日支出统计

**年度统计详情：**
- 年度收支汇总
- 月均收支计算
- 储蓄率统计
- 月度明细列表
- TOP10支出分类

**消费趋势分析：**
```
最近 12 个月消费趋势分析
--------------------------------------------------

【总体趋势】
  分析周期: 2024-01-15 至 2025-01-15
  总支出: 28560.50 元
  月均支出: 2380.04 元
  环比增长率: 12.5%
  趋势: 支出呈上升趋势 (上升)

【峰值分析】
  最高支出月份: 11 月
  最高支出金额: 3500.00 元
  最低支出月份: 2 月
  最低支出金额: 1800.00 元

【月度趋势】
月份      支出        环比      
-----------------------------------
1月       2100.00     -         
2月       1800.00     -14.3%    
3月       2000.00     11.1%     
...
```

#### 5. 账单检索筛选

支持以下搜索方式：
- 按关键词搜索：搜索描述中的关键词
- 按日期范围搜索：指定开始和结束日期
- 按金额范围搜索：最小金额、最大金额
- 按分类搜索：选择特定分类
- 高级组合搜索：多条件组合搜索

#### 6. 图表统计展示

支持生成以下图表：
- 月度收支对比图（柱状图）
- 分类占比饼图（饼图）
- 消费趋势折线图（折线图）
- 每日消费柱状图（柱状图）

图表保存位置：项目目录下的 `charts/` 文件夹

#### 7. 数据备份与恢复

**创建备份：**
- 普通用户：备份自己的所有数据
- 管理员：可选择备份当前用户或全量备份所有用户

**恢复备份：**
- 从备份文件列表选择要恢复的备份
- 确认后恢复数据（会覆盖现有数据）

**查看备份列表：**
```
共找到 3 个备份文件:
---------------------------------------------------
序号   文件名                           创建时间              大小     
--------------------------------------------------------------------------------
1      billing_backup_20250115_103022.json 2025-01-15 10:30:22  15.2 KB
2      billing_backup_20250110_154530.json 2025-01-10 15:45:30  12.8 KB
3      billing_backup_20250101_082015.json 2025-01-01 08:20:15  10.5 KB
```

#### 8. 账户设置

- 修改密码：需要输入原密码验证
- 更新个人信息：修改真实姓名和电子邮箱

#### 9. 管理员功能（仅管理员可见）

- 查看所有用户：显示所有用户的详细信息
- 搜索用户：按用户名/真实姓名/邮箱搜索
- 编辑用户信息：修改用户的角色、真实姓名、邮箱
- 禁用/启用用户：禁用后用户无法登录

### 默认账户

| 用户名 | 密码 | 角色 | 说明 |
|-------|------|------|------|
| admin | admin123 | 管理员 | 默认系统管理员 |

**建议：首次登录后立即修改管理员密码！**

---

## 📁 项目结构

```
029/
├── main.py                  # 主程序入口（命令行界面）
├── config.py                # 系统配置文件
├── models.py                # 数据库模型定义
├── user_service.py          # 用户服务
├── category_service.py      # 分类服务
├── transaction_service.py   # 交易服务
├── budget_service.py        # 预算服务
├── statistics_service.py    # 统计服务
├── backup_service.py        # 备份服务
├── chart_service.py         # 图表服务
├── requirements.txt         # 依赖包列表
├── README.md                # 项目说明文档
├── .gitignore              # Git忽略文件
├── LICENSE                 # 许可证文件
│
├── data/                   # 数据目录（自动创建）
│   └── billing_system.db   # SQLite数据库文件
│
├── backups/                # 备份目录（自动创建）
│   └── billing_backup_*.json  # 备份文件
│
├── logs/                   # 日志目录（自动创建）
│   └── billing_system.log  # 系统日志
│
└── charts/                 # 图表目录（自动创建）
    └── *.png              # 生成的图表图片
```

---

## 🔐 权限系统

### 角色定义

系统采用两级权限模型：

#### 管理员 (admin)

权限列表：
- `view_all_users` - 查看所有用户
- `manage_users` - 管理用户（创建、编辑、禁用）
- `view_all_transactions` - 查看所有账单
- `manage_system_settings` - 管理系统设置
- `backup_restore` - 全量数据备份恢复
- `manage_categories` - 管理分类
- `view_statistics` - 查看统计
- `manage_budgets` - 管理预算
- `search_transactions` - 检索账单

#### 普通用户 (user)

权限列表：
- `view_own_transactions` - 查看自己的账单
- `manage_own_transactions` - 管理自己的账单
- `view_own_statistics` - 查看自己的统计
- `manage_own_budgets` - 管理自己的预算
- `manage_own_categories` - 管理自己的分类
- `search_own_transactions` - 检索自己的账单

### 权限校验

系统在关键操作前会进行权限校验：

1. **数据隔离**：普通用户只能访问自己的数据
   - 所有查询自动添加 `user_id` 过滤条件
   - 更新/删除操作验证数据所属用户

2. **功能权限**：部分功能仅管理员可见
   - 管理员菜单（主菜单选项9）
   - 全量备份恢复

3. **特殊保护**：
   - 不能禁用默认管理员账户
   - 不能禁用自己的账户
   - 不能删除默认管理员账户

---

## 📝 代码注释说明

### 代码风格

项目代码遵循以下规范：

1. **编码格式**：UTF-8
2. **文档字符串**：每个模块、类、方法都有详细的中文文档字符串
3. **命名规范**：
   - 类名：大驼峰命名法（如 `UserService`）
   - 方法/函数：蛇形命名法（如 `get_user_by_id`）
   - 常量：全大写下划线（如 `ROLE_ADMIN`）
   - 私有方法：单下划线前缀（如 `_display_transactions`）

### 模块说明

#### config.py - 配置文件

包含所有系统常量配置，分为以下几个部分：
- 系统基础配置
- 数据库配置
- 权限配置
- 分类配置（默认分类）
- 预算配置（提醒阈值）
- 备份配置
- 统计配置
- 安全配置
- 验证配置
- 默认管理员账户

#### models.py - 数据模型

定义四个核心数据模型：
- `User` - 用户模型
- `Category` - 分类模型
- `Transaction` - 交易模型
- `Budget` - 预算模型

每个模型包含：
- 字段定义（带类型和约束）
- 关系定义（外键关联）
- 实例方法（如 `set_password`, `check_password`）
- 详细的中文注释

#### 服务层模块

每个服务模块对应一个业务领域：

| 模块 | 类名 | 职责 |
|-----|------|------|
| user_service.py | UserService | 用户管理、权限验证、登录注册 |
| category_service.py | CategoryService | 分类增删改查 |
| transaction_service.py | TransactionService | 交易记录管理、统计 |
| budget_service.py | BudgetService | 预算管理、提醒检查 |
| statistics_service.py | StatisticsService | 多维度统计分析 |
| backup_service.py | BackupService | 数据备份恢复 |
| chart_service.py | ChartService | 图表可视化 |

#### main.py - 主程序

包含：
- 辅助函数（输入处理、显示格式化）
- `BillingSystem` 类（系统主类）
- 菜单系统（欢迎菜单、主菜单、子菜单）
- 功能实现方法
- 主函数入口

### 关键代码示例

#### 用户密码加密

```python
# models.py
class User(Base):
    def set_password(self, password: str):
        """设置密码（bcrypt加密）"""
        self.password_hash = bcrypt.hashpw(
            password.encode('utf-8'),
            bcrypt.gensalt(BCRYPT_ROUNDS)
        ).decode('utf-8')
    
    def check_password(self, password: str) -> bool:
        """验证密码"""
        return bcrypt.checkpw(
            password.encode('utf-8'),
            self.password_hash.encode('utf-8')
        )
```

#### 预算提醒逻辑

```python
# budget_service.py
def check_budget_alerts(self, user_id: int, year: int, month: int) -> List[dict]:
    """检查预算提醒"""
    alerts = []
    budgets = self.get_monthly_budgets(user_id, year, month)
    
    for budget in budgets:
        usage = self.calculate_budget_usage(budget)
        percentage = usage['percentage']
        
        if percentage >= BUDGET_CRITICAL_THRESHOLD:
            alerts.append({
                'level': 'critical',
                'message': f'{category_name}分类预算已使用 {percentage:.1f}%，已超出预算！'
            })
        elif percentage >= BUDGET_WARNING_THRESHOLD:
            alerts.append({
                'level': 'warning',
                'message': f'{category_name}分类预算已使用 {percentage:.1f}%，请注意控制支出！'
            })
    
    return alerts
```

#### 趋势分析计算

```python
# statistics_service.py
def get_trend_analysis(self, user_id: int, months: int = 12) -> Optional[dict]:
    """消费趋势分析"""
    # 计算总支出和月均
    total_expense = sum(m['expense'] for m in monthly_data)
    monthly_average = total_expense / len(monthly_data) if monthly_data else 0
    
    # 计算环比增长率
    if len(monthly_data) >= 2:
        first_month = monthly_data[0]['expense']
        last_month = monthly_data[-1]['expense']
        if first_month > 0:
            trend_percentage = (last_month - first_month) / first_month * 100
        else:
            trend_percentage = 0
    
    # 峰值分析
    peak_month = max(monthly_data, key=lambda x: x['expense'])
    valley_month = min(monthly_data, key=lambda x: x['expense'])
```

---

## 🎯 适合学习的知识点

### Python 编程

- 面向对象编程（类、继承、封装）
- 装饰器模式
- 上下文管理器
- 异常处理
- 类型注解
- 文件操作

### 数据库

- SQLAlchemy ORM 2.0
- SQLite 数据库
- 数据库设计
- 索引优化
- 事务管理
- 数据迁移

### 业务逻辑

- 权限系统设计
- 预算管理逻辑
- 统计分析算法
- 数据备份恢复
- 密码安全

### 可视化

- matplotlib 图表绘制
- 中文显示配置
- 多类型图表（柱状、折线、饼图）

---

## 🚧 扩展建议

以下是可以扩展的功能方向：

1. **前端界面**：
   - Web 界面（Flask/Django）
   - 桌面 GUI（PyQt/Tkinter）
   - 移动端支持

2. **数据导入导出**：
   - Excel 导入导出
   - CSV 格式支持
   - 第三方同步（支付宝、微信账单）

3. **高级功能**：
   - 多账户管理
   - 信用卡账单管理
   - 投资理财记录
   - 财务目标追踪

4. **数据分析**：
   - AI 智能分析
   - 消费预测
   - 异常检测
   - 个性化建议

---

## 📄 许可证

本项目采用 MIT 许可证，详见 LICENSE 文件。

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

## 📧 联系方式

如有问题或建议，请通过以下方式联系：

- 项目目录：`d:\ai_code\029`
- 数据库位置：`data/billing_system.db`

---

## ⚠️ 注意事项

1. **数据安全**：
   - 数据库文件存储在本地，请定期备份
   - 密码已加密存储，但仍需妥善保管
   - 备份文件包含敏感数据，请勿随意分享

2. **图表显示**：
   - matplotlib 需要中文字体支持
   - 如遇中文乱码，请检查系统字体配置

3. **金额精度**：
   - 系统使用 DECIMAL 类型确保金额精度
   - 请勿直接使用 float 进行金额计算

4. **默认密码**：
   - 首次运行后请立即修改默认管理员密码
   - 密码最小长度为 6 个字符

---

**祝您使用愉快！💰**
