# -*- coding: utf-8 -*-
"""
内置认证路由
"""
from django.conf.urls import url
from . import views

urlpatterns = [
    url(r'^login/$', views.login_view, name='auth_login'),
    url(r'^logout/$', views.logout_view, name='auth_logout'),
    url(r'^user/$', views.user_info_view, name='auth_user_info'),
    url(r'^change-password/$', views.change_password_view, name='auth_change_password'),
]

