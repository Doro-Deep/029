# -*- coding: utf-8 -*-
"""
个人智能账单多维度统计分析系统 - 主程序入口
包含完整的命令行界面和系统交互逻辑
"""

import os
import sys
from datetime import datetime, date
from typing import Optional, List

# 确保当前目录在Python路径中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 导入配置和模型
from config import (
    ROLE_ADMIN, ROLE_USER,
    TRANSACTION_TYPE_INCOME, TRANSACTION_TYPE_EXPENSE,
    BUDGET_WARNING_THRESHOLD, BUDGET_CRITICAL_THRESHOLD,
    BACKUP_DIR, DATE_FORMAT,
    DEFAULT_ADMIN
)
from models import db_manager

# 导入所有服务
from user_service import UserService
from category_service import CategoryService
from transaction_service import TransactionService
from budget_service import BudgetService
from statistics_service import StatisticsService
from backup_service import BackupService
from chart_service import ChartService


# ==================== 常量定义 ====================
# 菜单分隔线
MENU_SEPARATOR = "=" * 70
SUB_MENU_SEPARATOR = "-" * 50

# 颜色代码（用于命令行显示）
COLOR_GREEN = "\033[92m"
COLOR_YELLOW = "\033[93m"
COLOR_RED = "\033[91m"
COLOR_BLUE = "\033[94m"
COLOR_CYAN = "\033[96m"
COLOR_END = "\033[0m"


# ==================== 辅助函数 ====================
def clear_screen():
    """
    清除屏幕
    """
    os.system('cls' if os.name == 'nt' else 'clear')


def print_color(text: str, color: str = COLOR_GREEN):
    """
    打印带颜色的文本
    """
    print(f"{color}{text}{COLOR_END}")


def print_success(text: str):
    """
    打印成功消息
    """
    print_color(f"[SUCCESS] {text}", COLOR_GREEN)


def print_warning(text: str):
    """
    打印警告消息
    """
    print_color(f"[WARNING] {text}", COLOR_YELLOW)


def print_error(text: str):
    """
    打印错误消息
    """
    print_color(f"[ERROR] {text}", COLOR_RED)


def print_info(text: str):
    """
    打印信息消息
    """
    print_color(f"[INFO] {text}", COLOR_BLUE)


def get_input(prompt: str, allow_empty: bool = False) -> str:
    """
    获取用户输入
    :param prompt: 提示文本
    :param allow_empty: 是否允许空输入
    :return: 用户输入的内容
    """
    while True:
        value = input(prompt).strip()
        if value or allow_empty:
            return value
        print_warning("输入不能为空，请重新输入")


def get_input_int(prompt: str, min_value: Optional[int] = None, 
                  max_value: Optional[int] = None) -> Optional[int]:
    """
    获取整数输入
    :param prompt: 提示文本
    :param min_value: 最小值（可选）
    :param max_value: 最大值（可选）
    :return: 整数或None
    """
    while True:
        value = get_input(prompt, allow_empty=True)
        if not value:
            return None
        try:
            num = int(value)
            if min_value is not None and num < min_value:
                print_warning(f"输入不能小于 {min_value}")
                continue
            if max_value is not None and num > max_value:
                print_warning(f"输入不能大于 {max_value}")
                continue
            return num
        except ValueError:
            print_warning("请输入有效的整数")


def get_input_float(prompt: str, min_value: Optional[float] = None, 
                    max_value: Optional[float] = None) -> Optional[float]:
    """
    获取浮点数输入
    :param prompt: 提示文本
    :param min_value: 最小值（可选）
    :param max_value: 最大值（可选）
    :return: 浮点数或None
    """
    while True:
        value = get_input(prompt, allow_empty=True)
        if not value:
            return None
        try:
            num = float(value)
            if min_value is not None and num < min_value:
                print_warning(f"输入不能小于 {min_value}")
                continue
            if max_value is not None and num > max_value:
                print_warning(f"输入不能大于 {max_value}")
                continue
            return num
        except ValueError:
            print_warning("请输入有效的数字")


def get_input_date(prompt: str) -> Optional[date]:
    """
    获取日期输入（格式: YYYY-MM-DD）
    :param prompt: 提示文本
    :return: 日期对象或None
    """
    while True:
        value = get_input(prompt, allow_empty=True)
        if not value:
            return None
        try:
            return datetime.strptime(value, DATE_FORMAT).date()
        except ValueError:
            print_warning("日期格式错误，请使用 YYYY-MM-DD 格式")


def pause():
    """
    暂停等待用户按回车
    """
    input("\n按回车键继续...")


def show_banner():
    """
    显示系统横幅
    """
    banner = """
╔══════════════════════════════════════════════════════════════════════╗
║                                                                          ║
║    💰 个人智能账单多维度统计分析系统 💰                                ║
║                                                                          ║
║    版本: 1.0.0                                                           ║
║    功能: 收支记账 | 分类管理 | 统计分析 | 预算提醒 | 备份恢复         ║
║                                                                          ║
╚══════════════════════════════════════════════════════════════════════╝
"""
    print(banner)


