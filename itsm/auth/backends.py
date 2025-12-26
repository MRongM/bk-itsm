# -*- coding: utf-8 -*-
"""
内置认证后端
替代蓝鲸统一登录的认证后端
"""
from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend

from common.log import logger

User = get_user_model()


class BuiltinAuthBackend(ModelBackend):
    """
    内置认证后端
    支持用户名密码认证
    """
    
    def authenticate(self, request, username=None, password=None, **kwargs):
        """
        认证用户
        """
        if username is None:
            username = kwargs.get(User.USERNAME_FIELD)
        
        if username is None or password is None:
            return None
        
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            # 用户不存在，记录日志但不抛出异常（防止用户枚举）
            logger.debug("用户不存在: %s", username)
            return None
        
        # 检查密码
        if user.check_password(password):
            # 检查用户是否激活
            if self.user_can_authenticate(user):
                return user
        
        return None
    
    def user_can_authenticate(self, user):
        """
        检查用户是否可以认证
        """
        is_active = getattr(user, 'is_active', None)
        return is_active or is_active is None

