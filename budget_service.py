# -*- coding: utf-8 -*-
"""
个人智能账单多维度统计分析系统 - 预算服务
负责预算管理、超额提醒等功能
"""

from datetime import datetime
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import and_

from models import Budget, Transaction, Category, db_manager
from config import (
    TRANSACTION_TYPE_EXPENSE,
    MIN_AMOUNT, MAX_AMOUNT,
    BUDGET_WARNING_THRESHOLD, BUDGET_CRITICAL_THRESHOLD
)


class BudgetService:
    """
    预算服务类
    提供预算设置、超额提醒等功能
    """
    
    def __init__(self, db_session: Optional[Session] = None):
        """
        初始化预算服务
        :param db_session: 数据库会话，如果未提供则创建新会话
        """
        self.db = db_session if db_session else db_manager.get_session()
    
    def create_budget(self, user_id: int, amount: float, year: int,
                      month: Optional[int] = None, category_id: Optional[int] = None) -> Budget:
        """
        创建新预算
        :param user_id: 所属用户ID
        :param amount: 预算金额
        :param year: 预算年份
        :param month: 预算月份（可选，不指定则为年度预算）
        :param category_id: 分类ID（可选，不指定则为总预算）
        :return: 创建的预算对象
        """
        # 验证金额
        if not self._validate_amount(amount):
            raise ValueError(f"预算金额必须在{MIN_AMOUNT}到{MAX_AMOUNT}之间")
        
        # 验证年份
        current_year = datetime.now().year
        if year < 2000 or year > current_year + 10:
            raise ValueError(f"年份必须在2000到{current_year + 10}之间")
        
        # 验证月份
        if month is not None and (month < 1 or month > 12):
            raise ValueError("月份必须在1到12之间")
        
        # 验证分类（如果指定）
        if category_id is not None:
            category = self.db.query(Category).filter(
                Category.id == category_id,
                Category.user_id == user_id
            ).first()
            
            if not category:
                raise ValueError("分类不存在或无权限访问")
            
            # 预算只适用于支出分类
            if category.type != TRANSACTION_TYPE_EXPENSE:
                raise ValueError("预算只能设置在支出分类上")
        
        # 检查是否已存在相同配置的预算
        existing_budget = self._find_existing_budget(user_id, year, month, category_id)
        if existing_budget:
            raise ValueError("相同配置的预算已存在，可以选择更新现有预算")
        
        # 创建预算
        budget = Budget(
            amount=amount,
            year=year,
            month=month,
            user_id=user_id,
            category_id=category_id
        )
        
        self.db.add(budget)
        self.db.commit()
        self.db.refresh(budget)
        
        return budget
    
    def _find_existing_budget(self, user_id: int, year: int,
                               month: Optional[int] = None,
                               category_id: Optional[int] = None) -> Optional[Budget]:
        """
        查找是否已存在相同配置的预算
        :param user_id: 用户ID
        :param year: 年份
        :param month: 月份
        :param category_id: 分类ID
        :return: 找到的预算对象，不存在则返回None
        """
        query = self.db.query(Budget).filter(
            Budget.user_id == user_id,
            Budget.year == year
        )
        
        # 处理月份
        if month is None:
            query = query.filter(Budget.month.is_(None))
        else:
            query = query.filter(Budget.month == month)
        
        # 处理分类
        if category_id is None:
            query = query.filter(Budget.category_id.is_(None))
        else:
            query = query.filter(Budget.category_id == category_id)
        
        return query.first()
    
    def get_budget_by_id(self, budget_id: int) -> Optional[Budget]:
        """
        根据ID获取预算
        :param budget_id: 预算ID
        :return: 预算对象，如果不存在则返回None
        """
        return self.db.query(Budget).filter(Budget.id == budget_id).first()
    
    def get_budgets_by_user(self, user_id: int, year: Optional[int] = None,
                             month: Optional[int] = None) -> List[Budget]:
        """
        获取用户的预算列表
        :param user_id: 用户ID
        :param year: 年份筛选（可选）
        :param month: 月份筛选（可选）
        :return: 预算列表
        """
        query = self.db.query(Budget).filter(Budget.user_id == user_id)
        
        if year:
            query = query.filter(Budget.year == year)
        if month is not None:
            query = query.filter(Budget.month == month)
        
        return query.order_by(Budget.year.desc(), Budget.month.desc()).all()
    
    def get_monthly_budgets(self, user_id: int, year: int, month: int) -> List[Budget]:
        """
        获取指定月份的所有预算（包括分类预算和总预算）
        :param user_id: 用户ID
        :param year: 年份
        :param month: 月份
        :return: 预算列表
        """
        return self.get_budgets_by_user(user_id, year, month)
    
    def get_total_monthly_budget(self, user_id: int, year: int, month: int) -> Optional[Budget]:
        """
        获取月度总预算（不针对特定分类）
        :param user_id: 用户ID
        :param year: 年份
        :param month: 月份
        :return: 总预算对象，不存在则返回None
        """
        return self.db.query(Budget).filter(
            Budget.user_id == user_id,
            Budget.year == year,
            Budget.month == month,
            Budget.category_id.is_(None)
        ).first()
    
    def update_budget(self, budget_id: int, user_id: int, **kwargs) -> Optional[Budget]:
        """
        更新预算
        :param budget_id: 预算ID
        :param user_id: 用户ID（用于验证所有权）
        :param kwargs: 要更新的字段（amount等）
        :return: 更新后的预算对象
        """
        budget = self.get_budget_by_id(budget_id)
        if not budget:
            return None
        
        # 验证所有权
        if budget.user_id != user_id:
            raise PermissionError("无权限修改此预算")
        
        # 允许更新的字段
        allowed_fields = ['amount']
        
        # 验证金额
        if 'amount' in kwargs:
            if not self._validate_amount(kwargs['amount']):
                raise ValueError(f"预算金额必须在{MIN_AMOUNT}到{MAX_AMOUNT}之间")
        
        for key, value in kwargs.items():
            if key in allowed_fields:
                setattr(budget, key, value)
        
        self.db.commit()
        self.db.refresh(budget)
        return budget
    
    def delete_budget(self, budget_id: int, user_id: int) -> bool:
        """
        删除预算
        :param budget_id: 预算ID
        :param user_id: 用户ID（用于验证所有权）
        :return: 删除是否成功
        """
        budget = self.get_budget_by_id(budget_id)
        if not budget:
            return False
        
        # 验证所有权
        if budget.user_id != user_id:
            raise PermissionError("无权限删除此预算")
        
        self.db.delete(budget)
        self.db.commit()
        return True
    
    def calculate_budget_usage(self, budget: Budget) -> dict:
        """
        计算预算使用情况
        :param budget: 预算对象
        :return: 预算使用情况字典
        """
        from datetime import timedelta
        
        # 确定日期范围
        if budget.is_monthly():
            # 月度预算
            start_date = datetime(budget.year, budget.month, 1)
            if budget.month == 12:
                end_date = datetime(budget.year + 1, 1, 1)
            else:
                end_date = datetime(budget.year, budget.month + 1, 1)
        else:
            # 年度预算
            start_date = datetime(budget.year, 1, 1)
            end_date = datetime(budget.year + 1, 1, 1)
        
        # 构建查询条件
        query = self.db.query(Transaction).filter(
            Transaction.user_id == budget.user_id,
            Transaction.type == TRANSACTION_TYPE_EXPENSE,
            Transaction.transaction_date >= start_date,
            Transaction.transaction_date < end_date
        )
        
        # 如果是分类预算，添加分类筛选
        if budget.category_id:
            query = query.filter(Transaction.category_id == budget.category_id)
        
        # 计算总支出
        transactions = query.all()
        total_spent = sum(t.amount for t in transactions)
        
        # 计算使用百分比
        usage_percent = (total_spent / budget.amount * 100) if budget.amount > 0 else 0
        
        # 计算剩余预算
        remaining = budget.amount - total_spent
        
        # 确定预算状态
        if usage_percent >= BUDGET_CRITICAL_THRESHOLD:
            status = 'critical'
        elif usage_percent >= BUDGET_WARNING_THRESHOLD:
            status = 'warning'
        else:
            status = 'normal'
        
        # 获取分类信息（如果是分类预算）
        category_name = None
        if budget.category_id:
            category = self.db.query(Category).filter(Category.id == budget.category_id).first()
            if category:
                category_name = category.name
        
        return {
            'budget_id': budget.id,
            'year': budget.year,
            'month': budget.month,
            'is_monthly': budget.is_monthly(),
            'category_id': budget.category_id,
            'category_name': category_name,
            'budget_amount': budget.amount,
            'total_spent': total_spent,
            'remaining': remaining,
            'usage_percent': round(usage_percent, 2),
            'status': status,
            'transaction_count': len(transactions)
        }
    
    def check_budget_alerts(self, user_id: int, year: int, month: int) -> List[dict]:
        """
        检查预算超额提醒
        :param user_id: 用户ID
        :param year: 年份
        :param month: 月份
        :return: 警告列表
        """
        alerts = []
        
        # 获取该月份的所有预算
        budgets = self.get_monthly_budgets(user_id, year, month)
        
        for budget in budgets:
            usage = self.calculate_budget_usage(budget)
            
            if usage['status'] in ['warning', 'critical']:
                alert = {
                    'budget_id': budget.id,
                    'type': 'total' if budget.category_id is None else 'category',
                    'category_name': usage.get('category_name'),
                    'budget_amount': usage['budget_amount'],
                    'total_spent': usage['total_spent'],
                    'usage_percent': usage['usage_percent'],
                    'status': usage['status'],
                    'message': self._generate_alert_message(usage)
                }
                alerts.append(alert)
        
        return alerts
    
    def _generate_alert_message(self, usage: dict) -> str:
        """
        生成提醒消息
        :param usage: 预算使用情况
        :return: 提醒消息
        """
        category_part = f"[{usage['category_name']}]" if usage['category_name'] else "[总预算]"
        
        if usage['status'] == 'critical':
            return (f"⚠️ {category_part} 预算严重超额！已使用 {usage['usage_percent']}%，"
                   f"预算金额: ¥{usage['budget_amount']:.2f}，已支出: ¥{usage['total_spent']:.2f}，"
                   f"超额: ¥{abs(usage['remaining']):.2f}")
        else:
            return (f"⚠️ {category_part} 预算即将用尽！已使用 {usage['usage_percent']}%，"
                   f"预算金额: ¥{usage['budget_amount']:.2f}，已支出: ¥{usage['total_spent']:.2f}，"
                   f"剩余: ¥{usage['remaining']:.2f}")
    
    def _validate_amount(self, amount: float) -> bool:
        """
        验证金额
        :param amount: 金额
        :return: 是否有效
        """
        if amount is None:
            return False
        return MIN_AMOUNT <= amount <= MAX_AMOUNT
    
    def close(self):
        """
        关闭数据库会话
        """
        self.db.close()
