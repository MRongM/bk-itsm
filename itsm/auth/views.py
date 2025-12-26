# -*- coding: utf-8 -*-
"""
内置认证视图
提供登录、登出、用户信息等API
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth import get_user_model
from django.conf import settings

from common.log import logger

User = get_user_model()


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    """
    用户登录
    POST /api/auth/login/
    {
        "username": "admin",
        "password": "password"
    }
    """
    username = request.data.get('username')
    password = request.data.get('password')
    
    if not username or not password:
        return Response(
            {'result': False, 'message': '用户名和密码不能为空'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # 使用内置认证后端认证
    user = authenticate(request, username=username, password=password)
    
    if user is not None:
        # 登录成功，设置session
        login(request, user)
        logger.info("用户登录成功: %s", username)
        
        return Response({
            'result': True,
            'message': '登录成功',
            'data': {
                'username': user.username,
                'nickname': getattr(user, 'nickname', user.username),
                'email': getattr(user, 'email', ''),
            }
        })
    else:
        logger.warning("用户登录失败: %s", username)
        return Response(
            {'result': False, 'message': '用户名或密码错误'},
            status=status.HTTP_401_UNAUTHORIZED
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    """
    用户登出
    POST /api/auth/logout/
    """
    username = request.user.username
    logout(request)
    logger.info("用户登出: %s", username)
    
    return Response({
        'result': True,
        'message': '登出成功'
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_info_view(request):
    """
    获取当前用户信息
    GET /api/auth/user/
    """
    user = request.user
    
    return Response({
        'result': True,
        'data': {
            'username': user.username,
            'nickname': getattr(user, 'nickname', user.username),
            'email': getattr(user, 'email', ''),
            'is_superuser': user.is_superuser,
            'is_staff': user.is_staff,
        }
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def change_password_view(request):
    """
    修改密码
    POST /api/auth/change-password/
    {
        "old_password": "old",
        "new_password": "new"
    }
    """
    old_password = request.data.get('old_password')
    new_password = request.data.get('new_password')
    
    if not old_password or not new_password:
        return Response(
            {'result': False, 'message': '旧密码和新密码不能为空'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    user = request.user
    
    # 验证旧密码
    if not user.check_password(old_password):
        return Response(
            {'result': False, 'message': '旧密码错误'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # 设置新密码
    user.set_password(new_password)
    user.save()
    
    logger.info("用户修改密码: %s", user.username)
    
    return Response({
        'result': True,
        'message': '密码修改成功'
    })

