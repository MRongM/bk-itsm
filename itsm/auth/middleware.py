# -*- coding: utf-8 -*-
"""
内置认证中间件
处理未登录用户的访问控制
"""
from django.utils.deprecation import MiddlewareMixin
from django.http import JsonResponse
from django.urls import resolve
from django.conf import settings

from common.log import logger


class BuiltinAuthMiddleware(MiddlewareMixin):
    """
    内置认证中间件
    检查用户是否登录，未登录用户重定向到登录页或返回401
    """
    
    # 不需要登录的路径
    EXEMPT_PATHS = [
        '/api/auth/login/',
        '/api/auth/logout/',
        '/api/healthz/',
        '/static/',
        '/media/',
    ]
    
    # API路径前缀
    API_PREFIX = '/api/'
    
    def process_request(self, request):
        """
        处理请求
        """
        # 检查路径是否需要认证
        if self._is_exempt_path(request.path):
            return None
        
        # 检查用户是否已登录
        if not request.user.is_authenticated:
            # API请求返回JSON
            if request.path.startswith(self.API_PREFIX):
                return JsonResponse(
                    {
                        'result': False,
                        'message': '未登录，请先登录',
                        'code': 401
                    },
                    status=401
                )
            # 页面请求重定向到登录页
            else:
                from django.shortcuts import redirect
                login_url = getattr(settings, 'LOGIN_URL', '/api/auth/login/')
                return redirect(login_url)
        
        return None
    
    def _is_exempt_path(self, path):
        """
        检查路径是否豁免认证
        """
        for exempt_path in self.EXEMPT_PATHS:
            if path.startswith(exempt_path):
                return True
        return False

