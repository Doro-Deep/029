# -*- coding: utf-8 -*-
"""
个人智能账单多维度统计分析系统 - 分类服务
负责收支分类管理、自定义标签等功能
"""

from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import or_

from models import Category, User, db_manager
from config import (
    TRANSACTION_TYPE_INCOME, TRANSACTION_TYPE_EXPENSE,
    CATEGORY_NAME_MAX_LENGTH
)


class CategoryService:
    """
    分类服务类
    提供收支分类管理、自定义标签等功能
    """
    
    def __init__(self, db_session: Optional[Session] = None):
        """
        初始化分类服务
        :param db_session: 数据库会话，如果未提供则创建新会话
        """
        self.db = db_session if db_session else db_manager.get_session()
    
    def create_category(self, user_id: int, name: str, category_type: str,
                        icon: Optional[str] = None, description: Optional[str] = None,
                        is_system: bool = False) -> Category:
        """
        创建新分类
        :param user_id: 所属用户ID
        :param name: 分类名称
        :param category_type: 分类类型（income或expense）
        :param icon: 分类图标（可选）
        :param description: 分类描述（可选）
        :param is_system: 是否为系统分类
        :return: 创建的分类对象
        """
        # 验证分类名称
        if not self._validate_category_name(name):
            raise ValueError(f"分类名称不能为空且长度不能超过{CATEGORY_NAME_MAX_LENGTH}个字符")
        
        # 验证分类类型
        if category_type not in [TRANSACTION_TYPE_INCOME, TRANSACTION_TYPE_EXPENSE]:
            raise ValueError(f"无效的分类类型: {category_type}")
        
        # 检查同名分类是否已存在（同一用户、同一类型下）
        existing = self.db.query(Category).filter(
            Category.user_id == user_id,
            Category.name == name,
            Category.type == category_type
        ).first()
        
        if existing:
            raise ValueError(f"分类 '{name}' 已存在")
        
        # 创建分类
        category = Category(
            name=name,
            type=category_type,
            icon=icon,
            description=description,
            is_system=is_system,
            user_id=user_id
        )
        
        self.db.add(category)
        self.db.commit()
        self.db.refresh(category)
        
        return category
    
    def get_category_by_id(self, category_id: int) -> Optional[Category]:
        """
        根据ID获取分类（无用户隔离，仅管理员场景使用）
        :param category_id: 分类ID
        :return: 分类对象，如果不存在则返回None
        """
        return self.db.query(Category).filter(Category.id == category_id).first()
    
    def get_user_category_by_id(self, category_id: int, user_id: int) -> Optional[Category]:
        """
        根据ID和用户ID获取分类（用户隔离，推荐使用）
        确保用户只能访问自己的分类
        :param category_id: 分类ID
        :param user_id: 用户ID
        :return: 分类对象，如果不存在或不属于该用户则返回None
        """
        return self.db.query(Category).filter(
            Category.id == category_id,
            Category.user_id == user_id
        ).first()
    
    def get_categories_by_user(self, user_id: int, category_type: Optional[str] = None) -> List[Category]:
        """
        获取用户的所有分类
        :param user_id: 用户ID
        :param category_type: 分类类型筛选（可选）
        :return: 分类列表
        """
        query = self.db.query(Category).filter(Category.user_id == user_id)
        
        if category_type:
            query = query.filter(Category.type == category_type)
        
        return query.order_by(Category.created_at).all()
    
    def get_income_categories(self, user_id: int) -> List[Category]:
        """
        获取用户的收入分类
        :param user_id: 用户ID
        :return: 收入分类列表
        """
        return self.get_categories_by_user(user_id, TRANSACTION_TYPE_INCOME)
    
    def get_expense_categories(self, user_id: int) -> List[Category]:
        """
        获取用户的支出分类
        :param user_id: 用户ID
        :return: 支出分类列表
        """
        return self.get_categories_by_user(user_id, TRANSACTION_TYPE_EXPENSE)
    
    def update_category(self, category_id: int, user_id: int, **kwargs) -> Optional[Category]:
        """
        更新分类信息（用户隔离，权限下沉到数据层）
        :param category_id: 分类ID
        :param user_id: 用户ID（用于验证所有权）
        :param kwargs: 要更新的字段（name, icon, description等）
        :return: 更新后的分类对象
        """
        # 使用用户隔离的查询方法，确保只能操作自己的分类
        category = self.get_user_category_by_id(category_id, user_id)
        if not category:
            # 分类不存在或不属于该用户
            raise PermissionError("分类不存在或无权限操作此分类")
        
        # 不允许修改系统分类
        if category.is_system:
            raise PermissionError("不能修改系统分类")
        
        # 允许更新的字段
        allowed_fields = ['name', 'icon', 'description']
        
        for key, value in kwargs.items():
            if key in allowed_fields:
                # 验证分类名称
                if key == 'name' and not self._validate_category_name(value):
                    raise ValueError(f"分类名称不能为空且长度不能超过{CATEGORY_NAME_MAX_LENGTH}个字符")
                setattr(category, key, value)
        
        self.db.commit()
        self.db.refresh(category)
        return category
    
    def delete_category(self, category_id: int, user_id: int) -> bool:
        """
        删除分类（用户隔离，权限下沉到数据层）
        :param category_id: 分类ID
        :param user_id: 用户ID（用于验证所有权）
        :return: 删除是否成功
        """
        # 使用用户隔离的查询方法，确保只能操作自己的分类
        category = self.get_user_category_by_id(category_id, user_id)
        if not category:
            # 分类不存在或不属于该用户
            raise PermissionError("分类不存在或无权限操作此分类")
        
        # 不允许删除系统分类
        if category.is_system:
            raise PermissionError("不能删除系统分类")
        
        # 检查分类下是否有交易记录
        if category.transactions:
            raise ValueError("该分类下存在交易记录，无法删除")
        
        # 检查分类下是否有预算
        if category.budgets:
            raise ValueError("该分类下存在预算设置，无法删除")
        
        self.db.delete(category)
        self.db.commit()
        return True
    
    def search_categories(self, user_id: int, keyword: str, 
                          category_type: Optional[str] = None) -> List[Category]:
        """
        搜索用户的分类
        :param user_id: 用户ID
        :param keyword: 搜索关键词
        :param category_type: 分类类型筛选（可选）
        :return: 匹配的分类列表
        """
        query = self.db.query(Category).filter(Category.user_id == user_id)
        
        # 添加类型筛选
        if category_type:
            query = query.filter(Category.type == category_type)
        
        # 添加关键词搜索
        query = query.filter(
            or_(
                Category.name.like(f'%{keyword}%'),
                Category.description.like(f'%{keyword}%')
            )
        )
        
        return query.all()
    
    def get_category_stats(self, user_id: int, category_type: str) -> dict:
        """
        获取用户分类统计信息
        :param user_id: 用户ID
        :param category_type: 分类类型
        :return: 统计信息字典
        """
        categories = self.get_categories_by_user(user_id, category_type)
        
        stats = {
            'total_count': len(categories),
            'system_count': sum(1 for c in categories if c.is_system),
            'custom_count': sum(1 for c in categories if not c.is_system),
            'categories': []
        }
        
        for category in categories:
            category_info = {
                'id': category.id,
                'name': category.name,
                'icon': category.icon,
                'type': category.type,
                'is_system': category.is_system,
                'transaction_count': len(category.transactions)
            }
            stats['categories'].append(category_info)
        
        return stats
    
    def _validate_category_name(self, name: str) -> bool:
        """
        验证分类名称
        :param name: 分类名称
        :return: 是否有效
        """
        if not name:
            return False
        name = name.strip()
        if not name:
            return False
        return len(name) <= CATEGORY_NAME_MAX_LENGTH
    
    def close(self):
        """
        关闭数据库会话
        """
        self.db.close()
