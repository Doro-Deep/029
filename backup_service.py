# -*- coding: utf-8 -*-
"""
个人智能账单多维度统计分析系统 - 备份服务
负责数据备份、数据恢复等功能
"""

import json
import os
import shutil
from datetime import datetime
from typing import Optional, List, Dict
from sqlalchemy.orm import Session

from models import User, Category, Transaction, Budget, db_manager
from config import (
    BACKUP_DIR, BACKUP_PREFIX, BACKUP_FORMAT,
    ROLE_ADMIN, ROLE_USER,
    TRANSACTION_TYPE_INCOME, TRANSACTION_TYPE_EXPENSE
)


class BackupService:
    """
    备份服务类
    提供数据备份、数据恢复等功能
    """
    
    def __init__(self, db_session: Optional[Session] = None):
        """
        初始化备份服务
        :param db_session: 数据库会话，如果未提供则创建新会话
        """
        self.db = db_session if db_session else db_manager.get_session()
        self.backup_dir = BACKUP_DIR
        
        # 确保备份目录存在
        if not os.path.exists(self.backup_dir):
            os.makedirs(self.backup_dir)
    
    def create_backup(self, user_id: Optional[int] = None, 
                      include_all: bool = False) -> str:
        """
        创建数据备份
        :param user_id: 用户ID（可选，如果指定则只备份该用户数据）
        :param include_all: 是否备份所有数据（管理员权限）
        :return: 备份文件路径
        """
        # 生成备份文件名
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        if user_id:
            filename = f"{BACKUP_PREFIX}_user_{user_id}_{timestamp}.{BACKUP_FORMAT}"
        else:
            filename = f"{BACKUP_PREFIX}_full_{timestamp}.{BACKUP_FORMAT}"
        
        backup_path = os.path.join(self.backup_dir, filename)
        
        # 收集备份数据
        backup_data = {
            'version': '1.0',
            'created_at': datetime.now().isoformat(),
            'backup_type': 'full' if include_all else 'user',
            'data': {}
        }
        
        if include_all:
            # 备份所有用户数据（管理员功能）
            backup_data['data']['users'] = self._backup_all_users()
            backup_data['data']['categories'] = self._backup_all_categories()
            backup_data['data']['transactions'] = self._backup_all_transactions()
            backup_data['data']['budgets'] = self._backup_all_budgets()
        else:
            # 只备份指定用户数据
            if user_id is None:
                raise ValueError("必须指定用户ID或设置include_all=True")
            backup_data['data']['users'] = self._backup_user(user_id)
            backup_data['data']['categories'] = self._backup_user_categories(user_id)
            backup_data['data']['transactions'] = self._backup_user_transactions(user_id)
            backup_data['data']['budgets'] = self._backup_user_budgets(user_id)
        
        # 写入备份文件
        with open(backup_path, 'w', encoding='utf-8') as f:
            json.dump(backup_data, f, ensure_ascii=False, indent=2, default=str)
        
        return backup_path
    
    def _backup_all_users(self) -> List[dict]:
        """
        备份所有用户
        :return: 用户数据列表
        """
        users = self.db.query(User).all()
        return [self._user_to_dict(user) for user in users]
    
    def _backup_user(self, user_id: int) -> List[dict]:
        """
        备份单个用户
        :param user_id: 用户ID
        :return: 用户数据列表（只有一个元素）
        """
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise ValueError(f"用户ID {user_id} 不存在")
        return [self._user_to_dict(user)]
    
    def _backup_all_categories(self) -> List[dict]:
        """
        备份所有分类
        :return: 分类数据列表
        """
        categories = self.db.query(Category).all()
        return [self._category_to_dict(cat) for cat in categories]
    
    def _backup_user_categories(self, user_id: int) -> List[dict]:
        """
        备份用户的分类
        :param user_id: 用户ID
        :return: 分类数据列表
        """
        categories = self.db.query(Category).filter(Category.user_id == user_id).all()
        return [self._category_to_dict(cat) for cat in categories]
    
    def _backup_all_transactions(self) -> List[dict]:
        """
        备份所有交易记录
        :return: 交易记录列表
        """
        transactions = self.db.query(Transaction).all()
        return [self._transaction_to_dict(t) for t in transactions]
    
    def _backup_user_transactions(self, user_id: int) -> List[dict]:
        """
        备份用户的交易记录
        :param user_id: 用户ID
        :return: 交易记录列表
        """
        transactions = self.db.query(Transaction).filter(Transaction.user_id == user_id).all()
        return [self._transaction_to_dict(t) for t in transactions]
    
    def _backup_all_budgets(self) -> List[dict]:
        """
        备份所有预算
        :return: 预算列表
        """
        budgets = self.db.query(Budget).all()
        return [self._budget_to_dict(b) for b in budgets]
    
    def _backup_user_budgets(self, user_id: int) -> List[dict]:
        """
        备份用户的预算
        :param user_id: 用户ID
        :return: 预算列表
        """
        budgets = self.db.query(Budget).filter(Budget.user_id == user_id).all()
        return [self._budget_to_dict(b) for b in budgets]
    
    def _user_to_dict(self, user: User) -> dict:
        """
        将用户对象转换为字典
        :param user: 用户对象
        :return: 用户字典
        """
        return {
            'id': user.id,
            'username': user.username,
            'password_hash': user.password_hash,
            'role': user.role,
            'real_name': user.real_name,
            'email': user.email,
            'is_active': user.is_active,
            'created_at': user.created_at.isoformat() if user.created_at else None,
            'updated_at': user.updated_at.isoformat() if user.updated_at else None
        }
    
    def _category_to_dict(self, category: Category) -> dict:
        """
        将分类对象转换为字典
        :param category: 分类对象
        :return: 分类字典
        """
        return {
            'id': category.id,
            'name': category.name,
            'type': category.type,
            'icon': category.icon,
            'is_system': category.is_system,
            'user_id': category.user_id,
            'description': category.description,
            'created_at': category.created_at.isoformat() if category.created_at else None
        }
    
    def _transaction_to_dict(self, transaction: Transaction) -> dict:
        """
        将交易对象转换为字典
        :param transaction: 交易对象
        :return: 交易字典
        """
        return {
            'id': transaction.id,
            'amount': transaction.amount,
            'type': transaction.type,
            'description': transaction.description,
            'transaction_date': transaction.transaction_date.isoformat() if transaction.transaction_date else None,
            'user_id': transaction.user_id,
            'category_id': transaction.category_id,
            'created_at': transaction.created_at.isoformat() if transaction.created_at else None,
            'updated_at': transaction.updated_at.isoformat() if transaction.updated_at else None
        }
    
    def _budget_to_dict(self, budget: Budget) -> dict:
        """
        将预算对象转换为字典
        :param budget: 预算对象
        :return: 预算字典
        """
        return {
            'id': budget.id,
            'amount': budget.amount,
            'year': budget.year,
            'month': budget.month,
            'user_id': budget.user_id,
            'category_id': budget.category_id,
            'created_at': budget.created_at.isoformat() if budget.created_at else None,
            'updated_at': budget.updated_at.isoformat() if budget.updated_at else None
        }
    
    def restore_backup(self, backup_path: str, 
                       target_user_id: Optional[int] = None,
                       merge: bool = False) -> dict:
        """
        从备份恢复数据
        :param backup_path: 备份文件路径
        :param target_user_id: 目标用户ID（可选，用于恢复到指定用户）
        :param merge: 是否合并数据（False则先删除现有数据）
        :return: 恢复结果统计
        """
        # 检查备份文件是否存在
        if not os.path.exists(backup_path):
            raise FileNotFoundError(f"备份文件不存在: {backup_path}")
        
        # 读取备份数据
        with open(backup_path, 'r', encoding='utf-8') as f:
            backup_data = json.load(f)
        
        # 验证备份数据格式
        if 'data' not in backup_data:
            raise ValueError("无效的备份文件格式")
        
        data = backup_data['data']
        
        # 恢复统计
        restore_stats = {
            'users_restored': 0,
            'categories_restored': 0,
            'transactions_restored': 0,
            'budgets_restored': 0,
            'id_mappings': {
                'users': {},
                'categories': {},
                'transactions': {},
                'budgets': {}
            }
        }
        
        try:
            # 恢复用户
            if 'users' in data and data['users']:
                user_mappings = self._restore_users(data['users'], target_user_id, merge)
                restore_stats['users_restored'] = len(user_mappings)
                restore_stats['id_mappings']['users'] = user_mappings
            
            # 恢复分类
            if 'categories' in data and data['categories']:
                cat_mappings = self._restore_categories(
                    data['categories'], 
                    restore_stats['id_mappings']['users'],
                    target_user_id,
                    merge
                )
                restore_stats['categories_restored'] = len(cat_mappings)
                restore_stats['id_mappings']['categories'] = cat_mappings
            
            # 恢复交易记录
            if 'transactions' in data and data['transactions']:
                trans_mappings = self._restore_transactions(
                    data['transactions'],
                    restore_stats['id_mappings']['users'],
                    restore_stats['id_mappings']['categories'],
                    target_user_id,
                    merge
                )
                restore_stats['transactions_restored'] = len(trans_mappings)
                restore_stats['id_mappings']['transactions'] = trans_mappings
            
            # 恢复预算
            if 'budgets' in data and data['budgets']:
                budget_mappings = self._restore_budgets(
                    data['budgets'],
                    restore_stats['id_mappings']['users'],
                    restore_stats['id_mappings']['categories'],
                    target_user_id,
                    merge
                )
                restore_stats['budgets_restored'] = len(budget_mappings)
                restore_stats['id_mappings']['budgets'] = budget_mappings
            
            self.db.commit()
            
        except Exception as e:
            self.db.rollback()
            raise RuntimeError(f"恢复失败: {str(e)}")
        
        return restore_stats
    
    def _restore_users(self, users_data: List[dict], 
                       target_user_id: Optional[int],
                       merge: bool) -> Dict[int, int]:
        """
        恢复用户数据
        :param users_data: 用户数据列表
        :param target_user_id: 目标用户ID
        :param merge: 是否合并
        :return: 旧ID到新ID的映射
        """
        id_mapping = {}
        
        for user_data in users_data:
            old_id = user_data['id']
            
            # 如果指定了目标用户ID，只恢复该用户
            if target_user_id is not None and old_id != target_user_id:
                continue
            
            # 检查用户名是否已存在
            existing = self.db.query(User).filter(
                User.username == user_data['username']
            ).first()
            
            if existing and not merge:
                # 删除现有用户
                self.db.delete(existing)
                self.db.flush()
            
            if existing and merge:
                # 合并模式，使用现有用户
                id_mapping[old_id] = existing.id
                continue
            
            # 创建新用户
            new_user = User(
                username=user_data['username'],
                password_hash=user_data['password_hash'],
                role=user_data.get('role', ROLE_USER),
                real_name=user_data.get('real_name'),
                email=user_data.get('email'),
                is_active=user_data.get('is_active', True)
            )
            
            self.db.add(new_user)
            self.db.flush()
            
            id_mapping[old_id] = new_user.id
        
        return id_mapping
    
    def _restore_categories(self, categories_data: List[dict],
                           user_mappings: Dict[int, int],
                           target_user_id: Optional[int],
                           merge: bool) -> Dict[int, int]:
        """
        恢复分类数据
        :param categories_data: 分类数据列表
        :param user_mappings: 用户ID映射
        :param target_user_id: 目标用户ID
        :param merge: 是否合并
        :return: 旧ID到新ID的映射
        """
        id_mapping = {}
        
        for cat_data in categories_data:
            old_id = cat_data['id']
            old_user_id = cat_data.get('user_id')
            
            # 映射用户ID
            if old_user_id in user_mappings:
                new_user_id = user_mappings[old_user_id]
            elif target_user_id is not None:
                new_user_id = target_user_id
            else:
                continue  # 无法确定用户，跳过
            
            # 检查同名分类是否已存在
            existing = self.db.query(Category).filter(
                Category.user_id == new_user_id,
                Category.name == cat_data['name'],
                Category.type == cat_data['type']
            ).first()
            
            if existing and not merge:
                # 删除现有分类
                self.db.delete(existing)
                self.db.flush()
            
            if existing and merge:
                # 合并模式，使用现有分类
                id_mapping[old_id] = existing.id
                continue
            
            # 创建新分类
            new_category = Category(
                name=cat_data['name'],
                type=cat_data['type'],
                icon=cat_data.get('icon'),
                is_system=cat_data.get('is_system', False),
                user_id=new_user_id,
                description=cat_data.get('description')
            )
            
            self.db.add(new_category)
            self.db.flush()
            
            id_mapping[old_id] = new_category.id
        
        return id_mapping
    
    def _restore_transactions(self, transactions_data: List[dict],
                              user_mappings: Dict[int, int],
                              category_mappings: Dict[int, int],
                              target_user_id: Optional[int],
                              merge: bool) -> Dict[int, int]:
        """
        恢复交易记录
        :param transactions_data: 交易数据列表
        :param user_mappings: 用户ID映射
        :param category_mappings: 分类ID映射
        :param target_user_id: 目标用户ID
        :param merge: 是否合并
        :return: 旧ID到新ID的映射
        """
        id_mapping = {}
        
        for trans_data in transactions_data:
            old_id = trans_data['id']
            old_user_id = trans_data.get('user_id')
            old_category_id = trans_data.get('category_id')
            
            # 映射用户ID
            if old_user_id in user_mappings:
                new_user_id = user_mappings[old_user_id]
            elif target_user_id is not None:
                new_user_id = target_user_id
            else:
                continue  # 无法确定用户，跳过
            
            # 映射分类ID
            if old_category_id in category_mappings:
                new_category_id = category_mappings[old_category_id]
            else:
                # 找不到分类，跳过
                continue
            
            # 解析日期
            transaction_date = None
            if trans_data.get('transaction_date'):
                try:
                    transaction_date = datetime.fromisoformat(trans_data['transaction_date'])
                except:
                    transaction_date = datetime.now()
            
            # 创建新交易记录
            new_transaction = Transaction(
                amount=trans_data['amount'],
                type=trans_data['type'],
                description=trans_data.get('description'),
                transaction_date=transaction_date,
                user_id=new_user_id,
                category_id=new_category_id
            )
            
            self.db.add(new_transaction)
            self.db.flush()
            
            id_mapping[old_id] = new_transaction.id
        
        return id_mapping
    
    def _restore_budgets(self, budgets_data: List[dict],
                         user_mappings: Dict[int, int],
                         category_mappings: Dict[int, int],
                         target_user_id: Optional[int],
                         merge: bool) -> Dict[int, int]:
        """
        恢复预算数据
        :param budgets_data: 预算数据列表
        :param user_mappings: 用户ID映射
        :param category_mappings: 分类ID映射
        :param target_user_id: 目标用户ID
        :param merge: 是否合并
        :return: 旧ID到新ID的映射
        """
        id_mapping = {}
        
        for budget_data in budgets_data:
            old_id = budget_data['id']
            old_user_id = budget_data.get('user_id')
            old_category_id = budget_data.get('category_id')
            
            # 映射用户ID
            if old_user_id in user_mappings:
                new_user_id = user_mappings[old_user_id]
            elif target_user_id is not None:
                new_user_id = target_user_id
            else:
                continue  # 无法确定用户，跳过
            
            # 映射分类ID（可能为None，表示总预算）
            new_category_id = None
            if old_category_id is not None:
                if old_category_id in category_mappings:
                    new_category_id = category_mappings[old_category_id]
                else:
                    continue  # 找不到分类，跳过
            
            # 检查是否已存在相同配置的预算
            existing = self.db.query(Budget).filter(
                Budget.user_id == new_user_id,
                Budget.year == budget_data['year'],
                Budget.month == budget_data.get('month'),
                Budget.category_id == new_category_id
            ).first()
            
            if existing and not merge:
                # 删除现有预算
                self.db.delete(existing)
                self.db.flush()
            
            if existing and merge:
                # 合并模式，使用现有预算
                id_mapping[old_id] = existing.id
                continue
            
            # 创建新预算
            new_budget = Budget(
                amount=budget_data['amount'],
                year=budget_data['year'],
                month=budget_data.get('month'),
                user_id=new_user_id,
                category_id=new_category_id
            )
            
            self.db.add(new_budget)
            self.db.flush()
            
            id_mapping[old_id] = new_budget.id
        
        return id_mapping
    
    def list_backups(self) -> List[dict]:
        """
        列出所有备份文件
        :return: 备份文件信息列表
        """
        backups = []
        
        if not os.path.exists(self.backup_dir):
            return backups
        
        for filename in os.listdir(self.backup_dir):
            if filename.startswith(BACKUP_PREFIX) and filename.endswith(f'.{BACKUP_FORMAT}'):
                filepath = os.path.join(self.backup_dir, filename)
                stat = os.stat(filepath)
                
                # 解析文件名获取信息
                is_full = '_full_' in filename
                user_id = None
                if '_user_' in filename:
                    try:
                        # 提取用户ID
                        parts = filename.split('_')
                        for i, part in enumerate(parts):
                            if part == 'user' and i + 1 < len(parts):
                                user_id = int(parts[i + 1])
                                break
                    except:
                        pass
                
                backups.append({
                    'filename': filename,
                    'filepath': filepath,
                    'size_bytes': stat.st_size,
                    'size_mb': round(stat.st_size / (1024 * 1024), 2),
                    'created_at': datetime.fromtimestamp(stat.st_ctime).isoformat(),
                    'modified_at': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    'is_full_backup': is_full,
                    'user_id': user_id
                })
        
        # 按修改时间降序排序
        backups.sort(key=lambda x: x['modified_at'], reverse=True)
        
        return backups
    
    def delete_backup(self, backup_path: str) -> bool:
        """
        删除备份文件
        :param backup_path: 备份文件路径
        :return: 是否删除成功
        """
        if not os.path.exists(backup_path):
            return False
        
        # 验证是否在备份目录中
        if not os.path.abspath(backup_path).startswith(os.path.abspath(self.backup_dir)):
            raise ValueError("只能删除备份目录中的文件")
        
        os.remove(backup_path)
        return True
    
    def get_backup_info(self, backup_path: str) -> dict:
        """
        获取备份文件的详细信息
        :param backup_path: 备份文件路径
        :return: 备份信息
        """
        if not os.path.exists(backup_path):
            raise FileNotFoundError(f"备份文件不存在: {backup_path}")
        
        # 读取备份数据
        with open(backup_path, 'r', encoding='utf-8') as f:
            backup_data = json.load(f)
        
        # 获取文件信息
        stat = os.stat(backup_path)
        
        # 统计数据量
        data = backup_data.get('data', {})
        
        return {
            'version': backup_data.get('version'),
            'created_at': backup_data.get('created_at'),
            'backup_type': backup_data.get('backup_type'),
            'filepath': backup_path,
            'filename': os.path.basename(backup_path),
            'size_bytes': stat.st_size,
            'size_mb': round(stat.st_size / (1024 * 1024), 2),
            'user_count': len(data.get('users', [])),
            'category_count': len(data.get('categories', [])),
            'transaction_count': len(data.get('transactions', [])),
            'budget_count': len(data.get('budgets', []))
        }
    
    def close(self):
        """
        关闭数据库会话
        """
        self.db.close()
