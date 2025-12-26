# -*- coding: utf-8 -*-
"""
权限适配器
兼容现有IAM调用，自动切换到内置权限
"""
from django.conf import settings
from .client import BuiltinPermissionClient

# 兼容IAM的IamRequest接口
class IamRequest:
    """
    权限请求适配器
    根据配置自动选择使用IAM或内置权限
    """
    
    def __init__(self, request=None, username=None):
        """
        初始化权限客户端
        """
        if getattr(settings, 'USE_IAM', False):
            # 如果启用IAM，使用原有实现
            try:
                from itsm.auth_iam.utils import IamRequest as OriginalIamRequest
                self._client = OriginalIamRequest(request, username)
                self._use_iam = True
            except ImportError:
                # IAM模块不存在，使用内置权限
                self._client = BuiltinPermissionClient(request=request, username=username)
                self._use_iam = False
        else:
            # 使用内置权限
            self._client = BuiltinPermissionClient(request=request, username=username)
            self._use_iam = False
    
    def batch_resource_multi_actions_allowed(self, actions, resources, project_key=None):
        """
        批量检查资源权限
        兼容IAM的batch_resource_multi_actions_allowed接口
        """
        if self._use_iam:
            return self._client.batch_resource_multi_actions_allowed(actions, resources, project_key)
        else:
            return self._client.batch_resource_multi_actions_allowed(actions, resources, project_key)
    
    def resource_multi_actions_allowed(self, actions, resources, project_key=None):
        """
        检查资源多操作权限
        兼容IAM的resource_multi_actions_allowed接口
        """
        if self._use_iam:
            return self._client.resource_multi_actions_allowed(actions, resources, project_key)
        else:
            return self._client.resource_multi_actions_allowed(actions, resources, project_key)
    
    def query_by_action(self, action):
        """
        按操作查询权限
        兼容IAM的query_by_action接口
        """
        if self._use_iam:
            return self._client.query_by_action(action)
        else:
            # 内置权限暂不支持此接口，返回空字典
            return {}
    
    def generate_apply_url(self, apply_info):
        """
        生成权限申请URL
        兼容IAM的generate_apply_url接口
        """
        if self._use_iam:
            return self._client.generate_apply_url(apply_info)
        else:
            # 内置权限暂不支持权限申请URL，返回空字符串
            # 可以后续实现内置权限申请页面
            return ""

