# -*- coding: utf-8 -*-
"""
个人智能账单多维度统计分析系统 - 用户服务
负责用户管理、权限验证、登录注册等功能
"""

from datetime import datetime
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import or_

from models import User, Category, db_manager
from config import (
    ROLE_ADMIN, ROLE_USER,
    ROLE_PERMISSIONS,
    DEFAULT_ADMIN, DEFAULT_INCOME_CATEGORIES, DEFAULT_EXPENSE_CATEGORIES,
    USERNAME_MIN_LENGTH, USERNAME_MAX_LENGTH,
    PASSWORD_MIN_LENGTH,
    TRANSACTION_TYPE_INCOME, TRANSACTION_TYPE_EXPENSE
)


class UserService:
    """
    用户服务类
    提供用户管理、权限验证等核心功能
    """
    
    def __init__(self, db_session: Optional[Session] = None):
        """
        初始化用户服务
        :param db_session: 数据库会话，如果未提供则创建新会话
        """
        self.db = db_session if db_session else db_manager.get_session()
    
    def create_user(self, username: str, password: str, role: str = ROLE_USER,
                     real_name: Optional[str] = None, email: Optional[str] = None) -> User:
        """
        创建新用户
        :param username: 用户名
        :param password: 密码
        :param role: 用户角色，默认为普通用户
        :param real_name: 真实姓名（可选）
        :param email: 电子邮箱（可选）
        :return: 创建的用户对象
        """
        # 验证用户名
        if not self._validate_username(username):
            raise ValueError(f"用户名必须在{USERNAME_MIN_LENGTH}到{USERNAME_MAX_LENGTH}个字符之间")
        
        # 检查用户名是否已存在
        if self.get_user_by_username(username):
            raise ValueError(f"用户名 '{username}' 已存在")
        
        # 验证密码
        if not self._validate_password(password):
            raise ValueError(f"密码长度至少为{PASSWORD_MIN_LENGTH}个字符")
        
        # 验证角色
        if role not in [ROLE_ADMIN, ROLE_USER]:
            raise ValueError(f"无效的角色: {role}")
        
        # 创建用户
        user = User(
            username=username,
            role=role,
            real_name=real_name,
            email=email,
            is_active=True
        )
        user.set_password(password)
        
        # 保存到数据库
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        
        # 为新用户创建默认分类
        self._create_default_categories_for_user(user.id)
        
        return user
    
    def _create_default_categories_for_user(self, user_id: int):
        """
        为新用户创建默认分类
        :param user_id: 用户ID
        """
        # 创建默认收入分类
        for cat_data in DEFAULT_INCOME_CATEGORIES:
            category = Category(
                name=cat_data['name'],
                type=TRANSACTION_TYPE_INCOME,
                icon=cat_data['icon'],
                is_system=False,
                user_id=user_id
            )
            self.db.add(category)
        
        # 创建默认支出分类
        for cat_data in DEFAULT_EXPENSE_CATEGORIES:
            category = Category(
                name=cat_data['name'],
                type=TRANSACTION_TYPE_EXPENSE,
                icon=cat_data['icon'],
                is_system=False,
                user_id=user_id
            )
            self.db.add(category)
        
        self.db.commit()
    
    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """
        根据ID获取用户
        :param user_id: 用户ID
        :return: 用户对象，如果不存在则返回None
        """
        return self.db.query(User).filter(User.id == user_id).first()
    
    def get_user_by_username(self, username: str) -> Optional[User]:
        """
        根据用户名获取用户
        :param username: 用户名
        :return: 用户对象，如果不存在则返回None
        """
        return self.db.query(User).filter(User.username == username).first()
    
    def get_all_users(self, include_inactive: bool = False) -> List[User]:
        """
        获取所有用户
        :param include_inactive: 是否包含禁用用户
        :return: 用户列表
        """
        query = self.db.query(User)
        if not include_inactive:
            query = query.filter(User.is_active == True)
        return query.all()
    
    def update_user(self, user_id: int, **kwargs) -> Optional[User]:
        """
        更新用户信息
        :param user_id: 用户ID
        :param kwargs: 要更新的字段（real_name, email, is_active等）
        :return: 更新后的用户对象
        """
        user = self.get_user_by_id(user_id)
        if not user:
            return None
        
        # 检查是否是默认管理员 - 对默认管理员进行特殊保护
        is_default_admin = (user.username == DEFAULT_ADMIN['username'])
        
        # 允许更新的字段
        allowed_fields = ['real_name', 'email', 'is_active', 'role']
        
        for key, value in kwargs.items():
            if key in allowed_fields:
                # 验证角色
                if key == 'role' and value not in [ROLE_ADMIN, ROLE_USER]:
                    raise ValueError(f"无效的角色: {value}")
                
                # 默认管理员特殊保护
                if is_default_admin:
                    # 不允许修改默认管理员的角色
                    if key == 'role':
                        raise ValueError("不能修改默认管理员账户的角色")
                    # 不允许禁用默认管理员
                    if key == 'is_active' and value == False:
                        raise ValueError("不能禁用默认管理员账户")
                
                setattr(user, key, value)
        
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def change_password(self, user_id: int, old_password: str, new_password: str) -> bool:
        """
        修改用户密码
        :param user_id: 用户ID
        :param old_password: 旧密码
        :param new_password: 新密码
        :return: 修改是否成功
        """
        user = self.get_user_by_id(user_id)
        if not user:
            return False
        
        # 验证旧密码
        if not user.check_password(old_password):
            raise ValueError("旧密码错误")
        
        # 验证新密码
        if not self._validate_password(new_password):
            raise ValueError(f"密码长度至少为{PASSWORD_MIN_LENGTH}个字符")
        
        # 检查新密码不能与旧密码相同
        if user.check_password(new_password):
            raise ValueError("新密码不能与旧密码相同")
        
        user.set_password(new_password)
        self.db.commit()
        return True
    
    def delete_user(self, user_id: int) -> bool:
        """
        删除用户（软删除，实际是禁用用户）
        :param user_id: 用户ID
        :return: 删除是否成功
        """
        user = self.get_user_by_id(user_id)
        if not user:
            return False
        
        # 不允许删除默认管理员
        if user.username == DEFAULT_ADMIN['username']:
            raise ValueError("不能删除默认管理员账户")
        
        user.is_active = False
        self.db.commit()
        return True
    
    def authenticate(self, username: str, password: str) -> Optional[User]:
        """
        用户认证（登录）
        :param username: 用户名
        :param password: 密码
        :return: 认证成功返回用户对象，失败返回None
        """
        user = self.get_user_by_username(username)
        
        # 检查用户是否存在且活跃
        if not user or not user.is_active:
            return None
        
        # 验证密码
        if user.check_password(password):
            return user
        
        return None
    
    def check_permission(self, user: User, permission: str) -> bool:
        """
        检查用户是否具有指定权限
        :param user: 用户对象
        :param permission: 权限名称
        :return: 是否具有权限
        """
        if not user or not user.is_active:
            return False
        
        # 获取用户角色的权限列表
        user_permissions = ROLE_PERMISSIONS.get(user.role, [])
        
        return permission in user_permissions
    
    def search_users(self, keyword: str) -> List[User]:
        """
        搜索用户
        :param keyword: 搜索关键词
        :return: 匹配的用户列表
        """
        return self.db.query(User).filter(
            or_(
                User.username.like(f'%{keyword}%'),
                User.real_name.like(f'%{keyword}%'),
                User.email.like(f'%{keyword}%')
            )
        ).all()
    
    def _validate_username(self, username: str) -> bool:
        """
        验证用户名格式
        :param username: 用户名
        :return: 是否有效
        """
        if not username:
            return False
        username = username.strip()
        return USERNAME_MIN_LENGTH <= len(username) <= USERNAME_MAX_LENGTH
    
    def _validate_password(self, password: str) -> bool:
        """
        验证密码格式
        :param password: 密码
        :return: 是否有效
        """
        if not password:
            return False
        return len(password) >= PASSWORD_MIN_LENGTH
    
    def initialize_default_admin(self):
        """
        初始化默认管理员账户
        如果默认管理员不存在，则创建
        """
        admin = self.get_user_by_username(DEFAULT_ADMIN['username'])
        if not admin:
            # 创建默认管理员
            admin = User(
                username=DEFAULT_ADMIN['username'],
                role=ROLE_ADMIN,
                real_name='系统管理员',
                is_active=True
            )
            admin.set_password(DEFAULT_ADMIN['password'])
            self.db.add(admin)
            self.db.commit()
            self.db.refresh(admin)
            
            # 为管理员创建默认分类
            self._create_default_categories_for_user(admin.id)
            print(f"默认管理员账户已创建: 用户名={DEFAULT_ADMIN['username']}, 密码={DEFAULT_ADMIN['password']}")
        else:
            print("默认管理员账户已存在")
    
    def close(self):
        """
        关闭数据库会话
        """
        self.db.close()


# ==================== 权限装饰器 ====================

def permission_required(permission: str):
    """
    权限检查装饰器
    :param permission: 需要的权限
    """
    def decorator(func):
        def wrapper(current_user: User, *args, **kwargs):
            user_service = UserService()
            if not user_service.check_permission(current_user, permission):
                raise PermissionError(f"权限不足，需要: {permission}")
            return func(current_user, *args, **kwargs)
        return wrapper
    return decorator
