# -*- coding: utf-8 -*-
"""
个人智能账单多维度统计分析系统 - 数据库模型
定义用户、分类、交易、预算等核心数据模型
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean, Text
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import bcrypt

from config import (
    DATABASE_URL, DB_POOL_SIZE, DB_MAX_OVERFLOW,
    ROLE_ADMIN, ROLE_USER,
    TRANSACTION_TYPE_INCOME, TRANSACTION_TYPE_EXPENSE
)

# 创建基类
Base = declarative_base()


class User(Base):
    """
    用户模型
    存储系统用户信息，支持管理员和普通用户两种角色
    """
    __tablename__ = 'users'
    
    # 用户ID，主键
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # 用户名，唯一，用于登录
    username = Column(String(20), unique=True, nullable=False, index=True)
    
    # 密码哈希值，存储加密后的密码
    password_hash = Column(String(128), nullable=False)
    
    # 用户角色：admin（管理员）或 user（普通用户）
    role = Column(String(20), default=ROLE_USER, nullable=False)
    
    # 用户真实姓名（可选）
    real_name = Column(String(50), nullable=True)
    
    # 电子邮箱（可选）
    email = Column(String(100), nullable=True)
    
    # 用户状态：True表示活跃，False表示禁用
    is_active = Column(Boolean, default=True, nullable=False)
    
    # 创建时间
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    
    # 最后更新时间
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)
    
    # 关系：一个用户可以有多个分类
    categories = relationship('Category', back_populates='user', 
                              cascade='all, delete-orphan')
    
    # 关系：一个用户可以有多个交易记录
    transactions = relationship('Transaction', back_populates='user',
                                cascade='all, delete-orphan')
    
    # 关系：一个用户可以有多个预算
    budgets = relationship('Budget', back_populates='user',
                          cascade='all, delete-orphan')
    
    def set_password(self, password):
        """
        设置用户密码，使用bcrypt加密
        :param password: 明文密码
        """
        # 生成盐值并哈希密码
        password_bytes = password.encode('utf-8')
        salt = bcrypt.gensalt()
        self.password_hash = bcrypt.hashpw(password_bytes, salt).decode('utf-8')
    
    def check_password(self, password):
        """
        验证用户密码
        :param password: 明文密码
        :return: 验证结果，True表示验证通过，False表示验证失败
        """
        password_bytes = password.encode('utf-8')
        hash_bytes = self.password_hash.encode('utf-8')
        return bcrypt.checkpw(password_bytes, hash_bytes)
    
    def is_admin(self):
        """
        检查用户是否是管理员
        :return: True表示管理员，False表示普通用户
        """
        return self.role == ROLE_ADMIN
    
    def __repr__(self):
        """
        字符串表示
        """
        return f"<User(id={self.id}, username='{self.username}', role='{self.role}')>"


class Category(Base):
    """
    分类模型
    用于收支分类，支持系统分类和用户自定义分类
    """
    __tablename__ = 'categories'
    
    # 分类ID，主键
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # 分类名称
    name = Column(String(20), nullable=False)
    
    # 分类类型：income（收入）或 expense（支出）
    type = Column(String(20), nullable=False)
    
    # 分类图标（可选，用于UI展示）
    icon = Column(String(10), nullable=True)
    
    # 是否为系统分类：True表示系统分类，False表示用户自定义分类
    is_system = Column(Boolean, default=False, nullable=False)
    
    # 所属用户ID，外键
    # 系统分类的user_id为NULL，适用于所有用户
    user_id = Column(Integer, ForeignKey('users.id'), nullable=True)
    
    # 分类描述（可选）
    description = Column(Text, nullable=True)
    
    # 创建时间
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    
    # 关系：多个分类属于一个用户
    user = relationship('User', back_populates='categories')
    
    # 关系：一个分类可以有多个交易记录
    transactions = relationship('Transaction', back_populates='category',
                                cascade='all, delete-orphan')
    
    # 关系：一个分类可以有多个预算
    budgets = relationship('Budget', back_populates='category',
                          cascade='all, delete-orphan')
    
    def __repr__(self):
        """
        字符串表示
        """
        return f"<Category(id={self.id}, name='{self.name}', type='{self.type}')>"


class Transaction(Base):
    """
    交易记录模型
    存储每一笔收入或支出的详细信息
    """
    __tablename__ = 'transactions'
    
    # 交易ID，主键
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # 交易金额，正数表示收入，负数表示支出
    # 注意：为了便于统计，建议存储时根据type自动处理符号
    amount = Column(Float, nullable=False)
    
    # 交易类型：income（收入）或 expense（支出）
    type = Column(String(20), nullable=False)
    
    # 交易描述（可选）
    description = Column(Text, nullable=True)
    
    # 交易日期
    transaction_date = Column(DateTime, nullable=False, index=True)
    
    # 所属用户ID，外键
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    
    # 所属分类ID，外键
    category_id = Column(Integer, ForeignKey('categories.id'), nullable=False)
    
    # 创建时间
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    
    # 最后更新时间
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)
    
    # 关系：多个交易记录属于一个用户
    user = relationship('User', back_populates='transactions')
    
    # 关系：多个交易记录属于一个分类
    category = relationship('Category', back_populates='transactions')
    
    def get_signed_amount(self):
        """
        获取带符号的金额
        :return: 收入返回正数，支出返回负数
        """
        if self.type == TRANSACTION_TYPE_INCOME:
            return abs(self.amount)
        else:
            return -abs(self.amount)
    
    def __repr__(self):
        """
        字符串表示
        """
        return f"<Transaction(id={self.id}, amount={self.amount}, type='{self.type}', date={self.transaction_date})>"


class Budget(Base):
    """
    预算模型
    用于设置月度或年度预算管理，支持预算超额提醒
    """
    __tablename__ = 'budgets'
    
    # 预算ID，主键
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # 预算金额
    amount = Column(Float, nullable=False)
    
    # 预算年份
    year = Column(Integer, nullable=False, index=True)
    
    # 预算月份，NULL表示年度预算
    month = Column(Integer, nullable=True, index=True)
    
    # 所属用户ID，外键
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    
    # 所属分类ID，外键
    # NULL表示总预算，不为NULL表示特定分类的预算
    category_id = Column(Integer, ForeignKey('categories.id'), nullable=True)
    
    # 创建时间
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    
    # 最后更新时间
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)
    
    # 关系：多个预算属于一个用户
    user = relationship('User', back_populates='budgets')
    
    # 关系：多个预算属于一个分类
    category = relationship('Category', back_populates='budgets')
    
    def is_monthly(self):
        """
        检查是否为月度预算
        :return: True表示月度预算，False表示年度预算
        """
        return self.month is not None
    
    def is_yearly(self):
        """
        检查是否为年度预算
        :return: True表示年度预算，False表示月度预算
        """
        return self.month is None
    
    def __repr__(self):
        """
        字符串表示
        """
        if self.is_monthly():
            return f"<Budget(id={self.id}, amount={self.amount}, year={self.year}, month={self.month})>"
        else:
            return f"<Budget(id={self.id}, amount={self.amount}, year={self.year})>"


# ==================== 数据库连接管理 ====================

class DatabaseManager:
    """
    数据库管理器
    负责数据库连接、会话管理和初始化
    """
    
    def __init__(self, database_url=DATABASE_URL):
        """
        初始化数据库管理器
        :param database_url: 数据库连接URL
        """
        self.database_url = database_url
        self.engine = None
        self.SessionLocal = None
    
    def initialize(self):
        """
        初始化数据库连接和表
        """
        # 创建数据库引擎
        self.engine = create_engine(
            self.database_url,
            connect_args={'check_same_thread': False},
            pool_size=DB_POOL_SIZE,
            max_overflow=DB_MAX_OVERFLOW,
            echo=False  # 设置为True可以查看SQL语句
        )
        
        # 创建会话工厂
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine
        )
        
        # 创建所有表
        Base.metadata.create_all(bind=self.engine)
        
        return self
    
    def get_session(self):
        """
        获取数据库会话
        :return: 数据库会话对象
        """
        if self.SessionLocal is None:
            raise RuntimeError("数据库管理器未初始化，请先调用initialize()方法")
        return self.SessionLocal()
    
    def close(self):
        """
        关闭数据库连接
        """
        if self.engine:
            self.engine.dispose()


# 创建全局数据库管理器实例
db_manager = DatabaseManager()


def get_db():
    """
    获取数据库会话的便捷函数
    用于依赖注入或上下文管理
    :return: 数据库会话对象
    """
    db = db_manager.get_session()
    try:
        yield db
    finally:
        db.close()
