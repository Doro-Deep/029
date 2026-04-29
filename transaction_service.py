# -*- coding: utf-8 -*-
"""
个人智能账单多维度统计分析系统 - 交易服务
负责收支记录管理、账单记账等核心功能
"""

from datetime import datetime, timedelta
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func

from models import Transaction, Category, db_manager
from config import (
    TRANSACTION_TYPE_INCOME, TRANSACTION_TYPE_EXPENSE,
    MIN_AMOUNT, MAX_AMOUNT, DESCRIPTION_MAX_LENGTH
)


class TransactionService:
    """
    交易服务类
    提供收支记录管理、账单记账等核心功能
    """
    
    def __init__(self, db_session: Optional[Session] = None):
        """
        初始化交易服务
        :param db_session: 数据库会话，如果未提供则创建新会话
        """
        self.db = db_session if db_session else db_manager.get_session()
    
    def create_transaction(self, user_id: int, category_id: int, amount: float,
                           transaction_type: str, transaction_date: Optional[datetime] = None,
                           description: Optional[str] = None) -> Transaction:
        """
        创建新交易记录（记账）
        :param user_id: 所属用户ID
        :param category_id: 分类ID
        :param amount: 交易金额
        :param transaction_type: 交易类型（income或expense）
        :param transaction_date: 交易日期，默认为当前日期
        :param description: 交易描述（可选）
        :return: 创建的交易对象
        """
        # 验证金额
        if not self._validate_amount(amount):
            raise ValueError(f"金额必须在{MIN_AMOUNT}到{MAX_AMOUNT}之间")
        
        # 验证交易类型
        if transaction_type not in [TRANSACTION_TYPE_INCOME, TRANSACTION_TYPE_EXPENSE]:
            raise ValueError(f"无效的交易类型: {transaction_type}")
        
        # 验证分类是否存在且属于该用户
        category = self.db.query(Category).filter(
            Category.id == category_id,
            Category.user_id == user_id
        ).first()
        
        if not category:
            raise ValueError("分类不存在或无权限访问")
        
        # 验证分类类型是否匹配交易类型
        if category.type != transaction_type:
            raise ValueError(f"分类类型不匹配：分类是{category.type}，交易是{transaction_type}")
        
        # 验证描述长度
        if description and len(description) > DESCRIPTION_MAX_LENGTH:
            raise ValueError(f"描述长度不能超过{DESCRIPTION_MAX_LENGTH}个字符")
        
        # 设置交易日期
        if transaction_date is None:
            transaction_date = datetime.now()
        
        # 确保金额为正数（内部存储正数，根据类型区分收支）
        signed_amount = abs(amount)
        
        # 创建交易记录
        transaction = Transaction(
            amount=signed_amount,
            type=transaction_type,
            description=description,
            transaction_date=transaction_date,
            user_id=user_id,
            category_id=category_id
        )
        
        self.db.add(transaction)
        self.db.commit()
        self.db.refresh(transaction)
        
        return transaction
    
    def get_transaction_by_id(self, transaction_id: int) -> Optional[Transaction]:
        """
        根据ID获取交易记录
        :param transaction_id: 交易ID
        :return: 交易对象，如果不存在则返回None
        """
        return self.db.query(Transaction).filter(Transaction.id == transaction_id).first()
    
    def get_transactions_by_user(self, user_id: int, 
                                  start_date: Optional[datetime] = None,
                                  end_date: Optional[datetime] = None,
                                  transaction_type: Optional[str] = None,
                                  category_id: Optional[int] = None,
                                  limit: int = 100,
                                  offset: int = 0) -> List[Transaction]:
        """
        获取用户的交易记录（支持多条件筛选）
        :param user_id: 用户ID
        :param start_date: 开始日期（可选）
        :param end_date: 结束日期（可选）
        :param transaction_type: 交易类型筛选（可选）
        :param category_id: 分类ID筛选（可选）
        :param limit: 返回记录数量限制
        :param offset: 偏移量（用于分页）
        :return: 交易记录列表
        """
        query = self.db.query(Transaction).filter(Transaction.user_id == user_id)
        
        # 添加日期范围筛选
        if start_date:
            query = query.filter(Transaction.transaction_date >= start_date)
        if end_date:
            # 包含结束日期的全天
            end_date_end = end_date + timedelta(days=1)
            query = query.filter(Transaction.transaction_date < end_date_end)
        
        # 添加交易类型筛选
        if transaction_type:
            query = query.filter(Transaction.type == transaction_type)
        
        # 添加分类筛选
        if category_id:
            query = query.filter(Transaction.category_id == category_id)
        
        # 按交易日期降序排序（最新的在前）
        query = query.order_by(Transaction.transaction_date.desc(), Transaction.id.desc())
        
        # 分页
        query = query.offset(offset).limit(limit)
        
        return query.all()
    
    def get_transactions_by_month(self, user_id: int, year: int, month: int,
                                   transaction_type: Optional[str] = None) -> List[Transaction]:
        """
        获取指定月份的交易记录
        :param user_id: 用户ID
        :param year: 年份
        :param month: 月份
        :param transaction_type: 交易类型筛选（可选）
        :return: 交易记录列表
        """
        # 计算月份的开始和结束日期
        start_date = datetime(year, month, 1)
        
        # 计算下个月的第一天
        if month == 12:
            end_date = datetime(year + 1, 1, 1)
        else:
            end_date = datetime(year, month + 1, 1)
        
        # 使用结束日期的前一天作为end_date
        end_date = end_date - timedelta(days=1)
        
        return self.get_transactions_by_user(
            user_id=user_id,
            start_date=start_date,
            end_date=end_date,
            transaction_type=transaction_type,
            limit=1000
        )
    
    def get_transactions_by_year(self, user_id: int, year: int,
                                  transaction_type: Optional[str] = None) -> List[Transaction]:
        """
        获取指定年份的交易记录
        :param user_id: 用户ID
        :param year: 年份
        :param transaction_type: 交易类型筛选（可选）
        :return: 交易记录列表
        """
        start_date = datetime(year, 1, 1)
        end_date = datetime(year, 12, 31)
        
        return self.get_transactions_by_user(
            user_id=user_id,
            start_date=start_date,
            end_date=end_date,
            transaction_type=transaction_type,
            limit=10000
        )
    
    def update_transaction(self, transaction_id: int, user_id: int, **kwargs) -> Optional[Transaction]:
        """
        更新交易记录
        :param transaction_id: 交易ID
        :param user_id: 用户ID（用于验证所有权）
        :param kwargs: 要更新的字段（amount, type, category_id, transaction_date, description等）
        :return: 更新后的交易对象
        """
        transaction = self.get_transaction_by_id(transaction_id)
        if not transaction:
            return None
        
        # 验证所有权
        if transaction.user_id != user_id:
            raise PermissionError("无权限修改此交易记录")
        
        # 允许更新的字段
        allowed_fields = ['amount', 'type', 'category_id', 'transaction_date', 'description']
        
        # 验证分类ID（如果有更新）
        if 'category_id' in kwargs:
            category = self.db.query(Category).filter(
                Category.id == kwargs['category_id'],
                Category.user_id == user_id
            ).first()
            if not category:
                raise ValueError("分类不存在或无权限访问")
        
        # 验证金额（如果有更新）
        if 'amount' in kwargs:
            if not self._validate_amount(kwargs['amount']):
                raise ValueError(f"金额必须在{MIN_AMOUNT}到{MAX_AMOUNT}之间")
            kwargs['amount'] = abs(kwargs['amount'])
        
        # 验证描述长度
        if 'description' in kwargs and kwargs['description']:
            if len(kwargs['description']) > DESCRIPTION_MAX_LENGTH:
                raise ValueError(f"描述长度不能超过{DESCRIPTION_MAX_LENGTH}个字符")
        
        for key, value in kwargs.items():
            if key in allowed_fields:
                setattr(transaction, key, value)
        
        self.db.commit()
        self.db.refresh(transaction)
        return transaction
    
    def delete_transaction(self, transaction_id: int, user_id: int) -> bool:
        """
        删除交易记录
        :param transaction_id: 交易ID
        :param user_id: 用户ID（用于验证所有权）
        :return: 删除是否成功
        """
        transaction = self.get_transaction_by_id(transaction_id)
        if not transaction:
            return False
        
        # 验证所有权
        if transaction.user_id != user_id:
            raise PermissionError("无权限删除此交易记录")
        
        self.db.delete(transaction)
        self.db.commit()
        return True
    
    def search_transactions(self, user_id: int, keyword: str,
                            start_date: Optional[datetime] = None,
                            end_date: Optional[datetime] = None,
                            transaction_type: Optional[str] = None,
                            category_id: Optional[int] = None,
                            min_amount: Optional[float] = None,
                            max_amount: Optional[float] = None) -> List[Transaction]:
        """
        高级搜索交易记录
        :param user_id: 用户ID
        :param keyword: 搜索关键词（搜索描述）
        :param start_date: 开始日期（可选）
        :param end_date: 结束日期（可选）
        :param transaction_type: 交易类型筛选（可选）
        :param category_id: 分类ID筛选（可选）
        :param min_amount: 最小金额（可选）
        :param max_amount: 最大金额（可选）
        :return: 匹配的交易记录列表
        """
        query = self.db.query(Transaction).filter(Transaction.user_id == user_id)
        
        # 关键词搜索（描述）
        if keyword:
            query = query.filter(Transaction.description.like(f'%{keyword}%'))
        
        # 日期范围
        if start_date:
            query = query.filter(Transaction.transaction_date >= start_date)
        if end_date:
            end_date_end = end_date + timedelta(days=1)
            query = query.filter(Transaction.transaction_date < end_date_end)
        
        # 交易类型
        if transaction_type:
            query = query.filter(Transaction.type == transaction_type)
        
        # 分类
        if category_id:
            query = query.filter(Transaction.category_id == category_id)
        
        # 金额范围
        if min_amount is not None:
            query = query.filter(Transaction.amount >= min_amount)
        if max_amount is not None:
            query = query.filter(Transaction.amount <= max_amount)
        
        # 排序
        query = query.order_by(Transaction.transaction_date.desc(), Transaction.id.desc())
        
        return query.all()
    
    def get_monthly_summary(self, user_id: int, year: int, month: int) -> dict:
        """
        获取月度统计摘要
        :param user_id: 用户ID
        :param year: 年份
        :param month: 月份
        :return: 统计摘要字典
        """
        transactions = self.get_transactions_by_month(user_id, year, month)
        
        total_income = 0.0
        total_expense = 0.0
        income_count = 0
        expense_count = 0
        
        for t in transactions:
            if t.type == TRANSACTION_TYPE_INCOME:
                total_income += t.amount
                income_count += 1
            else:
                total_expense += t.amount
                expense_count += 1
        
        return {
            'year': year,
            'month': month,
            'total_income': total_income,
            'total_expense': total_expense,
            'net_balance': total_income - total_expense,
            'income_count': income_count,
            'expense_count': expense_count,
            'total_count': len(transactions)
        }
    
    def get_yearly_summary(self, user_id: int, year: int) -> dict:
        """
        获取年度统计摘要
        :param user_id: 用户ID
        :param year: 年份
        :return: 统计摘要字典
        """
        transactions = self.get_transactions_by_year(user_id, year)
        
        total_income = 0.0
        total_expense = 0.0
        income_count = 0
        expense_count = 0
        
        # 按月份统计
        monthly_stats = {}
        for month in range(1, 13):
            monthly_stats[month] = {'income': 0.0, 'expense': 0.0, 'count': 0}
        
        for t in transactions:
            month = t.transaction_date.month
            if t.type == TRANSACTION_TYPE_INCOME:
                total_income += t.amount
                income_count += 1
                monthly_stats[month]['income'] += t.amount
            else:
                total_expense += t.amount
                expense_count += 1
                monthly_stats[month]['expense'] += t.amount
            monthly_stats[month]['count'] += 1
        
        return {
            'year': year,
            'total_income': total_income,
            'total_expense': total_expense,
            'net_balance': total_income - total_expense,
            'income_count': income_count,
            'expense_count': expense_count,
            'total_count': len(transactions),
            'monthly_stats': monthly_stats
        }
    
    def _validate_amount(self, amount: float) -> bool:
        """
        验证金额
        :param amount: 金额
        :return: 是否有效
        """
        if amount is None:
            return False
        return MIN_AMOUNT <= abs(amount) <= MAX_AMOUNT
    
    def close(self):
        """
        关闭数据库会话
        """
        self.db.close()
