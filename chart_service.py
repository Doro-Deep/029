# -*- coding: utf-8 -*-
"""
个人智能账单多维度统计分析系统 - 图表服务
负责图表生成、数据可视化等功能
"""

import os
from datetime import datetime
from typing import Optional, List, Dict
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端

from config import (
    CHART_CONFIG,
    TRANSACTION_TYPE_INCOME, TRANSACTION_TYPE_EXPENSE,
    BACKUP_DIR
)


class ChartService:
    """
    图表服务类
    提供数据可视化、图表生成等功能
    """
    
    def __init__(self, output_dir: Optional[str] = None):
        """
        初始化图表服务
        :param output_dir: 图表输出目录
        """
        self.output_dir = output_dir if output_dir else BACKUP_DIR
        
        # 确保输出目录存在
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
        
        # 设置matplotlib中文字体
        self._setup_chinese_font()
        
        # 图表配置
        self.figsize = CHART_CONFIG['figure_size']
        self.dpi = CHART_CONFIG['dpi']
        self.colors = CHART_CONFIG['colors']
    
    def _setup_chinese_font(self):
        """
        设置中文字体支持
        """
        try:
            # Windows系统常用中文字体
            plt.rcParams['font.sans-serif'] = [
                'SimHei',           # 黑体
                'Microsoft YaHei',  # 微软雅黑
                'SimSun',           # 宋体
                'KaiTi',            # 楷体
                'FangSong'          # 仿宋
            ]
            # 解决负号显示问题
            plt.rcParams['axes.unicode_minus'] = False
        except Exception as e:
            print(f"设置中文字体时警告: {e}")
    
    def create_pie_chart(self, data: Dict[str, float], 
                         title: str = "",
                         filename: Optional[str] = None) -> str:
        """
        创建饼图（用于分类占比分析）
        :param data: 数据字典 {标签: 数值}
        :param title: 图表标题
        :param filename: 输出文件名（可选）
        :return: 生成的图表文件路径
        """
        if not data:
            raise ValueError("数据不能为空")
        
        # 准备数据
        labels = list(data.keys())
        values = list(data.values())
        
        # 创建图表
        fig, ax = plt.subplots(figsize=self.figsize, dpi=self.dpi)
        
        # 生成颜色
        colors = self.colors[:len(labels)]
        
        # 绘制饼图
        wedges, texts, autotexts = ax.pie(
            values,
            labels=labels,
            colors=colors,
            autopct='%1.1f%%',
            startangle=90,
            shadow=True,
            explode=[0.05] * len(labels)  # 稍微分离每个扇区
        )
        
        # 设置标题
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        
        # 设置图例
        ax.legend(wedges, labels,
                  title="分类",
                  loc="center left",
                  bbox_to_anchor=(1, 0, 0.5, 1))
        
        # 保证饼图是圆形
        ax.axis('equal')
        
        # 调整布局
        plt.tight_layout()
        
        # 保存图表
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"pie_chart_{timestamp}.png"
        
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=self.dpi, bbox_inches='tight')
        plt.close()
        
        return filepath
    
    def create_bar_chart(self, data: Dict[str, List[float]],
                          categories: List[str],
                          title: str = "",
                          xlabel: str = "",
                          ylabel: str = "",
                          filename: Optional[str] = None) -> str:
        """
        创建柱状图（用于对比分析）
        :param data: 数据字典 {系列名称: [数值列表]}
        :param categories: X轴类别列表
        :param title: 图表标题
        :param xlabel: X轴标签
        :param ylabel: Y轴标签
        :param filename: 输出文件名（可选）
        :return: 生成的图表文件路径
        """
        if not data or not categories:
            raise ValueError("数据或类别不能为空")
        
        # 创建图表
        fig, ax = plt.subplots(figsize=self.figsize, dpi=self.dpi)
        
        # 设置柱状图宽度
        bar_width = 0.35
        x = range(len(categories))
        
        # 绘制每个系列
        series_names = list(data.keys())
        for i, (series_name, values) in enumerate(data.items()):
            # 计算位置
            positions = [pos + bar_width * i for pos in x]
            
            # 绘制柱状图
            bars = ax.bar(
                positions,
                values,
                width=bar_width,
                label=series_name,
                color=self.colors[i % len(self.colors)],
                alpha=0.8
            )
            
            # 在柱子上添加数值标签
            for bar in bars:
                height = bar.get_height()
                ax.text(
                    bar.get_x() + bar.get_width() / 2.,
                    height,
                    f'{height:.2f}',
                    ha='center',
                    va='bottom',
                    fontsize=9
                )
        
        # 设置标题和标签
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel(xlabel, fontsize=12)
        ax.set_ylabel(ylabel, fontsize=12)
        
        # 设置X轴刻度
        ax.set_xticks([pos + bar_width * (len(series_names) - 1) / 2 for pos in x])
        ax.set_xticklabels(categories, rotation=45, ha='right')
        
        # 添加图例
        ax.legend()
        
        # 添加网格
        ax.grid(axis='y', linestyle='--', alpha=0.3)
        
        # 调整布局
        plt.tight_layout()
        
        # 保存图表
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"bar_chart_{timestamp}.png"
        
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=self.dpi, bbox_inches='tight')
        plt.close()
        
        return filepath
    
    def create_line_chart(self, data: Dict[str, List[float]],
                          x_values: List[str],
                          title: str = "",
                          xlabel: str = "",
                          ylabel: str = "",
                          filename: Optional[str] = None) -> str:
        """
        创建折线图（用于趋势分析）
        :param data: 数据字典 {系列名称: [数值列表]}
        :param x_values: X轴值列表
        :param title: 图表标题
        :param xlabel: X轴标签
        :param ylabel: Y轴标签
        :param filename: 输出文件名（可选）
        :return: 生成的图表文件路径
        """
        if not data or not x_values:
            raise ValueError("数据或X轴值不能为空")
        
        # 创建图表
        fig, ax = plt.subplots(figsize=self.figsize, dpi=self.dpi)
        
        # 绘制每个系列
        series_names = list(data.keys())
        markers = ['o', 's', '^', 'D', 'v', '<', '>', 'p']
        
        for i, (series_name, values) in enumerate(data.items()):
            # 确保数据长度匹配
            if len(values) != len(x_values):
                continue
            
            # 绘制折线图
            ax.plot(
                x_values,
                values,
                marker=markers[i % len(markers)],
                linewidth=2,
                markersize=8,
                label=series_name,
                color=self.colors[i % len(self.colors)]
            )
            
            # 在数据点上添加数值标签
            for j, (x_val, y_val) in enumerate(zip(x_values, values)):
                ax.text(
                    j,
                    y_val,
                    f'{y_val:.2f}',
                    ha='center',
                    va='bottom',
                    fontsize=9
                )
        
        # 设置标题和标签
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel(xlabel, fontsize=12)
        ax.set_ylabel(ylabel, fontsize=12)
        
        # 设置X轴刻度
        plt.xticks(rotation=45, ha='right')
        
        # 添加图例
        ax.legend()
        
        # 添加网格
        ax.grid(True, linestyle='--', alpha=0.3)
        
        # 调整布局
        plt.tight_layout()
        
        # 保存图表
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"line_chart_{timestamp}.png"
        
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=self.dpi, bbox_inches='tight')
        plt.close()
        
        return filepath
    
    def create_monthly_summary_chart(self, monthly_stats: Dict[int, Dict],
                                      year: int,
                                      filename: Optional[str] = None) -> str:
        """
        创建月度汇总图表（收入支出对比）
        :param monthly_stats: 月度统计数据 {月份: {'income': 收入, 'expense': 支出}}
        :param year: 年份
        :param filename: 输出文件名（可选）
        :return: 生成的图表文件路径
        """
        # 准备数据
        months = sorted(monthly_stats.keys())
        x_labels = [f'{month}月' for month in months]
        
        income_values = [monthly_stats[month].get('income', 0) for month in months]
        expense_values = [monthly_stats[month].get('expense', 0) for month in months]
        
        data = {
            '收入': income_values,
            '支出': expense_values
        }
        
        return self.create_bar_chart(
            data=data,
            categories=x_labels,
            title=f'{year}年度收入支出对比',
            xlabel='月份',
            ylabel='金额（元）',
            filename=filename
        )
    
    def create_category_pie_chart(self, category_breakdown: List[Dict],
                                   title: str = "",
                                   filename: Optional[str] = None) -> str:
        """
        创建分类饼图
        :param category_breakdown: 分类明细列表 [{category_name: 名称, amount: 金额, percentage: 占比}]
        :param title: 图表标题
        :param filename: 输出文件名（可选）
        :return: 生成的图表文件路径
        """
        if not category_breakdown:
            raise ValueError("分类数据不能为空")
        
        # 准备数据
        data = {}
        for item in category_breakdown:
            name = item.get('category_name', '未知')
            amount = item.get('amount', 0)
            if amount > 0:
                data[name] = amount
        
        return self.create_pie_chart(
            data=data,
            title=title,
            filename=filename
        )
    
    def create_trend_chart(self, monthly_trends: Dict[str, Dict],
                           title: str = "收支趋势分析",
                           filename: Optional[str] = None) -> str:
        """
        创建趋势图表
        :param monthly_trends: 月度趋势数据 {'YYYY-MM': {'income': 收入, 'expense': 支出}}
        :param title: 图表标题
        :param filename: 输出文件名（可选）
        :return: 生成的图表文件路径
        """
        if not monthly_trends:
            raise ValueError("趋势数据不能为空")
        
        # 按时间排序
        sorted_months = sorted(monthly_trends.keys())
        
        # 准备数据
        income_values = [monthly_trends[month].get('income', 0) for month in sorted_months]
        expense_values = [monthly_trends[month].get('expense', 0) for month in sorted_months]
        
        data = {
            '收入': income_values,
            '支出': expense_values
        }
        
        return self.create_line_chart(
            data=data,
            x_values=sorted_months,
            title=title,
            xlabel='月份',
            ylabel='金额（元）',
            filename=filename
        )
    
    def create_daily_chart(self, daily_stats: Dict[int, Dict],
                           year: int,
                           month: int,
                           filename: Optional[str] = None) -> str:
        """
        创建每日收支图表
        :param daily_stats: 每日统计数据 {日期: {'income': 收入, 'expense': 支出}}
        :param year: 年份
        :param month: 月份
        :param filename: 输出文件名（可选）
        :return: 生成的图表文件路径
        """
        if not daily_stats:
            raise ValueError("每日数据不能为空")
        
        # 按日期排序
        days = sorted(daily_stats.keys())
        x_labels = [str(day) for day in days]
        
        # 准备数据
        income_values = [daily_stats[day].get('income', 0) for day in days]
        expense_values = [daily_stats[day].get('expense', 0) for day in days]
        
        data = {
            '收入': income_values,
            '支出': expense_values
        }
        
        return self.create_bar_chart(
            data=data,
            categories=x_labels,
            title=f'{year}年{month}月每日收支明细',
            xlabel='日期',
            ylabel='金额（元）',
            filename=filename
        )
    
    def create_budget_usage_chart(self, budget_usage_list: List[Dict],
                                   title: str = "预算使用情况",
                                   filename: Optional[str] = None) -> str:
        """
        创建预算使用情况图表
        :param budget_usage_list: 预算使用情况列表 [{category_name: 分类名, budget_amount: 预算, total_spent: 已支出}]
        :param title: 图表标题
        :param filename: 输出文件名（可选）
        :return: 生成的图表文件路径
        """
        if not budget_usage_list:
            raise ValueError("预算数据不能为空")
        
        # 准备数据
        categories = []
        budget_amounts = []
        spent_amounts = []
        
        for item in budget_usage_list:
            name = item.get('category_name', '总预算')
            if name is None:
                name = '总预算'
            categories.append(name)
            budget_amounts.append(item.get('budget_amount', 0))
            spent_amounts.append(item.get('total_spent', 0))
        
        data = {
            '预算金额': budget_amounts,
            '已支出': spent_amounts
        }
        
        return self.create_bar_chart(
            data=data,
            categories=categories,
            title=title,
            xlabel='分类',
            ylabel='金额（元）',
            filename=filename
        )
    
    def list_charts(self) -> List[Dict]:
        """
        列出所有已生成的图表
        :return: 图表文件信息列表
        """
        charts = []
        
        if not os.path.exists(self.output_dir):
            return charts
        
        for filename in os.listdir(self.output_dir):
            if filename.endswith('.png'):
                filepath = os.path.join(self.output_dir, filename)
                stat = os.stat(filepath)
                
                charts.append({
                    'filename': filename,
                    'filepath': filepath,
                    'size_bytes': stat.st_size,
                    'size_kb': round(stat.st_size / 1024, 2),
                    'created_at': datetime.fromtimestamp(stat.st_ctime).isoformat()
                })
        
        # 按创建时间降序排序
        charts.sort(key=lambda x: x['created_at'], reverse=True)
        
        return charts
    
    def delete_chart(self, filepath: str) -> bool:
        """
        删除图表文件
        :param filepath: 图表文件路径
        :return: 是否删除成功
        """
        if not os.path.exists(filepath):
            return False
        
        # 验证是否在输出目录中
        if not os.path.abspath(filepath).startswith(os.path.abspath(self.output_dir)):
            raise ValueError("只能删除输出目录中的图表文件")
        
        os.remove(filepath)
        return True
