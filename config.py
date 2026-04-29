# -*- coding: utf-8 -*-
"""
个人智能账单多维度统计分析系统 - 配置文件
包含系统常量、数据库配置、权限配置等
"""

import os
from datetime import datetime

# ==================== 系统基础配置 ====================
# 项目根目录
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 数据存储目录
DATA_DIR = os.path.join(BASE_DIR, 'data')

# 备份目录
BACKUP_DIR = os.path.join(BASE_DIR, 'backups')

# 日志目录
LOG_DIR = os.path.join(BASE_DIR, 'logs')

# 创建必要的目录
for directory in [DATA_DIR, BACKUP_DIR, LOG_DIR]:
    if not os.path.exists(directory):
        os.makedirs(directory)

# ==================== 数据库配置 ====================
# SQLite数据库路径
DATABASE_URL = f'sqlite:///{os.path.join(DATA_DIR, "billing_system.db")}'

# 数据库连接池配置
DB_POOL_SIZE = 5
DB_MAX_OVERFLOW = 10

# ==================== 权限配置 ====================
# 用户角色定义
ROLE_ADMIN = 'admin'        # 管理员角色
ROLE_USER = 'user'          # 普通用户角色

# 角色权限映射
ROLE_PERMISSIONS = {
    ROLE_ADMIN: [
        'view_all_users',      # 查看所有用户
        'manage_users',         # 管理用户
        'view_all_transactions', # 查看所有账单
        'manage_system_settings', # 管理系统设置
        'backup_restore',       # 数据备份恢复
        'manage_categories',    # 管理分类
        'view_statistics',      # 查看统计
        'manage_budgets',       # 管理预算
        'search_transactions',  # 检索账单
    ],
    ROLE_USER: [
        'view_own_transactions', # 查看自己的账单
        'manage_own_transactions', # 管理自己的账单
        'view_own_statistics',   # 查看自己的统计
        'manage_own_budgets',    # 管理自己的预算
        'manage_own_categories',  # 管理自己的分类
        'search_own_transactions', # 检索自己的账单
    ]
}

# ==================== 分类配置 ====================
# 默认收入分类
DEFAULT_INCOME_CATEGORIES = [
    {'name': '工资', 'icon': '💼', 'is_system': True},
    {'name': '奖金', 'icon': '🎁', 'is_system': True},
    {'name': '投资收益', 'icon': '📈', 'is_system': True},
    {'name': '兼职收入', 'icon': '💻', 'is_system': True},
    {'name': '其他收入', 'icon': '💵', 'is_system': True},
]

# 默认支出分类
DEFAULT_EXPENSE_CATEGORIES = [
    {'name': '餐饮', 'icon': '🍽️', 'is_system': True},
    {'name': '交通', 'icon': '🚗', 'is_system': True},
    {'name': '购物', 'icon': '🛒', 'is_system': True},
    {'name': '娱乐', 'icon': '🎮', 'is_system': True},
    {'name': '医疗', 'icon': '🏥', 'is_system': True},
    {'name': '教育', 'icon': '📚', 'is_system': True},
    {'name': '住房', 'icon': '🏠', 'is_system': True},
    {'name': '水电', 'icon': '💡', 'is_system': True},
    {'name': '通讯', 'icon': '📱', 'is_system': True},
    {'name': '其他支出', 'icon': '💰', 'is_system': True},
]

# 交易类型
TRANSACTION_TYPE_INCOME = 'income'    # 收入
TRANSACTION_TYPE_EXPENSE = 'expense'  # 支出

# ==================== 预算配置 ====================
# 默认预算提醒阈值（百分比）
BUDGET_WARNING_THRESHOLD = 80  # 当预算使用超过80%时提醒
BUDGET_CRITICAL_THRESHOLD = 100  # 当预算使用超过100%时严重提醒

# ==================== 备份配置 ====================
# 自动备份间隔（天）
AUTO_BACKUP_INTERVAL = 7

# 备份文件前缀
BACKUP_PREFIX = 'billing_backup'

# 备份文件格式
BACKUP_FORMAT = 'json'

# ==================== 统计配置 ====================
# 统计图表配置
CHART_CONFIG = {
    'figure_size': (12, 8),
    'dpi': 100,
    'colors': ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8', 
               '#F7DC6F', '#BB8FCE', '#85C1E9', '#F8C471', '#82E0AA'],
}

# ==================== 日期格式配置 ====================
DATE_FORMAT = '%Y-%m-%d'
DATETIME_FORMAT = '%Y-%m-%d %H:%M:%S'

# ==================== 安全配置 ====================
# 密码哈希轮数
BCRYPT_ROUNDS = 12

# 会话超时时间（分钟）
SESSION_TIMEOUT = 30

# ==================== 日志配置 ====================
LOG_LEVEL = 'INFO'
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_FILE = os.path.join(LOG_DIR, 'billing_system.log')

# ==================== 验证配置 ====================
# 用户名最小长度
USERNAME_MIN_LENGTH = 3
# 用户名最大长度
USERNAME_MAX_LENGTH = 20

# 密码最小长度
PASSWORD_MIN_LENGTH = 6

# 金额范围
MIN_AMOUNT = 0.01
MAX_AMOUNT = 1000000000.00  # 10亿

# 描述最大长度
DESCRIPTION_MAX_LENGTH = 200

# 分类名称最大长度
CATEGORY_NAME_MAX_LENGTH = 20

# ==================== 默认管理员账户 ====================
DEFAULT_ADMIN = {
    'username': 'admin',
    'password': 'admin123',
    'role': ROLE_ADMIN,
}
