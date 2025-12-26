# -*- coding: utf-8 -*-
"""
内置权限模型
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import ugettext_lazy as _

User = get_user_model()


class Permission(models.Model):
    """
    权限模型
    """
    name = models.CharField(_('权限名称'), max_length=100)
    code = models.CharField(_('权限代码'), max_length=100, unique=True, db_index=True)
    resource_type = models.CharField(_('资源类型'), max_length=50, db_index=True)
    action = models.CharField(_('操作类型'), max_length=50)  # view, create, edit, delete
    description = models.TextField(_('描述'), blank=True)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)
    
    class Meta:
        db_table = 'auth_permission'
        verbose_name = _('权限')
        verbose_name_plural = _('权限')
        unique_together = ('code', 'resource_type', 'action')
        indexes = [
            models.Index(fields=['resource_type', 'action']),
        ]
    
    def __str__(self):
        return "{} ({})".format(self.name, self.code)


class Role(models.Model):
    """
    角色模型
    """
    name = models.CharField(_('角色名称'), max_length=100)
    code = models.CharField(_('角色代码'), max_length=50, unique=True, db_index=True)
    description = models.TextField(_('描述'), blank=True)
    permissions = models.ManyToManyField(Permission, verbose_name=_('权限'), blank=True)
    is_system = models.BooleanField(_('系统角色'), default=False)  # 系统角色不可删除
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)
    
    class Meta:
        db_table = 'auth_role'
        verbose_name = _('角色')
        verbose_name_plural = _('角色')
    
    def __str__(self):
        return self.name


class UserRole(models.Model):
    """
    用户角色关联
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name=_('用户'))
    role = models.ForeignKey(Role, on_delete=models.CASCADE, verbose_name=_('角色'))
    project_key = models.CharField(_('项目标识'), max_length=50, blank=True, null=True, db_index=True)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    
    class Meta:
        db_table = 'auth_user_role'
        verbose_name = _('用户角色')
        verbose_name_plural = _('用户角色')
        unique_together = ('user', 'role', 'project_key')
        indexes = [
            models.Index(fields=['user', 'project_key']),
        ]
    
    def __str__(self):
        return "{} - {}".format(self.user.username, self.role.name)


class ResourcePermission(models.Model):
    """
    资源权限（细粒度权限控制）
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name=_('用户'))
    resource_type = models.CharField(_('资源类型'), max_length=50, db_index=True)
    resource_id = models.CharField(_('资源ID'), max_length=100, db_index=True)
    permissions = models.ManyToManyField(Permission, verbose_name=_('权限'))
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)
    
    class Meta:
        db_table = 'auth_resource_permission'
        verbose_name = _('资源权限')
        verbose_name_plural = _('资源权限')
        unique_together = ('user', 'resource_type', 'resource_id')
        indexes = [
            models.Index(fields=['resource_type', 'resource_id']),
            models.Index(fields=['user', 'resource_type']),
        ]
    
    def __str__(self):
        return "{} - {}:{}".format(self.user.username, self.resource_type, self.resource_id)

