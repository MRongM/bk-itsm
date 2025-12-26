# -*- coding: utf-8 -*-
"""
权限装饰器
"""
from functools import wraps
from rest_framework.response import Response
from rest_framework import status

from .client import BuiltinPermissionClient


def permission_required(action, resource_type=None):
    """
    权限检查装饰器
    
    使用示例:
    @permission_required('ticket_view', 'ticket')
    def view_ticket(request, ticket_id):
        pass
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            # 获取资源ID（从URL参数或kwargs中）
            resource_id = kwargs.get('pk') or kwargs.get('id') or kwargs.get('ticket_id')
            
            # 创建权限客户端
            client = BuiltinPermissionClient(request=request)
            
            # 检查权限
            if not client.is_allowed(action, resource_type or '', resource_id):
                return Response(
                    {
                        'result': False,
                        'message': '您没有该操作的权限',
                        'code': 403
                    },
                    status=status.HTTP_403_FORBIDDEN
                )
            
            return view_func(request, *args, **kwargs)
        
        return _wrapped_view
    return decorator

