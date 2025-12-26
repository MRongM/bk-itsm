# -*- coding: utf-8 -*-
"""
内置权限客户端
兼容IAM权限检查接口
"""
from django.contrib.auth import get_user_model
from django.conf import settings
from django.db import models

from common.log import logger
from .models import Permission, Role, UserRole, ResourcePermission

User = get_user_model()

class BuiltinPermissionClient:
    """
    内置权限客户端
    提供与IAM兼容的权限检查接口
    """
    
    def __init__(self, username=None, request=None):
        """
        初始化权限客户端
        """
        if request and hasattr(request, 'user'):
            self.username = request.user.username
            self.user = request.user
        elif username:
            self.username = username
            try:
                self.user = User.objects.get(username=username)
            except User.DoesNotExist:
                self.user = None
        else:
            self.username = None
            self.user = None
    
    def is_allowed(self, action, resource_type, resource_id=None, project_key=None):
        """
        检查用户是否有权限
        兼容IAM的is_allowed接口
        
        :param action: 操作类型，如 'ticket_view'
        :param resource_type: 资源类型，如 'ticket'
        :param resource_id: 资源ID（可选）
        :param project_key: 项目标识（可选）
        :return: bool
        """
        if not self.user:
            return False
        
        # 开发环境跳过权限检查
        if getattr(settings, 'ENVIRONMENT', '') == 'dev' and getattr(settings, 'IAM_SKIP_AUTH', False):
            return True
        
        # 超级用户拥有所有权限
        if self.user.is_superuser:
            return True
        
        # 检查资源权限（细粒度）
        if resource_id:
            if self._check_resource_permission(action, resource_type, resource_id):
                return True
        
        # 检查角色权限
        if self._check_role_permission(action, resource_type, project_key):
            return True
        
        return False
    
    def _check_role_permission(self, action, resource_type, project_key=None):
        """
        检查角色权限
        """
        # 获取用户的角色
        user_roles = UserRole.objects.filter(user=self.user)
        if project_key:
            user_roles = user_roles.filter(
                models.Q(project_key=project_key) | models.Q(project_key__isnull=True)
            )
        
        # 检查角色是否有对应权限
        for user_role in user_roles:
            permissions = user_role.role.permissions.filter(
                code=action,
                resource_type=resource_type
            )
            if permissions.exists():
                return True
        
        return False
    
    def _check_resource_permission(self, action, resource_type, resource_id):
        """
        检查资源权限
        """
        resource_perms = ResourcePermission.objects.filter(
            user=self.user,
            resource_type=resource_type,
            resource_id=str(resource_id)
        )
        
        for rp in resource_perms:
            if rp.permissions.filter(code=action).exists():
                return True
        
        return False
    
    def batch_resource_multi_actions_allowed(self, actions, resources, project_key=None):
        """
        批量检查资源的多操作权限
        兼容IAM的batch_resource_multi_actions_allowed接口
        
        :param actions: 操作列表，如 ['ticket_view', 'ticket_edit']
        :param resources: 资源列表，如 [{'resource_id': '1', 'resource_type': 'ticket', ...}]
        :param project_key: 项目标识（可选）
        :return: dict, {resource_id: {action: bool, ...}, ...}
        """
        if not self.user:
            return {}
        
        # 开发环境跳过权限检查
        if getattr(settings, 'ENVIRONMENT', '') == 'dev' and getattr(settings, 'IAM_SKIP_AUTH', False):
            return {
                str(resource['resource_id']): {action: True for action in actions}
                for resource in resources
            }
        
        # 超级用户拥有所有权限
        if self.user.is_superuser:
            return {
                str(resource['resource_id']): {action: True for action in actions}
                for resource in resources
            }
        
        result = {}
        for resource in resources:
            resource_id = str(resource['resource_id'])
            resource_type = resource['resource_type']
            actions_result = {}
            
            for action in actions:
                actions_result[action] = self.is_allowed(
                    action, resource_type, resource_id, project_key
                )
            
            result[resource_id] = actions_result
        
        return result
    
    def resource_multi_actions_allowed(self, actions, resources, project_key=None):
        """
        检查资源的多操作权限（单个资源）
        兼容IAM的resource_multi_actions_allowed接口
        
        :param actions: 操作列表
        :param resources: 资源列表（单个资源）
        :param project_key: 项目标识（可选）
        :return: dict, {action: bool, ...}
        """
        if not resources:
            return {action: False for action in actions}
        
        # 取第一个资源
        resource = resources[0]
        resource_id = str(resource.get('resource_id', ''))
        resource_type = resource.get('resource_type', '')
        
        result = {}
        for action in actions:
            result[action] = self.is_allowed(action, resource_type, resource_id, project_key)
        
        return result

