# -*- coding: utf-8 -*-
"""
内置用户管理适配器
用于独立部署场景，提供基础用户管理功能
"""
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.conf import settings
from itsm.component.adapters.base_adapter import BaseAdapter
from itsm.component.exceptions import ComponentCallError
from common.log import logger
from math import ceil

User = get_user_model()


class BuiltinUserManageAdapter(BaseAdapter):
    """内置用户管理适配器"""
    
    def __init__(self):
        super().__init__("usermanage")
        self._enabled = True  # 内置服务始终启用
    
    def list_users(self, params: dict):
        """列出用户"""
        fields = params.get('fields', 'username,display_name,email').split(',')
        lookup_field = params.get('lookup_field', 'username')
        exact_lookup = params.get('exact_lookup', True)
        page = params.get('page', 1)
        page_size = params.get('page_size', 100)
        
        queryset = User.objects.all()
        
        # 过滤条件
        if 'fuzzy_lookups' in params:
            fuzzy = params['fuzzy_lookups']
            if lookup_field == 'username':
                queryset = queryset.filter(username__icontains=fuzzy)
            elif lookup_field == 'display_name':
                queryset = queryset.filter(nickname__icontains=fuzzy)
        
        # 分页
        start = (page - 1) * page_size
        end = start + page_size
        total = queryset.count()
        users = queryset[start:end]
        
        # 格式化返回
        results = []
        for user in users:
            user_data = {}
            if 'username' in fields:
                user_data['username'] = user.username
            if 'display_name' in fields:
                user_data['display_name'] = getattr(user, 'nickname', user.username)
            if 'email' in fields:
                user_data['email'] = getattr(user, 'email', '')
            if 'id' in fields:
                user_data['id'] = user.id
            results.append(user_data)
        
        return {
            'result': True,
            'data': {
                'count': total,
                'results': results,
            }
        }
    
    def retrieve_user(self, params: dict):
        """获取单个用户"""
        user_id = params.get('id')
        try:
            user = User.objects.get(username=user_id)
            return {
                'result': True,
                'data': {
                    'username': user.username,
                    'display_name': getattr(user, 'nickname', user.username),
                    'email': getattr(user, 'email', ''),
                    'id': user.id,
                }
            }
        except User.DoesNotExist:
            return {
                'result': False,
                'message': f'User {user_id} not found',
                'data': {}
            }
    
    def list_departments(self, params: dict):
        """列出部门（简化实现）"""
        # 如果系统中有部门模型，使用部门模型
        # 否则返回空列表
        page = params.get('page', 1)
        page_size = params.get('page_size', 100)
        
        # TODO: 如果有部门模型，在这里实现
        # 目前返回空列表
        return {
            'result': True,
            'data': {
                'count': 0,
                'results': []
            }
        }
    
    def list_department_profiles(self, params: dict):
        """列出部门用户"""
        department_id = params.get('id')
        recursive = params.get('recursive', False)
        page = params.get('page', 1)
        page_size = params.get('page_size', 100)
        
        # TODO: 如果有部门模型，在这里实现
        # 目前返回空列表
        return {
            'result': True,
            'data': {
                'count': 0,
                'results': []
            }
        }
    
    def retrieve_department(self, params: dict):
        """获取部门详情"""
        department_id = params.get('id')
        # TODO: 如果有部门模型，在这里实现
        return {
            'result': False,
            'message': f'Department {department_id} not found',
            'data': {}
        }
    
    def list_profile_departments(self, params: dict):
        """获取用户部门"""
        username = params.get('id')
        with_family = params.get('with_family', False)
        
        # TODO: 如果有部门模型，在这里实现
        # 目前返回空列表
        return {
            'result': True,
            'data': []
        }

