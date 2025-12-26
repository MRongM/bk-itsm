# -*- coding: utf-8 -*-
"""
独立部署配置
用于独立部署环境，移除对蓝鲸平台核心服务的依赖
"""
import os
from .default import *

# ==============================================================================
# 独立部署配置
# ==============================================================================

# 启用内置认证和权限
USE_BUILTIN_AUTH = True
USE_BUILTIN_PERMISSION = True

# 禁用IAM（使用内置权限）
USE_IAM = False

# 确保IAM相关应用不被加载
# 移除IAM相关的INSTALLED_APPS
if 'iam' in INSTALLED_APPS:
    INSTALLED_APPS = tuple(app for app in INSTALLED_APPS if app not in ('iam', 'iam.contrib.iam_migration', 'itsm.auth_iam'))

# 禁用ESB（不再使用组件SDK）
USE_ESB = False

# 移除PaaS相关配置
IS_PAAS_V3 = False
IS_OPEN_V3 = False
ENABLE_SYNC_API_GATEWAY = False

# 直连服务配置（独立部署时使用）
CMSI_API_URL = os.environ.get("CMSI_API_URL", "")
SOPS_API_URL = os.environ.get("SOPS_API_URL", "")
CC_API_URL = os.environ.get("CC_API_URL", "")
JOB_API_URL = os.environ.get("JOB_API_URL", "")
GSE_API_URL = os.environ.get("GSE_API_URL", "")

# 服务开关（独立部署时控制是否启用）
ENABLE_CMSI = bool(os.environ.get("ENABLE_CMSI", "true"))
ENABLE_SOPS = bool(os.environ.get("ENABLE_SOPS", "true"))
ENABLE_CC = bool(os.environ.get("ENABLE_CC", "true"))
ENABLE_JOB = bool(os.environ.get("ENABLE_JOB", "false"))
ENABLE_GSE = bool(os.environ.get("ENABLE_GSE", "false"))

# 更新认证后端
AUTHENTICATION_BACKENDS = (
    "itsm.auth.backends.BuiltinAuthBackend",
    "django.contrib.auth.backends.ModelBackend",
)

# 移除蓝鲸登录中间件和IAM中间件，添加内置认证中间件
# 注意：需要在MIDDLEWARE中手动调整顺序
# 移除：
# - "blueapps.account.middlewares.RioLoginRequiredMiddleware"
# - "blueapps.account.middlewares.LoginRequiredMiddleware"
# - "iam.contrib.django.middlewares.AuthFailedExceptionMiddleware"
# 添加：
# - "itsm.auth.middleware.BuiltinAuthMiddleware"

# 移除IAM中间件
if 'iam.contrib.django.middlewares.AuthFailedExceptionMiddleware' in MIDDLEWARE:
    MIDDLEWARE = tuple(m for m in MIDDLEWARE if m != 'iam.contrib.django.middlewares.AuthFailedExceptionMiddleware')

# 登录URL配置
LOGIN_URL = '/api/auth/login/'
LOGIN_REDIRECT_URL = '/'

# 设置ADAPTER_API为内置实现
from itsm.auth.utils import AdapterAPI
ADAPTER_API = AdapterAPI()

# 可选服务配置（按需配置）
# CMSI通知服务（如果可用）
CMSI_API_URL = os.environ.get("CMSI_API_URL", "")

# 其他可选服务
# USE_BKCHAT = False
# USE_PLUGIN_SERVICE = "0"

# ==============================================================================
# 数据库与存储配置
# ==============================================================================

# Redis配置（可选，不设置则使用数据库缓存）
# 如果不需要Redis，可以不设置BKAPP_REDIS_HOST
# BKAPP_REDIS_HOST = os.environ.get("BKAPP_REDIS_HOST", "")
# BKAPP_REDIS_PORT = os.environ.get("BKAPP_REDIS_PORT", 6379)
# BKAPP_REDIS_PASSWORD = os.environ.get("BKAPP_REDIS_PASSWORD", "")
# BKAPP_REDIS_DB = os.environ.get("BKAPP_REDIS_DB", 0)
# BKAPP_REDIS_MODE = os.environ.get("BKAPP_REDIS_MODE", "single")

# 如果未配置Redis，强制使用数据库缓存
if not os.environ.get("BKAPP_REDIS_HOST"):
    IS_USE_REDIS = False
    # 确保使用数据库缓存
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.db.DatabaseCache",
            "LOCATION": "django_cache",
        },
        "db": {
            "BACKEND": "django.core.cache.backends.db.DatabaseCache",
            "LOCATION": "django_cache",
        },
    }
    # 使用MySQL数据后端替代Redis
    # 检查是否存在ITSM的MySQL后端，否则使用Pipeline的
    try:
        from itsm.component.data import mysql_backend
        ITSM_DATA_BACKEND = "itsm.component.data.mysql_backend.MySQLDataBackend"
    except ImportError:
        ITSM_DATA_BACKEND = "pipeline.engine.core.data.mysql_backend.MySQLDataBackend"
    PIPELINE_DATA_BACKEND = "pipeline.engine.core.data.mysql_backend.MySQLDataBackend"

# Celery配置（可选，禁用后异步任务将同步执行）
# IS_USE_CELERY = False  # 取消注释以禁用Celery

