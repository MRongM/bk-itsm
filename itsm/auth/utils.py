# -*- coding: utf-8 -*-
"""
用户工具函数
替代BK_LOGIN的用户查询功能
"""
from django.contrib.auth import get_user_model
from django.conf import settings

User = get_user_model()


def get_user(username):
    """
    获取用户信息
    替代 bk_login.get_user
    
    :param username: 用户名
    :return: dict 或 None
    """
    try:
        user = User.objects.get(username=username)
        return {
            'username': user.username,
            'nickname': getattr(user, 'nickname', user.username),
            'email': getattr(user, 'email', ''),
            'is_active': getattr(user, 'is_active', True),
        }
    except User.DoesNotExist:
        return None


def get_batch_users(usernames, fields=None):
    """
    批量获取用户信息
    替代 bk_login.get_batch_users
    
    :param usernames: 用户名列表
    :param fields: 需要返回的字段列表（可选）
    :return: list
    """
    if not usernames:
        return []
    
    users = User.objects.filter(username__in=usernames)
    result = []
    for user in users:
        user_data = {
            'username': user.username,
            'nickname': getattr(user, 'nickname', user.username),
            'email': getattr(user, 'email', ''),
            'is_active': getattr(user, 'is_active', True),
        }
        if fields:
            user_data = {k: v for k, v in user_data.items() if k in fields}
        result.append(user_data)
    return result


def get_all_users():
    """
    获取所有用户信息
    替代 bk_login.get_all_users
    
    :return: list
    """
    users = User.objects.filter(is_active=True)
    return [
        {
            'username': user.username,
            'nickname': getattr(user, 'nickname', user.username),
            'email': getattr(user, 'email', ''),
        }
        for user in users
    ]


class AdapterAPI:
    """
    适配器API类
    兼容原有adapter_api接口
    """
    
    def get_batch_users(self, usernames, fields=None):
        """批量获取用户"""
        return get_batch_users(usernames, fields)
    
    def get_user(self, username):
        """获取单个用户"""
        return get_user(username)
    
    def get_all_users(self):
        """获取所有用户"""
        return get_all_users()

