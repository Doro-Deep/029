# -*- coding: utf-8 -*-
"""
个人智能账单多维度统计分析系统 - 统计服务
负责统计分析、趋势分析等功能
"""

from datetime import datetime, timedelta
from typing import Optional, List, Dict
from sqlalchemy.orm import Session
from sqlalchemy import func, and_

from models import Transaction, Category, db_manager
from config import (
    TRANSACTION_TYPE_INCOME, TRANSACTION_TYPE_EXPENSE
)


class StatisticsService:
    """
    统计服务类
    提供统计分析、趋势分析等功能
    """
    
    def __init__(self, db_session: Optional[Session] = None):
        """
        初始化统计服务
        :param db_session: 数据库会话，如果未提供则创建新会话
        """
        self.db = db_session if db_session else db_manager.get_session()
    
    def get_monthly_stats(self, user_id: int, year: int, month: int) -> dict:
        """
        获取月度详细统计
        :param user_id: 用户ID
        :param year: 年份
        :param month: 月份
        :return: 月度统计数据
        """
        # 计算月份的开始和结束日期
        start_date = datetime(year, month, 1)
        if month == 12:
            end_date = datetime(year + 1, 1, 1)
        else:
            end_date = datetime(year, month + 1, 1)
        
        # 获取该月份的所有交易
        transactions = self.db.query(Transaction).filter(
            Transaction.user_id == user_id,
            Transaction.transaction_date >= start_date,
            Transaction.transaction_date < end_date
        ).all()
        
        # 基本统计
        total_income = 0.0
        total_expense = 0.0
        income_transactions = []
        expense_transactions = []
        
        for t in transactions:
            if t.type == TRANSACTION_TYPE_INCOME:
                total_income += t.amount
                income_transactions.append(t)
            else:
                total_expense += t.amount
                expense_transactions.append(t)
        
        # 按分类统计
        income_by_category = self._group_by_category(income_transactions)
        expense_by_category = self._group_by_category(expense_transactions)
        
        # 按日统计
        daily_stats = self._get_daily_stats(transactions, year, month)
        
        return {
            'year': year,
            'month': month,
            'total_income': total_income,
            'total_expense': total_expense,
            'net_balance': total_income - total_expense,
            'income_count': len(income_transactions),
            'expense_count': len(expense_transactions),
            'total_count': len(transactions),
            'income_by_category': income_by_category,
            'expense_by_category': expense_by_category,
            'daily_stats': daily_stats,
            'top_expense_categories': self._get_top_categories(expense_by_category, 5),
            'top_income_categories': self._get_top_categories(income_by_category, 5)
        }
    
    def get_yearly_stats(self, user_id: int, year: int) -> dict:
        """
        获取年度详细统计
        :param user_id: 用户ID
        :param year: 年份
        :return: 年度统计数据
        """
        start_date = datetime(year, 1, 1)
        end_date = datetime(year + 1, 1, 1)
        
        # 获取该年度的所有交易
        transactions = self.db.query(Transaction).filter(
            Transaction.user_id == user_id,
            Transaction.transaction_date >= start_date,
            Transaction.transaction_date < end_date
        ).all()
        
        # 基本统计
        total_income = 0.0
        total_expense = 0.0
        income_transactions = []
        expense_transactions = []
        
        for t in transactions:
            if t.type == TRANSACTION_TYPE_INCOME:
                total_income += t.amount
                income_transactions.append(t)
            else:
                total_expense += t.amount
                expense_transactions.append(t)
        
        # 按分类统计
        income_by_category = self._group_by_category(income_transactions)
        expense_by_category = self._group_by_category(expense_transactions)
        
        # 按月统计
        monthly_stats = self._get_monthly_stats(transactions, year)
        
        return {
            'year': year,
            'total_income': total_income,
            'total_expense': total_expense,
            'net_balance': total_income - total_expense,
            'income_count': len(income_transactions),
            'expense_count': len(expense_transactions),
            'total_count': len(transactions),
            'income_by_category': income_by_category,
            'expense_by_category': expense_by_category,
            'monthly_stats': monthly_stats,
            'top_expense_categories': self._get_top_categories(expense_by_category, 10),
            'top_income_categories': self._get_top_categories(income_by_category, 10),
            'avg_monthly_income': total_income / 12 if total_income > 0 else 0,
            'avg_monthly_expense': total_expense / 12 if total_expense > 0 else 0
        }
    
    def get_trend_analysis(self, user_id: int, months: int = 6) -> dict:
        """
        获取消费趋势分析
        :param user_id: 用户ID
        :param months: 分析的月数，默认6个月
        :return: 趋势分析数据
        """
        end_date = datetime.now()
        # 计算开始日期（往前推n个月）
        start_date = self._add_months(end_date, -months)
        
        # 获取这段时间的所有交易
        transactions = self.db.query(Transaction).filter(
            Transaction.user_id == user_id,
            Transaction.transaction_date >= start_date,
            Transaction.transaction_date < end_date
        ).order_by(Transaction.transaction_date).all()
        
        # 按月分组统计
        monthly_trends = {}
        current = start_date
        while current < end_date:
            month_key = current.strftime('%Y-%m')
            monthly_trends[month_key] = {
                'income': 0.0,
                'expense': 0.0,
                'count': 0
            }
            current = self._add_months(current, 1)
        
        for t in transactions:
            month_key = t.transaction_date.strftime('%Y-%m')
            if month_key in monthly_trends:
                if t.type == TRANSACTION_TYPE_INCOME:
                    monthly_trends[month_key]['income'] += t.amount
                else:
                    monthly_trends[month_key]['expense'] += t.amount
                monthly_trends[month_key]['count'] += 1
        
        # 计算趋势指标
        income_values = [data['income'] for data in monthly_trends.values()]
        expense_values = [data['expense'] for data in monthly_trends.values()]
        
        # 计算平均
        avg_income = sum(income_values) / len(income_values) if income_values else 0
        avg_expense = sum(expense_values) / len(expense_values) if expense_values else 0
        
        # 计算增长率（最近一个月对比前一个月）
        income_growth = 0.0
        expense_growth = 0.0
        
        month_keys = sorted(monthly_trends.keys())
        if len(month_keys) >= 2:
            last_month = monthly_trends[month_keys[-1]]
            prev_month = monthly_trends[month_keys[-2]]
            
            if prev_month['income'] > 0:
                income_growth = ((last_month['income'] - prev_month['income']) / prev_month['income']) * 100
            
            if prev_month['expense'] > 0:
                expense_growth = ((last_month['expense'] - prev_month['expense']) / prev_month['expense']) * 100
        
        # 找出最高和最低的月份
        max_income_month = max(monthly_trends.items(), key=lambda x: x[1]['income']) if monthly_trends else (None, None)
        max_expense_month = max(monthly_trends.items(), key=lambda x: x[1]['expense']) if monthly_trends else (None, None)
        
        return {
            'period_months': months,
            'start_date': start_date.strftime('%Y-%m-%d'),
            'end_date': end_date.strftime('%Y-%m-%d'),
            'monthly_trends': monthly_trends,
            'avg_monthly_income': round(avg_income, 2),
            'avg_monthly_expense': round(avg_expense, 2),
            'income_growth_rate': round(income_growth, 2),
            'expense_growth_rate': round(expense_growth, 2),
            'max_income_month': max_income_month[0] if max_income_month[0] else None,
            'max_expense_month': max_expense_month[0] if max_expense_month[0] else None,
            'total_income': sum(income_values),
            'total_expense': sum(expense_values)
        }
    
    def get_category_analysis(self, user_id: int, start_date: Optional[datetime] = None,
                              end_date: Optional[datetime] = None) -> dict:
        """
        获取分类分析
        :param user_id: 用户ID
        :param start_date: 开始日期（可选，默认最近30天）
        :param end_date: 结束日期（可选，默认今天）
        :return: 分类分析数据
        """
        if end_date is None:
            end_date = datetime.now()
        if start_date is None:
            start_date = end_date - timedelta(days=30)
        
        # 获取交易记录
        transactions = self.db.query(Transaction).filter(
            Transaction.user_id == user_id,
            Transaction.transaction_date >= start_date,
            Transaction.transaction_date < end_date
        ).all()
        
        # 分离收入和支出
        income_transactions = [t for t in transactions if t.type == TRANSACTION_TYPE_INCOME]
        expense_transactions = [t for t in transactions if t.type == TRANSACTION_TYPE_EXPENSE]
        
        # 按分类统计
        income_by_category = self._group_by_category(income_transactions)
        expense_by_category = self._group_by_category(expense_transactions)
        
        # 计算总收入和总支出
        total_income = sum(t.amount for t in income_transactions)
        total_expense = sum(t.amount for t in expense_transactions)
        
        # 计算各分类占比
        income_with_percentage = []
        for cat_id, data in income_by_category.items():
            if total_income > 0:
                percentage = (data['amount'] / total_income) * 100
            else:
                percentage = 0.0
            income_with_percentage.append({
                'category_id': cat_id,
                'category_name': data['name'],
                'amount': data['amount'],
                'count': data['count'],
                'percentage': round(percentage, 2)
            })
        
        expense_with_percentage = []
        for cat_id, data in expense_by_category.items():
            if total_expense > 0:
                percentage = (data['amount'] / total_expense) * 100
            else:
                percentage = 0.0
            expense_with_percentage.append({
                'category_id': cat_id,
                'category_name': data['name'],
                'amount': data['amount'],
                'count': data['count'],
                'percentage': round(percentage, 2)
            })
        
        # 按金额排序
        income_with_percentage.sort(key=lambda x: x['amount'], reverse=True)
        expense_with_percentage.sort(key=lambda x: x['amount'], reverse=True)
        
        return {
            'start_date': start_date.strftime('%Y-%m-%d'),
            'end_date': end_date.strftime('%Y-%m-%d'),
            'total_income': total_income,
            'total_expense': total_expense,
            'income_count': len(income_transactions),
            'expense_count': len(expense_transactions),
            'income_breakdown': income_with_percentage,
            'expense_breakdown': expense_with_percentage,
            'top_income_categories': income_with_percentage[:5] if income_with_percentage else [],
            'top_expense_categories': expense_with_percentage[:5] if expense_with_percentage else []
        }
    
    def _group_by_category(self, transactions: List[Transaction]) -> Dict[int, dict]:
        """
        按分类分组统计
        :param transactions: 交易列表
        :return: 分类统计字典
        """
        category_stats = {}
        
        for t in transactions:
            cat_id = t.category_id
            if cat_id not in category_stats:
                category = self.db.query(Category).filter(Category.id == cat_id).first()
                category_stats[cat_id] = {
                    'name': category.name if category else '未知',
                    'amount': 0.0,
                    'count': 0
                }
            category_stats[cat_id]['amount'] += t.amount
            category_stats[cat_id]['count'] += 1
        
        return category_stats
    
    def _get_top_categories(self, category_stats: Dict[int, dict], top_n: int) -> List[dict]:
        """
        获取排名前N的分类
        :param category_stats: 分类统计
        :param top_n: 前N名
        :return: 排名列表
        """
        sorted_categories = sorted(
            category_stats.values(),
            key=lambda x: x['amount'],
            reverse=True
        )[:top_n]
        
        return sorted_categories
    
    def _get_daily_stats(self, transactions: List[Transaction], year: int, month: int) -> Dict[int, dict]:
        """
        获取每日统计
        :param transactions: 交易列表
        :param year: 年份
        :param month: 月份
        :return: 每日统计
        """
        daily_stats = {}
        
        # 初始化该月所有天数
        import calendar
        num_days = calendar.monthrange(year, month)[1]
        for day in range(1, num_days + 1):
            daily_stats[day] = {
                'income': 0.0,
                'expense': 0.0,
                'count': 0
            }
        
        # 统计交易
        for t in transactions:
            day = t.transaction_date.day
            if day in daily_stats:
                if t.type == TRANSACTION_TYPE_INCOME:
                    daily_stats[day]['income'] += t.amount
                else:
                    daily_stats[day]['expense'] += t.amount
                daily_stats[day]['count'] += 1
        
        return daily_stats
    
    def _get_monthly_stats(self, transactions: List[Transaction], year: int) -> Dict[int, dict]:
        """
        获取月度统计（用于年度统计）
        :param transactions: 交易列表
        :param year: 年份
        :return: 月度统计
        """
        monthly_stats = {}
        
        # 初始化12个月
        for month in range(1, 13):
            monthly_stats[month] = {
                'income': 0.0,
                'expense': 0.0,
                'count': 0
            }
        
        # 统计交易
        for t in transactions:
            month = t.transaction_date.month
            if month in monthly_stats:
                if t.type == TRANSACTION_TYPE_INCOME:
                    monthly_stats[month]['income'] += t.amount
                else:
                    monthly_stats[month]['expense'] += t.amount
                monthly_stats[month]['count'] += 1
        
        return monthly_stats
    
    def _add_months(self, date: datetime, months: int) -> datetime:
        """
        添加月份到日期
        :param date: 原始日期
        :param months: 要添加的月数（可以是负数）
        :return: 新日期
        """
        # 计算新年份和月份
        new_month = date.month + months - 1
        new_year = date.year + new_month // 12
        new_month = new_month % 12 + 1
        
        # 处理日期（避免月末问题）
        import calendar
        max_day = calendar.monthrange(new_year, new_month)[1]
        new_day = min(date.day, max_day)
        
        return datetime(new_year, new_month, new_day)
    
    def close(self):
        """
        关闭数据库会话
        """
        self.db.close()