# ==================== 主系统类 ====================
class BillingSystem:
    """
    个人智能账单多维度统计分析系统主类
    整合所有服务，提供统一的用户界面
    """
    
    def __init__(self):
        """
        初始化系统
        """
        # 当前登录用户
        self.current_user = None
        
        # 服务实例
        self.user_service = None
        self.category_service = None
        self.transaction_service = None
        self.budget_service = None
        self.statistics_service = None
        self.backup_service = None
        self.chart_service = None
    
    def initialize(self):
        """
        初始化系统
        """
        try:
            print_info("正在初始化系统...")
            
            # 初始化数据库管理器
            db_manager.initialize()
            print_success("数据库初始化完成")
            
            # 初始化服务
            self.user_service = UserService()
            self.category_service = CategoryService()
            self.transaction_service = TransactionService()
            self.budget_service = BudgetService()
            self.statistics_service = StatisticsService()
            self.backup_service = BackupService()
            self.chart_service = ChartService()
            print_success("服务初始化完成")
            
            # 初始化默认管理员
            self.user_service.initialize_default_admin()
            
            print_success("系统初始化成功！")
            
        except Exception as e:
            print_error(f"系统初始化失败: {str(e)}")
            raise
    
    def close(self):
        """
        关闭系统
        """
        try:
            # 关闭所有服务的数据库会话
            if self.user_service:
                self.user_service.close()
            if self.category_service:
                self.category_service.close()
            if self.transaction_service:
                self.transaction_service.close()
            if self.budget_service:
                self.budget_service.close()
            
            # 关闭数据库管理器
            db_manager.close()
            
            print_info("系统已安全关闭")
            
        except Exception as e:
            print_error(f"关闭系统时出错: {str(e)}")
    
    def is_admin(self) -> bool:
        """
        检查当前用户是否是管理员
        :return: 是否是管理员
        """
        return self.current_user and self.current_user.is_admin()
    
    def get_current_user_id(self) -> int:
        """
        获取当前用户ID
        :return: 用户ID
        """
        return self.current_user.id if self.current_user else 0
    
    # ==================== 登录相关方法 ====================
    def login(self) -> bool:
        """
        用户登录
        :return: 是否登录成功
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("用户登录")
        print(MENU_SEPARATOR)
        
        username = get_input("用户名: ")
        password = get_input("密码: ")
        
        try:
            user = self.user_service.authenticate(username, password)
            
            if user:
                self.current_user = user
                print_success(f"欢迎回来, {user.real_name or user.username}!")
                
                # 检查预算提醒
                self._check_budget_reminders()
                
                pause()
                return True
            else:
                print_error("用户名或密码错误")
                pause()
                return False
                
        except Exception as e:
            print_error(f"登录时出错: {str(e)}")
            pause()
            return False
    
    def logout(self):
        """
        用户登出
        """
        if self.current_user:
            print_info(f"再见, {self.current_user.real_name or self.current_user.username}!")
            self.current_user = None
            pause()
    
    def register(self) -> bool:
        """
        用户注册
        :return: 是否注册成功
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("用户注册")
        print(MENU_SEPARATOR)
        
        username = get_input("用户名 (3-20字符): ")
        password = get_input("密码 (至少6字符): ")
        confirm_password = get_input("确认密码: ")
        
        if password != confirm_password:
            print_error("两次输入的密码不一致")
            pause()
            return False
        
        real_name = get_input("真实姓名 (可选): ", allow_empty=True)
        email = get_input("电子邮箱 (可选): ", allow_empty=True)
        
        try:
            user = self.user_service.create_user(
                username=username,
                password=password,
                role=ROLE_USER,
                real_name=real_name or None,
                email=email or None
            )
            
            print_success("注册成功！请使用新账户登录。")
            pause()
            return True
            
        except ValueError as e:
            print_error(str(e))
            pause()
            return False
        except Exception as e:
            print_error(f"注册失败: {str(e)}")
            pause()
            return False
    
    def change_password(self):
        """
        修改密码
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("修改密码")
        print(MENU_SEPARATOR)
        
        old_password = get_input("当前密码: ")
        new_password = get_input("新密码: ")
        confirm_password = get_input("确认新密码: ")
        
        if new_password != confirm_password:
            print_error("两次输入的新密码不一致")
            pause()
            return
        
        try:
            success = self.user_service.change_password(
                self.get_current_user_id(),
                old_password,
                new_password
            )
            
            if success:
                print_success("密码修改成功！")
            else:
                print_error("密码修改失败")
                
        except ValueError as e:
            print_error(str(e))
        except Exception as e:
            print_error(f"修改密码时出错: {str(e)}")
        
        pause()
    
    def _check_budget_reminders(self):
        """
        检查预算提醒
        """
        if not self.current_user:
            return
        
        try:
            current_date = date.today()
            
            # 获取本月预算提醒
            alerts = self.budget_service.check_budget_alerts(
                user_id=self.get_current_user_id(),
                year=current_date.year,
                month=current_date.month
            )
            
            if alerts:
                print("\n" + SUB_MENU_SEPARATOR)
                print_warning("⚠️  预算提醒:")
                for alert in alerts:
                    if alert['level'] == 'warning':
                        print_warning(f"  ⚠️  {alert['message']}")
                    elif alert['level'] == 'critical':
                        print_error(f"  ❌ {alert['message']}")
                print(SUB_MENU_SEPARATOR)
                
        except Exception as e:
            print_warning(f"检查预算提醒时出错: {str(e)}")
    
    # ==================== 菜单系统 ====================
    def show_main_menu(self):
        """
        显示主菜单
        """
        while self.current_user:
            clear_screen()
            show_banner()
            print(MENU_SEPARATOR)
            user_info = f"当前用户: {self.current_user.real_name or self.current_user.username}"
            role_info = f"角色: {'管理员' if self.is_admin() else '普通用户'}"
            print(f"{user_info} | {role_info}")
            print(MENU_SEPARATOR)
            
            print("\n【主菜单】")
            print("=" * 40)
            print("  1. 收支记账管理")
            print("  2. 分类标签管理")
            print("  3. 预算管理与提醒")
            print("  4. 多维度统计分析")
            print("  5. 账单检索筛选")
            print("  6. 图表统计展示")
            print("  7. 数据备份与恢复")
            print("  8. 账户设置")
            if self.is_admin():
                print("  9. 管理员功能")
            print("  0. 退出登录")
            print("=" * 40)
            
            choice = get_input_int("请选择功能 (0-9): ", min_value=0, max_value=9)
            
            if choice == 0:
                self.logout()
                break
            elif choice == 1:
                self._transaction_menu()
            elif choice == 2:
                self._category_menu()
            elif choice == 3:
                self._budget_menu()
            elif choice == 4:
                self._statistics_menu()
            elif choice == 5:
                self._search_menu()
            elif choice == 6:
                self._chart_menu()
            elif choice == 7:
                self._backup_menu()
            elif choice == 8:
                self._account_menu()
            elif choice == 9 and self.is_admin():
                self._admin_menu()
    
    def _transaction_menu(self):
        """
        收支记账管理菜单
        """
        while True:
            clear_screen()
            show_banner()
            print(MENU_SEPARATOR)
            print("【收支记账管理】")
            print(MENU_SEPARATOR)
            print("  1. 添加收支记录")
            print("  2. 查看近期账单")
            print("  3. 查看月度账单")
            print("  4. 查看年度账单")
            print("  5. 编辑账单记录")
            print("  6. 删除账单记录")
            print("  0. 返回主菜单")
            print(SUB_MENU_SEPARATOR)
            
            choice = get_input_int("请选择 (0-6): ", min_value=0, max_value=6)
            
            if choice == 0:
                break
            elif choice == 1:
                self._add_transaction()
            elif choice == 2:
                self._view_recent_transactions()
            elif choice == 3:
                self._view_monthly_transactions()
            elif choice == 4:
                self._view_yearly_transactions()
            elif choice == 5:
                self._edit_transaction()
            elif choice == 6:
                self._delete_transaction()
    
    def _category_menu(self):
        """
        分类标签管理菜单
        """
        while True:
            clear_screen()
            show_banner()
            print(MENU_SEPARATOR)
            print("【分类标签管理】")
            print(MENU_SEPARATOR)
            print("  1. 查看所有分类")
            print("  2. 添加自定义分类")
            print("  3. 编辑分类")
            print("  4. 删除分类")
            print("  0. 返回主菜单")
            print(SUB_MENU_SEPARATOR)
            
            choice = get_input_int("请选择 (0-4): ", min_value=0, max_value=4)
            
            if choice == 0:
                break
            elif choice == 1:
                self._view_categories()
            elif choice == 2:
                self._add_category()
            elif choice == 3:
                self._edit_category()
            elif choice == 4:
                self._delete_category()
    
    def _budget_menu(self):
        """
        预算管理菜单
        """
        while True:
            clear_screen()
            show_banner()
            print(MENU_SEPARATOR)
            print("【预算管理与提醒】")
            print(MENU_SEPARATOR)
            print("  1. 查看当前预算")
            print("  2. 设置月度总预算")
            print("  3. 设置分类预算")
            print("  4. 编辑预算")
            print("  5. 删除预算")
            print("  6. 检查预算提醒")
            print("  0. 返回主菜单")
            print(SUB_MENU_SEPARATOR)
            
            choice = get_input_int("请选择 (0-6): ", min_value=0, max_value=6)
            
            if choice == 0:
                break
            elif choice == 1:
                self._view_budgets()
            elif choice == 2:
                self._add_monthly_budget()
            elif choice == 3:
                self._add_category_budget()
            elif choice == 4:
                self._edit_budget()
            elif choice == 5:
                self._delete_budget()
            elif choice == 6:
                self._check_budget_alerts()
    
    def _statistics_menu(self):
        """
        统计分析菜单
        """
        while True:
            clear_screen()
            show_banner()
            print(MENU_SEPARATOR)
            print("【多维度统计分析】")
            print(MENU_SEPARATOR)
            print("  1. 月度统计详情")
            print("  2. 年度统计详情")
            print("  3. 消费趋势分析")
            print("  4. 分类占比分析")
            print("  0. 返回主菜单")
            print(SUB_MENU_SEPARATOR)
            
            choice = get_input_int("请选择 (0-4): ", min_value=0, max_value=4)
            
            if choice == 0:
                break
            elif choice == 1:
                self._monthly_statistics()
            elif choice == 2:
                self._yearly_statistics()
            elif choice == 3:
                self._trend_analysis()
            elif choice == 4:
                self._category_analysis()
    
    def _search_menu(self):
        """
        账单检索筛选菜单
        """
        while True:
            clear_screen()
            show_banner()
            print(MENU_SEPARATOR)
            print("【账单检索筛选】")
            print(MENU_SEPARATOR)
            print("  1. 按关键词搜索")
            print("  2. 按日期范围搜索")
            print("  3. 按金额范围搜索")
            print("  4. 按分类搜索")
            print("  5. 高级组合搜索")
            print("  0. 返回主菜单")
            print(SUB_MENU_SEPARATOR)
            
            choice = get_input_int("请选择 (0-5): ", min_value=0, max_value=5)
            
            if choice == 0:
                break
            elif choice == 1:
                self._search_by_keyword()
            elif choice == 2:
                self._search_by_date()
            elif choice == 3:
                self._search_by_amount()
            elif choice == 4:
                self._search_by_category()
            elif choice == 5:
                self._advanced_search()
    
    def _chart_menu(self):
        """
        图表统计展示菜单
        """
        while True:
            clear_screen()
            show_banner()
            print(MENU_SEPARATOR)
            print("【图表统计展示】")
            print(MENU_SEPARATOR)
            print("  1. 月度收支对比图")
            print("  2. 分类占比饼图")
            print("  3. 消费趋势折线图")
            print("  4. 每日消费柱状图")
            print("  0. 返回主菜单")
            print(SUB_MENU_SEPARATOR)
            
            choice = get_input_int("请选择 (0-4): ", min_value=0, max_value=4)
            
            if choice == 0:
                break
            elif choice == 1:
                self._create_monthly_chart()
            elif choice == 2:
                self._create_category_pie_chart()
            elif choice == 3:
                self._create_trend_chart()
            elif choice == 4:
                self._create_daily_chart()
    
    def _backup_menu(self):
        """
        数据备份恢复菜单
        """
        while True:
            clear_screen()
            show_banner()
            print(MENU_SEPARATOR)
            print("【数据备份与恢复】")
            print(MENU_SEPARATOR)
            print("  1. 创建数据备份")
            print("  2. 从备份恢复数据")
            print("  3. 查看备份列表")
            print("  0. 返回主菜单")
            print(SUB_MENU_SEPARATOR)
            
            choice = get_input_int("请选择 (0-3): ", min_value=0, max_value=3)
            
            if choice == 0:
                break
            elif choice == 1:
                self._create_backup()
            elif choice == 2:
                self._restore_backup()
            elif choice == 3:
                self._list_backups()
    
    def _account_menu(self):
        """
        账户设置菜单
        """
        while True:
            clear_screen()
            show_banner()
            print(MENU_SEPARATOR)
            print("【账户设置】")
            print(MENU_SEPARATOR)
            print(f"用户名: {self.current_user.username}")
            print(f"真实姓名: {self.current_user.real_name or '未设置'}")
            print(f"电子邮箱: {self.current_user.email or '未设置'}")
            print(f"角色: {'管理员' if self.is_admin() else '普通用户'}")
            print(SUB_MENU_SEPARATOR)
            print("  1. 修改密码")
            print("  2. 更新个人信息")
            print("  0. 返回主菜单")
            print(SUB_MENU_SEPARATOR)
            
            choice = get_input_int("请选择 (0-2): ", min_value=0, max_value=2)
            
            if choice == 0:
                break
            elif choice == 1:
                self.change_password()
            elif choice == 2:
                self._update_profile()
    
    def _admin_menu(self):
        """
        管理员功能菜单
        """
        while True:
            clear_screen()
            show_banner()
            print(MENU_SEPARATOR)
            print("【管理员功能】")
            print(MENU_SEPARATOR)
            print("  1. 查看所有用户")
            print("  2. 搜索用户")
            print("  3. 编辑用户信息")
            print("  4. 禁用/启用用户")
            print("  0. 返回主菜单")
            print(SUB_MENU_SEPARATOR)
            
            choice = get_input_int("请选择 (0-4): ", min_value=0, max_value=4)
            
            if choice == 0:
                break
            elif choice == 1:
                self._admin_view_all_users()
            elif choice == 2:
                self._admin_search_users()
            elif choice == 3:
                self._admin_edit_user()
            elif choice == 4:
                self._admin_toggle_user_status()
    
    # ==================== 交易管理功能实现 ====================
    def _display_transactions(self, transactions, title: str):
        """
        显示交易列表
        """
        if not transactions:
            print_warning("没有找到账单记录")
            pause()
            return
        
        print(f"\n{title}")
        print(SUB_MENU_SEPARATOR)
        print(f"{'ID':<5} {'日期':<12} {'类型':<6} {'金额':<12} {'分类':<10} {'描述'}")
        print("-" * 70)
        
        for t in transactions:
            trans_type = "收入" if t.type == TRANSACTION_TYPE_INCOME else "支出"
            category_name = t.category.name if t.category else "未分类"
            amount_str = f"+{t.amount:.2f}" if t.type == TRANSACTION_TYPE_INCOME else f"-{t.amount:.2f}"
            print(f"{t.id:<5} {t.transaction_date.strftime(DATE_FORMAT):<12} "
                  f"{trans_type:<6} {amount_str:<12} {category_name:<10} "
                  f"{(t.description or '')[:20]}")
        
        print(SUB_MENU_SEPARATOR)
        print(f"共 {len(transactions)} 条记录")
    
    def _add_transaction(self):
        """
        添加收支记录
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【添加收支记录】")
        print(MENU_SEPARATOR)
        
        # 选择类型
        print("\n请选择交易类型:")
        print("  1. 收入")
        print("  2. 支出")
        type_choice = get_input_int("请选择 (1-2): ", min_value=1, max_value=2)
        
        if type_choice == 1:
            trans_type = TRANSACTION_TYPE_INCOME
            type_name = "收入"
            categories = self.category_service.get_income_categories(self.get_current_user_id())
        else:
            trans_type = TRANSACTION_TYPE_EXPENSE
            type_name = "支出"
            categories = self.category_service.get_expense_categories(self.get_current_user_id())
        
        if not categories:
            print_warning(f"没有可用的{type_name}分类")
            pause()
            return
        
        # 显示分类列表
        print(f"\n【{type_name}分类列表】")
        for i, cat in enumerate(categories, 1):
            print(f"  {i}. {cat.icon} {cat.name}")
        
        cat_choice = get_input_int("请选择分类: ", min_value=1, max_value=len(categories))
        if not cat_choice:
            return
        
        selected_category = categories[cat_choice - 1]
        
        # 输入金额
        amount = get_input_float(f"\n{type_name}金额: ", min_value=0.01)
        if not amount:
            return
        
        # 输入描述
        description = get_input("描述 (可选): ", allow_empty=True)
        
        # 输入日期
        print(f"\n交易日期 (留空使用今天 {date.today().strftime(DATE_FORMAT)})")
        trans_date = get_input_date("日期 (YYYY-MM-DD): ")
        if not trans_date:
            trans_date = date.today()
        
        try:
            transaction = self.transaction_service.create_transaction(
                user_id=self.get_current_user_id(),
                amount=amount,
                trans_type=trans_type,
                category_id=selected_category.id,
                description=description or None,
                transaction_date=trans_date
            )
            
            print_success(f"{type_name}记录添加成功！")
            print(f"  金额: {amount:.2f} 元")
            print(f"  分类: {selected_category.name}")
            print(f"  日期: {trans_date.strftime(DATE_FORMAT)}")
            
            # 检查是否触发预算提醒
            if trans_type == TRANSACTION_TYPE_EXPENSE:
                self._check_budget_reminders()
                
        except ValueError as e:
            print_error(str(e))
        except Exception as e:
            print_error(f"添加记录时出错: {str(e)}")
        
        pause()
    
    def _view_recent_transactions(self):
        """
        查看近期账单
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【近期账单】")
        print(MENU_SEPARATOR)
        
        limit = get_input_int("查看最近多少条记录 (默认20): ", min_value=1, max_value=100)
        if not limit:
            limit = 20
        
        try:
            transactions = self.transaction_service.get_recent_transactions(
                user_id=self.get_current_user_id(),
                limit=limit
            )
            self._display_transactions(transactions, f"最近 {limit} 条账单记录")
            
        except Exception as e:
            print_error(f"查询账单时出错: {str(e)}")
        
        pause()
    
    def _view_monthly_transactions(self):
        """
        查看月度账单
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【月度账单】")
        print(MENU_SEPARATOR)
        
        current_date = date.today()
        
        year = get_input_int(f"年份 (默认 {current_date.year}): ", 
                             min_value=2000, max_value=current_date.year + 10)
        if not year:
            year = current_date.year
        
        month = get_input_int(f"月份 (默认 {current_date.month}): ", min_value=1, max_value=12)
        if not month:
            month = current_date.month
        
        try:
            transactions = self.transaction_service.get_transactions_by_month(
                user_id=self.get_current_user_id(),
                year=year,
                month=month
            )
            self._display_transactions(transactions, f"{year}年{month}月账单记录")
            
            # 显示月度汇总
            summary = self.transaction_service.get_monthly_summary(
                user_id=self.get_current_user_id(),
                year=year,
                month=month
            )
            if summary:
                print(f"\n【月度汇总】")
                print(f"  总收入: {summary['total_income']:.2f} 元")
                print(f"  总支出: {summary['total_expense']:.2f} 元")
                print(f"  净结余: {summary['balance']:.2f} 元")
                print(f"  交易笔数: {summary['count']} 笔")
            
        except Exception as e:
            print_error(f"查询月度账单时出错: {str(e)}")
        
        pause()
    
    def _view_yearly_transactions(self):
        """
        查看年度账单
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【年度账单】")
        print(MENU_SEPARATOR)
        
        current_date = date.today()
        
        year = get_input_int(f"年份 (默认 {current_date.year}): ", 
                             min_value=2000, max_value=current_date.year + 10)
        if not year:
            year = current_date.year
        
        try:
            transactions = self.transaction_service.get_transactions_by_year(
                user_id=self.get_current_user_id(),
                year=year
            )
            self._display_transactions(transactions, f"{year}年账单记录")
            
            # 显示年度汇总
            summary = self.transaction_service.get_yearly_summary(
                user_id=self.get_current_user_id(),
                year=year
            )
            if summary:
                print(f"\n【年度汇总】")
                print(f"  总收入: {summary['total_income']:.2f} 元")
                print(f"  总支出: {summary['total_expense']:.2f} 元")
                print(f"  净结余: {summary['balance']:.2f} 元")
                print(f"  交易笔数: {summary['count']} 笔")
            
        except Exception as e:
            print_error(f"查询年度账单时出错: {str(e)}")
        
        pause()
    
    def _get_transaction_by_id(self) -> Optional[object]:
        """
        通过ID获取交易记录
        """
        trans_id = get_input_int("请输入账单ID: ")
        if not trans_id:
            return None
        
        try:
            transaction = self.transaction_service.get_transaction_by_id(
                trans_id,
                self.get_current_user_id()
            )
            if transaction:
                return transaction
            else:
                print_warning("未找到该账单记录")
                return None
        except Exception as e:
            print_error(f"查询时出错: {str(e)}")
            return None
    
    def _edit_transaction(self):
        """
        编辑账单记录
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【编辑账单记录】")
        print(MENU_SEPARATOR)
        
        transaction = self._get_transaction_by_id()
        if not transaction:
            pause()
            return
        
        # 显示当前信息
        print(f"\n当前账单信息:")
        print(f"  ID: {transaction.id}")
        print(f"  类型: {'收入' if transaction.type == TRANSACTION_TYPE_INCOME else '支出'}")
        print(f"  金额: {transaction.amount:.2f} 元")
        print(f"  分类: {transaction.category.name if transaction.category else '未分类'}")
        print(f"  日期: {transaction.transaction_date.strftime(DATE_FORMAT)}")
        print(f"  描述: {transaction.description or '无'}")
        
        print("\n修改字段 (留空保持原值):")
        
        # 金额
        new_amount = get_input_float(f"新金额 ({transaction.amount}): ", min_value=0.01)
        
        # 描述
        new_desc = get_input(f"新描述 ({transaction.description or '无'}): ", allow_empty=True)
        
        # 日期
        print(f"新日期 (当前: {transaction.transaction_date.strftime(DATE_FORMAT)})")
        new_date = get_input_date("日期 (YYYY-MM-DD): ")
        
        try:
            updates = {}
            if new_amount:
                updates['amount'] = new_amount
            if new_desc:
                updates['description'] = new_desc
            if new_date:
                updates['transaction_date'] = new_date
            
            if updates:
                updated = self.transaction_service.update_transaction(
                    transaction.id,
                    self.get_current_user_id(),
                    **updates
                )
                if updated:
                    print_success("账单更新成功！")
                else:
                    print_error("账单更新失败")
            else:
                print_info("没有需要更新的字段")
                
        except ValueError as e:
            print_error(str(e))
        except Exception as e:
            print_error(f"更新账单时出错: {str(e)}")
        
        pause()
    
    def _delete_transaction(self):
        """
        删除账单记录
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【删除账单记录】")
        print(MENU_SEPARATOR)
        
        transaction = self._get_transaction_by_id()
        if not transaction:
            pause()
            return
        
        # 显示信息
        print(f"\n账单信息:")
        print(f"  ID: {transaction.id}")
        print(f"  类型: {'收入' if transaction.type == TRANSACTION_TYPE_INCOME else '支出'}")
        print(f"  金额: {transaction.amount:.2f} 元")
        print(f"  分类: {transaction.category.name if transaction.category else '未分类'}")
        print(f"  日期: {transaction.transaction_date.strftime(DATE_FORMAT)}")
        
        confirm = get_input("\n确认删除？(y/n): ").strip().lower()
        
        if confirm == 'y':
            try:
                deleted = self.transaction_service.delete_transaction(
                    transaction.id,
                    self.get_current_user_id()
                )
                if deleted:
                    print_success("账单删除成功！")
                else:
                    print_error("账单删除失败")
            except Exception as e:
                print_error(f"删除账单时出错: {str(e)}")
        else:
            print_info("已取消删除")
        
        pause()
    
    # ==================== 分类管理功能实现 ====================
    def _view_categories(self):
        """
        查看所有分类
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【分类列表】")
        print(MENU_SEPARATOR)
        
        try:
            # 收入分类
            income_cats = self.category_service.get_income_categories(self.get_current_user_id())
            print(f"\n【收入分类】 ({len(income_cats)}个)")
            print(SUB_MENU_SEPARATOR)
            print(f"{'ID':<5} {'图标':<4} {'名称':<15} {'类型':<6}")
            print("-" * 35)
            for cat in income_cats:
                print(f"{cat.id:<5} {cat.icon:<4} {cat.name:<15} 收入")
            
            # 支出分类
            expense_cats = self.category_service.get_expense_categories(self.get_current_user_id())
            print(f"\n【支出分类】 ({len(expense_cats)}个)")
            print(SUB_MENU_SEPARATOR)
            print(f"{'ID':<5} {'图标':<4} {'名称':<15} {'类型':<6}")
            print("-" * 35)
            for cat in expense_cats:
                print(f"{cat.id:<5} {cat.icon:<4} {cat.name:<15} 支出")
                
        except Exception as e:
            print_error(f"获取分类时出错: {str(e)}")
        
        pause()
    
    def _add_category(self):
        """
        添加自定义分类
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【添加自定义分类】")
        print(MENU_SEPARATOR)
        
        # 选择类型
        print("\n请选择分类类型:")
        print("  1. 收入分类")
        print("  2. 支出分类")
        type_choice = get_input_int("请选择 (1-2): ", min_value=1, max_value=2)
        
        if not type_choice:
            return
        
        trans_type = TRANSACTION_TYPE_INCOME if type_choice == 1 else TRANSACTION_TYPE_EXPENSE
        type_name = "收入" if type_choice == 1 else "支出"
        
        # 输入名称
        name = get_input(f"{type_name}分类名称: ")
        if not name:
            return
        
        # 输入图标
        icon = get_input("分类图标 (emoji, 可选): ", allow_empty=True)
        if not icon:
            icon = "📁"
        
        # 输入描述
        description = get_input("分类描述 (可选): ", allow_empty=True)
        
        try:
            category = self.category_service.create_category(
                name=name,
                category_type=trans_type,
                user_id=self.get_current_user_id(),
                icon=icon,
                description=description or None
            )
            
            print_success(f"{type_name}分类 '{name}' 添加成功！")
            
        except ValueError as e:
            print_error(str(e))
        except Exception as e:
            print_error(f"添加分类时出错: {str(e)}")
        
        pause()
    
    def _edit_category(self):
        """
        编辑分类
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【编辑分类】")
        print(MENU_SEPARATOR)
        
        cat_id = get_input_int("请输入分类ID: ")
        if not cat_id:
            pause()
            return
        
        try:
            category = self.category_service.get_category_by_id(cat_id)
            
            if not category or category.user_id != self.get_current_user_id():
                print_warning("未找到该分类或无权限编辑")
                pause()
                return
            
            # 显示当前信息
            print(f"\n当前分类信息:")
            print(f"  ID: {category.id}")
            print(f"  名称: {category.icon} {category.name}")
            print(f"  类型: {'收入' if category.type == TRANSACTION_TYPE_INCOME else '支出'}")
            print(f"  描述: {category.description or '无'}")
            
            print("\n修改字段 (留空保持原值):")
            
            # 名称
            new_name = get_input(f"新名称 ({category.name}): ", allow_empty=True)
            
            # 图标
            new_icon = get_input(f"新图标 ({category.icon}): ", allow_empty=True)
            
            # 描述
            new_desc = get_input(f"新描述 ({category.description or '无'}): ", allow_empty=True)
            
            updates = {}
            if new_name:
                updates['name'] = new_name
            if new_icon:
                updates['icon'] = new_icon
            if new_desc:
                updates['description'] = new_desc
            
            if updates:
                updated = self.category_service.update_category(
                    category.id,
                    self.get_current_user_id(),
                    **updates
                )
                if updated:
                    print_success("分类更新成功！")
                else:
                    print_error("分类更新失败")
            else:
                print_info("没有需要更新的字段")
                
        except ValueError as e:
            print_error(str(e))
        except Exception as e:
            print_error(f"编辑分类时出错: {str(e)}")
        
        pause()
    
    def _delete_category(self):
        """
        删除分类
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【删除分类】")
        print(MENU_SEPARATOR)
        
        cat_id = get_input_int("请输入分类ID: ")
        if not cat_id:
            pause()
            return
        
        try:
            category = self.category_service.get_category_by_id(cat_id)
            
            if not category or category.user_id != self.get_current_user_id():
                print_warning("未找到该分类或无权限删除")
                pause()
                return
            
            # 检查是否有关联的交易记录
            transactions = self.transaction_service.search_transactions(
                user_id=self.get_current_user_id(),
                category_id=cat_id
            )
            
            if transactions:
                print_warning(f"该分类下有 {len(transactions)} 条交易记录，无法删除")
                pause()
                return
            
            # 显示信息
            print(f"\n分类信息:")
            print(f"  ID: {category.id}")
            print(f"  名称: {category.icon} {category.name}")
            print(f"  类型: {'收入' if category.type == TRANSACTION_TYPE_INCOME else '支出'}")
            
            confirm = get_input("\n确认删除？(y/n): ").strip().lower()
            
            if confirm == 'y':
                deleted = self.category_service.delete_category(
                    category.id,
                    self.get_current_user_id()
                )
                if deleted:
                    print_success("分类删除成功！")
                else:
                    print_error("分类删除失败")
            else:
                print_info("已取消删除")
                
        except Exception as e:
            print_error(f"删除分类时出错: {str(e)}")
        
        pause()
    
    # ==================== 预算管理功能实现 ====================
    def _view_budgets(self):
        """
        查看当前预算
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【当前预算】")
        print(MENU_SEPARATOR)
        
        current_date = date.today()
        
        year = get_input_int(f"年份 (默认 {current_date.year}): ", 
                             min_value=2000, max_value=current_date.year + 10)
        if not year:
            year = current_date.year
        
        month = get_input_int(f"月份 (默认 {current_date.month}, 输入0查看全年): ", min_value=0, max_value=12)
        if month is None:
            month = current_date.month
        
        try:
            if month == 0:
                # 查看全年预算
                budgets = self.budget_service.get_yearly_budgets(
                    user_id=self.get_current_user_id(),
                    year=year
                )
                title = f"{year}年预算列表"
            else:
                # 查看月度预算
                budgets = self.budget_service.get_monthly_budgets(
                    user_id=self.get_current_user_id(),
                    year=year,
                    month=month
                )
                title = f"{year}年{month}月预算列表"
            
            if not budgets:
                print_warning("没有设置预算")
                pause()
                return
            
            print(f"\n{title}")
            print(SUB_MENU_SEPARATOR)
            print(f"{'ID':<5} {'类型':<10} {'分类':<10} {'预算金额':<12} {'已使用':<12} {'使用率':<8}")
            print("-" * 65)
            
            for budget in budgets:
                # 计算使用情况
                usage = self.budget_service.calculate_budget_usage(budget)
                
                if budget.category:
                    cat_name = budget.category.name
                    budget_type = "分类预算"
                else:
                    cat_name = "总预算"
                    budget_type = "月度总预算" if budget.month else "年度总预算"
                
                used_amount = usage.get('used_amount', 0)
                percentage = usage.get('percentage', 0)
                percentage_str = f"{percentage:.1f}%"
                
                # 根据使用率显示颜色
                if percentage >= BUDGET_CRITICAL_THRESHOLD:
                    percentage_str = f"{COLOR_RED}{percentage_str}{COLOR_END}"
                elif percentage >= BUDGET_WARNING_THRESHOLD:
                    percentage_str = f"{COLOR_YELLOW}{percentage_str}{COLOR_END}"
                
                print(f"{budget.id:<5} {budget_type:<10} {cat_name:<10} "
                      f"{budget.amount:<12.2f} {used_amount:<12.2f} {percentage_str}")
                
        except Exception as e:
            print_error(f"获取预算时出错: {str(e)}")
        
        pause()
    
    def _add_monthly_budget(self):
        """
        设置月度总预算
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【设置月度总预算】")
        print(MENU_SEPARATOR)
        
        current_date = date.today()
        
        year = get_input_int(f"年份 (默认 {current_date.year}): ", 
                             min_value=2000, max_value=current_date.year + 10)
        if not year:
            year = current_date.year
        
        month = get_input_int(f"月份 (默认 {current_date.month}): ", min_value=1, max_value=12)
        if not month:
            month = current_date.month
        
        amount = get_input_float("预算金额: ", min_value=0.01)
        if not amount:
            return
        
        try:
            # 检查是否已存在
            existing = self.budget_service.get_monthly_budgets(
                user_id=self.get_current_user_id(),
                year=year,
                month=month
            )
            
            # 查找总预算
            total_budget = None
            for b in existing:
                if not b.category_id:
                    total_budget = b
                    break
            
            if total_budget:
                print_warning(f"{year}年{month}月已设置总预算: {total_budget.amount} 元")
                update = get_input("是否更新？(y/n): ").strip().lower()
                if update == 'y':
                    updated = self.budget_service.update_budget(
                        total_budget.id,
                        self.get_current_user_id(),
                        amount=amount
                    )
                    if updated:
                        print_success("预算更新成功！")
                    else:
                        print_error("预算更新失败")
                else:
                    print_info("已取消")
            else:
                # 创建新预算
                budget = self.budget_service.create_budget(
                    user_id=self.get_current_user_id(),
                    amount=amount,
                    year=year,
                    month=month
                )
                print_success(f"{year}年{month}月总预算设置成功: {amount} 元")
                
        except ValueError as e:
            print_error(str(e))
        except Exception as e:
            print_error(f"设置预算时出错: {str(e)}")
        
        pause()
    
    def _add_category_budget(self):
        """
        设置分类预算
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【设置分类预算】")
        print(MENU_SEPARATOR)
        
        current_date = date.today()
        
        # 获取支出分类
        categories = self.category_service.get_expense_categories(self.get_current_user_id())
        
        if not categories:
            print_warning("没有可用的支出分类")
            pause()
            return
        
        print("\n【支出分类列表】")
        for i, cat in enumerate(categories, 1):
            print(f"  {i}. {cat.icon} {cat.name}")
        
        cat_choice = get_input_int("请选择分类: ", min_value=1, max_value=len(categories))
        if not cat_choice:
            pause()
            return
        
        selected_category = categories[cat_choice - 1]
        
        year = get_input_int(f"年份 (默认 {current_date.year}): ", 
                             min_value=2000, max_value=current_date.year + 10)
        if not year:
            year = current_date.year
        
        month = get_input_int(f"月份 (默认 {current_date.month}): ", min_value=1, max_value=12)
        if not month:
            month = current_date.month
        
        amount = get_input_float("预算金额: ", min_value=0.01)
        if not amount:
            pause()
            return
        
        try:
            # 检查是否已存在
            existing = self.budget_service.get_category_budget(
                user_id=self.get_current_user_id(),
                category_id=selected_category.id,
                year=year,
                month=month
            )
            
            if existing:
                print_warning(f"{year}年{month}月 {selected_category.name} 已设置预算: {existing.amount} 元")
                update = get_input("是否更新？(y/n): ").strip().lower()
                if update == 'y':
                    updated = self.budget_service.update_budget(
                        existing.id,
                        self.get_current_user_id(),
                        amount=amount
                    )
                    if updated:
                        print_success("预算更新成功！")
                    else:
                        print_error("预算更新失败")
                else:
                    print_info("已取消")
            else:
                # 创建新预算
                budget = self.budget_service.create_budget(
                    user_id=self.get_current_user_id(),
                    amount=amount,
                    year=year,
                    month=month,
                    category_id=selected_category.id
                )
                print_success(f"{year}年{month}月 {selected_category.name} 预算设置成功: {amount} 元")
                
        except ValueError as e:
            print_error(str(e))
        except Exception as e:
            print_error(f"设置预算时出错: {str(e)}")
        
        pause()
    
    def _edit_budget(self):
        """
        编辑预算
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【编辑预算】")
        print(MENU_SEPARATOR)
        
        budget_id = get_input_int("请输入预算ID: ")
        if not budget_id:
            pause()
            return
        
        try:
            budget = self.budget_service.get_budget_by_id(budget_id, self.get_current_user_id())
            
            if not budget:
                print_warning("未找到该预算")
                pause()
                return
            
            # 显示当前信息
            cat_name = budget.category.name if budget.category else "总预算"
            print(f"\n当前预算信息:")
            print(f"  ID: {budget.id}")
            print(f"  分类: {cat_name}")
            print(f"  时间: {budget.year}年{budget.month or '全年'}月")
            print(f"  预算金额: {budget.amount:.2f} 元")
            
            new_amount = get_input_float(f"新预算金额 ({budget.amount}): ", min_value=0.01)
            
            if new_amount:
                updated = self.budget_service.update_budget(
                    budget.id,
                    self.get_current_user_id(),
                    amount=new_amount
                )
                if updated:
                    print_success("预算更新成功！")
                else:
                    print_error("预算更新失败")
            else:
                print_info("没有需要更新的字段")
                
        except Exception as e:
            print_error(f"编辑预算时出错: {str(e)}")
        
        pause()
    
    def _delete_budget(self):
        """
        删除预算
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【删除预算】")
        print(MENU_SEPARATOR)
        
        budget_id = get_input_int("请输入预算ID: ")
        if not budget_id:
            pause()
            return
        
        try:
            budget = self.budget_service.get_budget_by_id(budget_id, self.get_current_user_id())
            
            if not budget:
                print_warning("未找到该预算")
                pause()
                return
            
            cat_name = budget.category.name if budget.category else "总预算"
            print(f"\n预算信息:")
            print(f"  ID: {budget.id}")
            print(f"  分类: {cat_name}")
            print(f"  时间: {budget.year}年{budget.month or '全年'}月")
            print(f"  预算金额: {budget.amount:.2f} 元")
            
            confirm = get_input("\n确认删除？(y/n): ").strip().lower()
            
            if confirm == 'y':
                deleted = self.budget_service.delete_budget(
                    budget.id,
                    self.get_current_user_id()
                )
                if deleted:
                    print_success("预算删除成功！")
                else:
                    print_error("预算删除失败")
            else:
                print_info("已取消删除")
                
        except Exception as e:
            print_error(f"删除预算时出错: {str(e)}")
        
        pause()
    
    def _check_budget_alerts(self):
        """
        检查预算提醒
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【预算提醒检查】")
        print(MENU_SEPARATOR)
        
        current_date = date.today()
        
        try:
            alerts = self.budget_service.check_budget_alerts(
                user_id=self.get_current_user_id(),
                year=current_date.year,
                month=current_date.month
            )
            
            if not alerts:
                print_success("当前没有预算提醒，一切正常！")
            else:
                print(f"\n发现 {len(alerts)} 条预算提醒:")
                print(SUB_MENU_SEPARATOR)
                
                for alert in alerts:
                    if alert['level'] == 'warning':
                        print_warning(f"  ⚠️  {alert['message']}")
                    elif alert['level'] == 'critical':
                        print_error(f"  ❌ {alert['message']}")
                
        except Exception as e:
            print_error(f"检查预算提醒时出错: {str(e)}")
        
        pause()
    
    # ==================== 统计分析功能实现 ====================
    def _monthly_statistics(self):
        """
        月度统计详情
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【月度统计详情】")
        print(MENU_SEPARATOR)
        
        current_date = date.today()
        
        year = get_input_int(f"年份 (默认 {current_date.year}): ", 
                             min_value=2000, max_value=current_date.year + 10)
        if not year:
            year = current_date.year
        
        month = get_input_int(f"月份 (默认 {current_date.month}): ", min_value=1, max_value=12)
        if not month:
            month = current_date.month
        
        try:
            stats = self.statistics_service.get_monthly_stats(
                user_id=self.get_current_user_id(),
                year=year,
                month=month
            )
            
            if not stats:
                print_warning("没有找到该月的统计数据")
                pause()
                return
            
            # 显示统计摘要
            print(f"\n{year}年{month}月统计详情")
            print(SUB_MENU_SEPARATOR)
            print(f"【收入汇总】")
            print(f"  总收入: {stats['income']['total']:.2f} 元")
            print(f"  交易笔数: {stats['income']['count']} 笔")
            
            print(f"\n【支出汇总】")
            print(f"  总支出: {stats['expense']['total']:.2f} 元")
            print(f"  交易笔数: {stats['expense']['count']} 笔")
            
            print(f"\n【结余】")
            print(f"  净结余: {stats['balance']:.2f} 元")
            print(f"  总交易笔数: {stats['total_count']} 笔")
            
            # 分类排行
            if stats['category_ranking']:
                print(f"\n【支出分类排行】")
                print(SUB_MENU_SEPARATOR)
                print(f"{'排名':<5} {'分类':<12} {'金额':<12} {'占比':<8}")
                print("-" * 45)
                for i, item in enumerate(stats['category_ranking'], 1):
                    percentage = (item['amount'] / stats['expense']['total'] * 100) if stats['expense']['total'] > 0 else 0
                    print(f"{i:<5} {item['category_name']:<12} {item['amount']:<12.2f} {percentage:.1f}%")
            
            # 每日统计
            if stats['daily_stats']:
                print(f"\n【每日支出统计】")
                print(SUB_MENU_SEPARATOR)
                print(f"{'日期':<12} {'支出金额':<12} {'笔数':<5}")
                print("-" * 32)
                for daily in stats['daily_stats']:
                    print(f"{daily['date']:<12} {daily['expense']:<12.2f} {daily['count']:<5}")
            
        except Exception as e:
            print_error(f"获取月度统计时出错: {str(e)}")
        
        pause()
    
    def _yearly_statistics(self):
        """
        年度统计详情
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【年度统计详情】")
        print(MENU_SEPARATOR)
        
        current_date = date.today()
        
        year = get_input_int(f"年份 (默认 {current_date.year}): ", 
                             min_value=2000, max_value=current_date.year + 10)
        if not year:
            year = current_date.year
        
        try:
            stats = self.statistics_service.get_yearly_stats(
                user_id=self.get_current_user_id(),
                year=year
            )
            
            if not stats:
                print_warning("没有找到该年的统计数据")
                pause()
                return
            
            # 显示统计摘要
            print(f"\n{year}年统计详情")
            print(SUB_MENU_SEPARATOR)
            print(f"【收入汇总】")
            print(f"  总收入: {stats['income']['total']:.2f} 元")
            print(f"  交易笔数: {stats['income']['count']} 笔")
            print(f"  月均收入: {stats['income']['monthly_average']:.2f} 元")
            
            print(f"\n【支出汇总】")
            print(f"  总支出: {stats['expense']['total']:.2f} 元")
            print(f"  交易笔数: {stats['expense']['count']} 笔")
            print(f"  月均支出: {stats['expense']['monthly_average']:.2f} 元")
            
            print(f"\n【结余】")
            print(f"  净结余: {stats['balance']:.2f} 元")
            print(f"  储蓄率: {stats['savings_rate']:.1f}%")
            print(f"  总交易笔数: {stats['total_count']} 笔")
            
            # 月度明细
            if stats['monthly_detail']:
                print(f"\n【月度明细】")
                print(SUB_MENU_SEPARATOR)
                print(f"{'月份':<6} {'收入':<12} {'支出':<12} {'结余':<12}")
                print("-" * 48)
                for monthly in stats['monthly_detail']:
                    balance = monthly['income'] - monthly['expense']
                    print(f"{monthly['month']}月    {monthly['income']:<12.2f} "
                          f"{monthly['expense']:<12.2f} {balance:<12.2f}")
            
            # TOP10分类
            if stats['top_categories']:
                print(f"\n【TOP10支出分类】")
                print(SUB_MENU_SEPARATOR)
                print(f"{'排名':<5} {'分类':<12} {'金额':<12} {'占比':<8}")
                print("-" * 45)
                for i, item in enumerate(stats['top_categories'], 1):
                    percentage = (item['amount'] / stats['expense']['total'] * 100) if stats['expense']['total'] > 0 else 0
                    print(f"{i:<5} {item['category_name']:<12} {item['amount']:<12.2f} {percentage:.1f}%")
            
        except Exception as e:
            print_error(f"获取年度统计时出错: {str(e)}")
        
        pause()
    
    def _trend_analysis(self):
        """
        消费趋势分析
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【消费趋势分析】")
        print(MENU_SEPARATOR)
        
        months = get_input_int("分析最近多少个月的数据 (默认12): ", min_value=3, max_value=36)
        if not months:
            months = 12
        
        try:
            trend = self.statistics_service.get_trend_analysis(
                user_id=self.get_current_user_id(),
                months=months
            )
            
            if not trend:
                print_warning("没有足够的历史数据进行趋势分析")
                pause()
                return
            
            print(f"\n最近 {months} 个月消费趋势分析")
            print(SUB_MENU_SEPARATOR)
            
            print(f"【总体趋势】")
            print(f"  分析周期: {trend['period_start']} 至 {trend['period_end']}")
            print(f"  总支出: {trend['total_expense']:.2f} 元")
            print(f"  月均支出: {trend['monthly_average']:.2f} 元")
            print(f"  环比增长率: {trend['trend_percentage']:.1f}%")
            
            if trend['trend_percentage'] > 0:
                print_warning(f"  趋势: 支出呈上升趋势 ({trend['trend']})")
            elif trend['trend_percentage'] < 0:
                print_success(f"  趋势: 支出呈下降趋势 ({trend['trend']})")
            else:
                print_info(f"  趋势: 支出保持稳定 ({trend['trend']})")
            
            # 峰值分析
            if trend['peak_analysis']:
                peak = trend['peak_analysis']
                print(f"\n【峰值分析】")
                print(f"  最高支出月份: {peak['peak_month']} 月")
                print(f"  最高支出金额: {peak['peak_amount']:.2f} 元")
                print(f"  最低支出月份: {peak['valley_month']} 月")
                print(f"  最低支出金额: {peak['valley_amount']:.2f} 元")
            
            # 月度趋势
            if trend['monthly_trend']:
                print(f"\n【月度趋势】")
                print(SUB_MENU_SEPARATOR)
                print(f"{'月份':<8} {'支出':<12} {'环比':<10}")
                print("-" * 35)
                for item in trend['monthly_trend']:
                    growth_str = f"{item['growth_rate']:.1f}%" if item['growth_rate'] is not None else "-"
                    print(f"{item['month']:<8} {item['expense']:<12.2f} {growth_str:<10}")
            
        except Exception as e:
            print_error(f"趋势分析时出错: {str(e)}")
        
        pause()
    
    def _category_analysis(self):
        """
        分类占比分析
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【分类占比分析】")
        print(MENU_SEPARATOR)
        
        current_date = date.today()
        
        year = get_input_int(f"年份 (默认 {current_date.year}): ", 
                             min_value=2000, max_value=current_date.year + 10)
        if not year:
            year = current_date.year
        
        month = get_input_int(f"月份 (默认 {current_date.month}, 输入0查看全年): ", min_value=0, max_value=12)
        if month is None:
            month = current_date.month
        
        try:
            if month == 0:
                # 全年分析
                analysis = self.statistics_service.get_category_analysis(
                    user_id=self.get_current_user_id(),
                    year=year
                )
                title = f"{year}年分类占比分析"
            else:
                # 月度分析
                analysis = self.statistics_service.get_category_analysis(
                    user_id=self.get_current_user_id(),
                    year=year,
                    month=month
                )
                title = f"{year}年{month}月分类占比分析"
            
            if not analysis:
                print_warning("没有找到分类统计数据")
                pause()
                return
            
            print(f"\n{title}")
            print(SUB_MENU_SEPARATOR)
            
            # 支出分类占比
            if analysis['expense']:
                total = analysis['expense']['total']
                print(f"【支出分类占比】(总计: {total:.2f} 元)")
                print(SUB_MENU_SEPARATOR)
                print(f"{'排名':<5} {'分类':<12} {'金额':<12} {'占比':<8} {'累计占比'}")
                print("-" * 55)
                
                cumulative = 0
                for i, item in enumerate(analysis['expense']['categories'], 1):
                    percentage = item['percentage']
                    cumulative += percentage
                    print(f"{i:<5} {item['category_name']:<12} {item['amount']:<12.2f} "
                          f"{percentage:.1f}%   {cumulative:.1f}%")
            
            # 收入分类占比
            if analysis['income'] and analysis['income']['categories']:
                total = analysis['income']['total']
                print(f"\n【收入分类占比】(总计: {total:.2f} 元)")
                print(SUB_MENU_SEPARATOR)
                print(f"{'排名':<5} {'分类':<12} {'金额':<12} {'占比':<8}")
                print("-" * 45)
                
                for i, item in enumerate(analysis['income']['categories'], 1):
                    print(f"{i:<5} {item['category_name']:<12} {item['amount']:<12.2f} {item['percentage']:.1f}%")
            
        except Exception as e:
            print_error(f"分类分析时出错: {str(e)}")
        
        pause()
    
    # ==================== 检索功能实现 ====================
    def _display_search_results(self, transactions, keyword: str):
        """
        显示搜索结果
        """
        if not transactions:
            print_warning(f"没有找到匹配的账单记录 (关键词: {keyword})")
            pause()
            return
        
        self._display_transactions(transactions, f"搜索结果 (共 {len(transactions)} 条)")
        pause()
    
    def _search_by_keyword(self):
        """
        按关键词搜索
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【按关键词搜索】")
        print(MENU_SEPARATOR)
        
        keyword = get_input("请输入搜索关键词: ")
        if not keyword:
            return
        
        try:
            transactions = self.transaction_service.search_transactions(
                user_id=self.get_current_user_id(),
                keyword=keyword
            )
            self._display_search_results(transactions, keyword)
            
        except Exception as e:
            print_error(f"搜索时出错: {str(e)}")
            pause()
    
    def _search_by_date(self):
        """
        按日期范围搜索
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【按日期范围搜索】")
        print(MENU_SEPARATOR)
        
        print("开始日期 (YYYY-MM-DD):")
        start_date = get_input_date("开始日期: ")
        if not start_date:
            return
        
        print("\n结束日期 (YYYY-MM-DD):")
        end_date = get_input_date("结束日期: ")
        if not end_date:
            return
        
        try:
            transactions = self.transaction_service.search_transactions(
                user_id=self.get_current_user_id(),
                start_date=start_date,
                end_date=end_date
            )
            keyword = f"{start_date} 至 {end_date}"
            self._display_search_results(transactions, keyword)
            
        except Exception as e:
            print_error(f"搜索时出错: {str(e)}")
            pause()
    
    def _search_by_amount(self):
        """
        按金额范围搜索
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【按金额范围搜索】")
        print(MENU_SEPARATOR)
        
        min_amount = get_input_float("最小金额 (留空不限制): ", min_value=0.01)
        max_amount = get_input_float("最大金额 (留空不限制): ", min_value=0.01)
        
        if min_amount is None and max_amount is None:
            print_warning("至少需要输入一个金额条件")
            pause()
            return
        
        try:
            transactions = self.transaction_service.search_transactions(
                user_id=self.get_current_user_id(),
                min_amount=min_amount,
                max_amount=max_amount
            )
            
            keyword = ""
            if min_amount:
                keyword += f">={min_amount}"
            if max_amount:
                if keyword:
                    keyword += " 且 "
                keyword += f"<={max_amount}"
            
            self._display_search_results(transactions, keyword)
            
        except Exception as e:
            print_error(f"搜索时出错: {str(e)}")
            pause()
    
    def _search_by_category(self):
        """
        按分类搜索
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【按分类搜索】")
        print(MENU_SEPARATOR)
        
        # 选择类型
        print("\n请选择类型:")
        print("  1. 收入")
        print("  2. 支出")
        type_choice = get_input_int("请选择 (1-2): ", min_value=1, max_value=2)
        
        if not type_choice:
            return
        
        if type_choice == 1:
            categories = self.category_service.get_income_categories(self.get_current_user_id())
            type_name = "收入"
        else:
            categories = self.category_service.get_expense_categories(self.get_current_user_id())
            type_name = "支出"
        
        if not categories:
            print_warning(f"没有可用的{type_name}分类")
            pause()
            return
        
        print(f"\n【{type_name}分类列表】")
        for i, cat in enumerate(categories, 1):
            print(f"  {i}. {cat.icon} {cat.name}")
        
        cat_choice = get_input_int("请选择分类: ", min_value=1, max_value=len(categories))
        if not cat_choice:
            return
        
        selected_category = categories[cat_choice - 1]
        
        try:
            transactions = self.transaction_service.search_transactions(
                user_id=self.get_current_user_id(),
                category_id=selected_category.id
            )
            self._display_search_results(transactions, selected_category.name)
            
        except Exception as e:
            print_error(f"搜索时出错: {str(e)}")
            pause()
    
    def _advanced_search(self):
        """
        高级组合搜索
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【高级组合搜索】")
        print(MENU_SEPARATOR)
        print("请输入搜索条件 (留空则不限制):")
        print(SUB_MENU_SEPARATOR)
        
        keyword = get_input("关键词: ", allow_empty=True)
        start_date = get_input_date("开始日期 (YYYY-MM-DD): ")
        end_date = get_input_date("结束日期 (YYYY-MM-DD): ")
        min_amount = get_input_float("最小金额: ", min_value=0.01)
        max_amount = get_input_float("最大金额: ", min_value=0.01)
        
        # 交易类型
        print("\n交易类型 (留空则全部):")
        print("  1. 仅收入")
        print("  2. 仅支出")
        type_choice = get_input_int("请选择 (留空不限制): ", min_value=1, max_value=2)
        
        trans_type = None
        if type_choice == 1:
            trans_type = TRANSACTION_TYPE_INCOME
        elif type_choice == 2:
            trans_type = TRANSACTION_TYPE_EXPENSE
        
        # 检查是否有条件
        if not any([keyword, start_date, end_date, min_amount, max_amount, trans_type]):
            print_warning("至少需要输入一个搜索条件")
            pause()
            return
        
        try:
            transactions = self.transaction_service.search_transactions(
                user_id=self.get_current_user_id(),
                keyword=keyword or None,
                start_date=start_date,
                end_date=end_date,
                min_amount=min_amount,
                max_amount=max_amount,
                trans_type=trans_type
            )
            self._display_search_results(transactions, "高级搜索")
            
        except Exception as e:
            print_error(f"搜索时出错: {str(e)}")
            pause()
    
    # ==================== 图表功能实现 ====================
    def _create_monthly_chart(self):
        """
        创建月度收支对比图
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【月度收支对比图】")
        print(MENU_SEPARATOR)
        
        current_date = date.today()
        
        year = get_input_int(f"年份 (默认 {current_date.year}): ", 
                             min_value=2000, max_value=current_date.year + 10)
        if not year:
            year = current_date.year
        
        try:
            print_info("正在生成图表...")
            
            # 获取统计数据
            stats = self.statistics_service.get_yearly_stats(
                user_id=self.get_current_user_id(),
                year=year
            )
            
            if not stats or not stats['monthly_detail']:
                print_warning("没有足够的数据生成图表")
                pause()
                return
            
            # 准备图表数据
            months = [f"{m['month']}月" for m in stats['monthly_detail']]
            incomes = [m['income'] for m in stats['monthly_detail']]
            expenses = [m['expense'] for m in stats['monthly_detail']]
            
            # 生成柱状图
            chart_path = self.chart_service.create_bar_chart(
                title=f"{year}年月度收支对比",
                x_labels=months,
                y_values={
                    '收入': incomes,
                    '支出': expenses
                },
                x_label='月份',
                y_label='金额 (元)',
                save_to_file=True
            )
            
            if chart_path:
                print_success(f"图表已生成: {chart_path}")
            else:
                print_warning("图表生成失败")
            
        except Exception as e:
            print_error(f"生成图表时出错: {str(e)}")
        
        pause()
    
    def _create_category_pie_chart(self):
        """
        创建分类占比饼图
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【分类占比饼图】")
        print(MENU_SEPARATOR)
        
        current_date = date.today()
        
        year = get_input_int(f"年份 (默认 {current_date.year}): ", 
                             min_value=2000, max_value=current_date.year + 10)
        if not year:
            year = current_date.year
        
        month = get_input_int(f"月份 (默认 {current_date.month}, 输入0查看全年): ", min_value=0, max_value=12)
        if month is None:
            month = current_date.month
        
        try:
            print_info("正在生成图表...")
            
            # 获取分类分析数据
            if month == 0:
                analysis = self.statistics_service.get_category_analysis(
                    user_id=self.get_current_user_id(),
                    year=year
                )
                title = f"{year}年支出分类占比"
            else:
                analysis = self.statistics_service.get_category_analysis(
                    user_id=self.get_current_user_id(),
                    year=year,
                    month=month
                )
                title = f"{year}年{month}月支出分类占比"
            
            if not analysis or not analysis['expense'] or not analysis['expense']['categories']:
                print_warning("没有足够的数据生成图表")
                pause()
                return
            
            # 准备图表数据
            labels = [c['category_name'] for c in analysis['expense']['categories']]
            sizes = [c['amount'] for c in analysis['expense']['categories']]
            
            # 生成饼图
            chart_path = self.chart_service.create_pie_chart(
                title=title,
                labels=labels,
                sizes=sizes,
                save_to_file=True
            )
            
            if chart_path:
                print_success(f"图表已生成: {chart_path}")
            else:
                print_warning("图表生成失败")
            
        except Exception as e:
            print_error(f"生成图表时出错: {str(e)}")
        
        pause()
    
    def _create_trend_chart(self):
        """
        创建消费趋势折线图
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【消费趋势折线图】")
        print(MENU_SEPARATOR)
        
        months = get_input_int("分析最近多少个月的数据 (默认12): ", min_value=3, max_value=36)
        if not months:
            months = 12
        
        try:
            print_info("正在生成图表...")
            
            # 获取趋势分析数据
            trend = self.statistics_service.get_trend_analysis(
                user_id=self.get_current_user_id(),
                months=months
            )
            
            if not trend or not trend['monthly_trend']:
                print_warning("没有足够的数据生成图表")
                pause()
                return
            
            # 准备图表数据
            labels = [m['month'] for m in trend['monthly_trend']]
            values = [m['expense'] for m in trend['monthly_trend']]
            
            # 生成折线图
            chart_path = self.chart_service.create_line_chart(
                title=f"最近 {months} 个月消费趋势",
                x_labels=labels,
                y_values={'支出': values},
                x_label='月份',
                y_label='金额 (元)',
                save_to_file=True
            )
            
            if chart_path:
                print_success(f"图表已生成: {chart_path}")
            else:
                print_warning("图表生成失败")
            
        except Exception as e:
            print_error(f"生成图表时出错: {str(e)}")
        
        pause()
    
    def _create_daily_chart(self):
        """
        创建每日消费柱状图
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【每日消费柱状图】")
        print(MENU_SEPARATOR)
        
        current_date = date.today()
        
        year = get_input_int(f"年份 (默认 {current_date.year}): ", 
                             min_value=2000, max_value=current_date.year + 10)
        if not year:
            year = current_date.year
        
        month = get_input_int(f"月份 (默认 {current_date.month}): ", min_value=1, max_value=12)
        if not month:
            month = current_date.month
        
        try:
            print_info("正在生成图表...")
            
            # 获取月度统计数据
            stats = self.statistics_service.get_monthly_stats(
                user_id=self.get_current_user_id(),
                year=year,
                month=month
            )
            
            if not stats or not stats['daily_stats']:
                print_warning("没有足够的数据生成图表")
                pause()
                return
            
            # 准备图表数据
            labels = [d['date'].split('-')[2] + '日' for d in stats['daily_stats']]
            expenses = [d['expense'] for d in stats['daily_stats']]
            
            # 生成柱状图
            chart_path = self.chart_service.create_bar_chart(
                title=f"{year}年{month}月每日消费",
                x_labels=labels,
                y_values={'支出': expenses},
                x_label='日期',
                y_label='金额 (元)',
                save_to_file=True
            )
            
            if chart_path:
                print_success(f"图表已生成: {chart_path}")
            else:
                print_warning("图表生成失败")
            
        except Exception as e:
            print_error(f"生成图表时出错: {str(e)}")
        
        pause()
    
    # ==================== 备份恢复功能实现 ====================
    def _create_backup(self):
        """
        创建数据备份
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【创建数据备份】")
        print(MENU_SEPARATOR)
        
        if self.is_admin():
            print("\n备份选项:")
            print("  1. 备份当前用户数据")
            print("  2. 备份所有用户数据 (全量备份)")
            choice = get_input_int("请选择 (1-2): ", min_value=1, max_value=2)
            
            if choice == 2:
                try:
                    print_info("正在创建全量备份...")
                    backup_file = self.backup_service.create_backup(include_all=True)
                    print_success(f"全量备份创建成功: {backup_file}")
                    pause()
                    return
                except Exception as e:
                    print_error(f"创建备份时出错: {str(e)}")
                    pause()
                    return
        
        # 备份当前用户数据
        try:
            print_info("正在创建数据备份...")
            backup_file = self.backup_service.create_backup(
                user_id=self.get_current_user_id()
            )
            print_success(f"备份创建成功: {backup_file}")
            
        except Exception as e:
            print_error(f"创建备份时出错: {str(e)}")
        
        pause()
    
    def _restore_backup(self):
        """
        从备份恢复数据
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【从备份恢复数据】")
        print(MENU_SEPARATOR)
        
        # 列出备份文件
        try:
            backups = self.backup_service.list_backups()
            
            if not backups:
                print_warning("没有找到备份文件")
                pause()
                return
            
            print(f"\n可用的备份文件 ({len(backups)} 个):")
            print(SUB_MENU_SEPARATOR)
            for i, backup in enumerate(backups, 1):
                print(f"  {i}. {backup['filename']}")
                print(f"     创建时间: {backup['created_at']}")
                print(f"     文件大小: {backup['size']} bytes")
            
            choice = get_input_int("请选择要恢复的备份 (输入序号): ", min_value=1, max_value=len(backups))
            if not choice:
                return
            
            selected_backup = backups[choice - 1]
            
            confirm = get_input(f"\n确认从备份恢复数据？这将覆盖现有数据！(y/n): ").strip().lower()
            
            if confirm == 'y':
                print_info("正在恢复数据...")
                
                if self.is_admin():
                    # 管理员可以恢复全量备份
                    restored = self.backup_service.restore_backup(selected_backup['filepath'])
                else:
                    # 普通用户只能恢复自己的数据
                    restored = self.backup_service.restore_backup(
                        selected_backup['filepath'],
                        user_id=self.get_current_user_id()
                    )
                
                if restored:
                    print_success("数据恢复成功！")
                else:
                    print_error("数据恢复失败")
            else:
                print_info("已取消恢复")
            
        except Exception as e:
            print_error(f"恢复备份时出错: {str(e)}")
        
        pause()
    
    def _list_backups(self):
        """
        查看备份列表
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【备份列表】")
        print(MENU_SEPARATOR)
        
        try:
            backups = self.backup_service.list_backups()
            
            if not backups:
                print_warning("没有找到备份文件")
                pause()
                return
            
            print(f"\n共找到 {len(backups)} 个备份文件:")
            print(SUB_MENU_SEPARATOR)
            print(f"{'序号':<5} {'文件名':<40} {'创建时间':<20} {'大小':<10}")
            print("-" * 80)
            
            for i, backup in enumerate(backups, 1):
                size_kb = backup['size'] / 1024
                print(f"{i:<5} {backup['filename']:<40} {backup['created_at']:<20} {size_kb:.1f} KB")
            
        except Exception as e:
            print_error(f"获取备份列表时出错: {str(e)}")
        
        pause()
    
    # ==================== 账户管理功能实现 ====================
    def _update_profile(self):
        """
        更新个人信息
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【更新个人信息】")
        print(MENU_SEPARATOR)
        
        print(f"\n当前信息:")
        print(f"  用户名: {self.current_user.username}")
        print(f"  真实姓名: {self.current_user.real_name or '未设置'}")
        print(f"  电子邮箱: {self.current_user.email or '未设置'}")
        
        print("\n更新字段 (留空保持原值):")
        
        new_real_name = get_input(f"新真实姓名 ({self.current_user.real_name or '未设置'}): ", allow_empty=True)
        new_email = get_input(f"新电子邮箱 ({self.current_user.email or '未设置'}): ", allow_empty=True)
        
        try:
            updates = {}
            if new_real_name:
                updates['real_name'] = new_real_name
            if new_email:
                updates['email'] = new_email
            
            if updates:
                updated = self.user_service.update_user(
                    self.get_current_user_id(),
                    **updates
                )
                
                if updated:
                    # 刷新当前用户信息
                    self.current_user = self.user_service.get_user_by_id(self.get_current_user_id())
                    print_success("个人信息更新成功！")
                else:
                    print_error("个人信息更新失败")
            else:
                print_info("没有需要更新的字段")
            
        except Exception as e:
            print_error(f"更新个人信息时出错: {str(e)}")
        
        pause()
    
    # ==================== 管理员功能实现 ====================
    def _admin_view_all_users(self):
        """
        管理员查看所有用户
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【用户列表】")
        print(MENU_SEPARATOR)
        
        try:
            users = self.user_service.get_all_users(include_inactive=True)
            
            if not users:
                print_warning("没有找到用户")
                pause()
                return
            
            print(f"\n共 {len(users)} 个用户:")
            print(SUB_MENU_SEPARATOR)
            print(f"{'ID':<5} {'用户名':<15} {'角色':<8} {'真实姓名':<10} {'状态':<8} {'邮箱'}")
            print("-" * 80)
            
            for user in users:
                role_name = "管理员" if user.role == ROLE_ADMIN else "普通用户"
                status = "活跃" if user.is_active else "禁用"
                status_color = COLOR_GREEN if user.is_active else COLOR_RED
                print(f"{user.id:<5} {user.username:<15} {role_name:<8} "
                      f"{(user.real_name or '-'):<10} "
                      f"{status_color}{status:<8}{COLOR_END} "
                      f"{(user.email or '-')}")
            
        except Exception as e:
            print_error(f"获取用户列表时出错: {str(e)}")
        
        pause()
    
    def _admin_search_users(self):
        """
        管理员搜索用户
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【搜索用户】")
        print(MENU_SEPARATOR)
        
        keyword = get_input("请输入搜索关键词 (用户名/真实姓名/邮箱): ")
        if not keyword:
            return
        
        try:
            users = self.user_service.search_users(keyword)
            
            if not users:
                print_warning(f"没有找到匹配的用户 (关键词: {keyword})")
                pause()
                return
            
            print(f"\n搜索结果 ({len(users)} 个用户):")
            print(SUB_MENU_SEPARATOR)
            print(f"{'ID':<5} {'用户名':<15} {'角色':<8} {'真实姓名':<10} {'状态':<8}")
            print("-" * 55)
            
            for user in users:
                role_name = "管理员" if user.role == ROLE_ADMIN else "普通用户"
                status = "活跃" if user.is_active else "禁用"
                status_color = COLOR_GREEN if user.is_active else COLOR_RED
                print(f"{user.id:<5} {user.username:<15} {role_name:<8} "
                      f"{(user.real_name or '-'):<10} "
                      f"{status_color}{status:<8}{COLOR_END}")
            
        except Exception as e:
            print_error(f"搜索用户时出错: {str(e)}")
        
        pause()
    
    def _admin_edit_user(self):
        """
        管理员编辑用户信息
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【编辑用户信息】")
        print(MENU_SEPARATOR)
        
        user_id = get_input_int("请输入用户ID: ")
        if not user_id:
            pause()
            return
        
        try:
            user = self.user_service.get_user_by_id(user_id)
            
            if not user:
                print_warning("未找到该用户")
                pause()
                return
            
            print(f"\n当前用户信息:")
            print(f"  ID: {user.id}")
            print(f"  用户名: {user.username}")
            print(f"  角色: {'管理员' if user.role == ROLE_ADMIN else '普通用户'}")
            print(f"  真实姓名: {user.real_name or '未设置'}")
            print(f"  电子邮箱: {user.email or '未设置'}")
            print(f"  状态: {'活跃' if user.is_active else '禁用'}")
            
            print("\n更新字段 (留空保持原值):")
            
            # 角色
            print(f"\n当前角色: {'管理员' if user.role == ROLE_ADMIN else '普通用户'}")
            print("  1. 普通用户")
            print("  2. 管理员")
            role_choice = get_input_int("请选择新角色 (留空不修改): ", min_value=1, max_value=2)
            
            new_role = None
            if role_choice == 1:
                new_role = ROLE_USER
            elif role_choice == 2:
                new_role = ROLE_ADMIN
            
            new_real_name = get_input(f"新真实姓名 ({user.real_name or '未设置'}): ", allow_empty=True)
            new_email = get_input(f"新电子邮箱 ({user.email or '未设置'}): ", allow_empty=True)
            
            updates = {}
            if new_role:
                updates['role'] = new_role
            if new_real_name:
                updates['real_name'] = new_real_name
            if new_email:
                updates['email'] = new_email
            
            if updates:
                updated = self.user_service.update_user(user_id, **updates)
                if updated:
                    print_success("用户信息更新成功！")
                else:
                    print_error("用户信息更新失败")
            else:
                print_info("没有需要更新的字段")
            
        except Exception as e:
            print_error(f"编辑用户时出错: {str(e)}")
        
        pause()
    
    def _admin_toggle_user_status(self):
        """
        管理员禁用/启用用户
        """
        clear_screen()
        show_banner()
        print(MENU_SEPARATOR)
        print("【禁用/启用用户】")
        print(MENU_SEPARATOR)
        
        user_id = get_input_int("请输入用户ID: ")
        if not user_id:
            pause()
            return
        
        try:
            user = self.user_service.get_user_by_id(user_id)
            
            if not user:
                print_warning("未找到该用户")
                pause()
                return
            
            # 不允许禁用自己
            if user.id == self.get_current_user_id():
                print_warning("不能禁用自己的账户")
                pause()
                return
            
            # 不允许禁用默认管理员
            if user.username == DEFAULT_ADMIN['username']:
                print_warning("不能禁用默认管理员账户")
                pause()
                return
            
            new_status = not user.is_active
            action = "启用" if new_status else "禁用"
            
            print(f"\n用户信息:")
            print(f"  用户名: {user.username}")
            print(f"  当前状态: {'活跃' if user.is_active else '禁用'}")
            print(f"  操作: {action}")
            
            confirm = get_input(f"\n确认{action}该用户？(y/n): ").strip().lower()
            
            if confirm == 'y':
                updated = self.user_service.update_user(user_id, is_active=new_status)
                if updated:
                    print_success(f"用户已{action}")
                else:
                    print_error("操作失败")
            else:
                print_info("已取消操作")
            
        except Exception as e:
            print_error(f"操作用户时出错: {str(e)}")
        
        pause()


# ==================== 主函数入口 ====================
def show_welcome_menu():
    """
    显示欢迎菜单
    """
    clear_screen()
    show_banner()
    print(MENU_SEPARATOR)
    print("欢迎使用个人智能账单多维度统计分析系统")
    print(MENU_SEPARATOR)
    print("\n【请选择操作】")
    print("=" * 40)
    print("  1. 用户登录")
    print("  2. 用户注册")
    print("  0. 退出系统")
    print("=" * 40)
    
    choice = get_input_int("请选择 (0-2): ", min_value=0, max_value=2)
    return choice


def main():
    """
    主函数入口
    """
    system = None
    
    try:
        # 创建系统实例
        system = BillingSystem()
        
        # 初始化系统
        system.initialize()
        
        # 主循环
        while True:
            choice = show_welcome_menu()
            
            if choice == 0:
                print_info("感谢使用，再见！")
                break
            elif choice == 1:
                # 登录
                if system.login():
                    # 显示主菜单
                    system.show_main_menu()
            elif choice == 2:
                # 注册
                system.register()
                
    except KeyboardInterrupt:
        print("\n\n程序已被用户中断")
    except Exception as e:
        print_error(f"系统运行出错: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        if system:
            system.close()


if __name__ == '__main__':
    main()
