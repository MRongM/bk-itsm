# -*- coding: utf-8 -*-
"""
权限管理后台
"""
from django.contrib import admin
from .models import Permission, Role, UserRole, ResourcePermission


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'resource_type', 'action', 'description')
    list_filter = ('resource_type', 'action')
    search_fields = ('name', 'code', 'description')
    ordering = ('resource_type', 'action')


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'is_system', 'created_at')
    list_filter = ('is_system',)
    search_fields = ('name', 'code')
    filter_horizontal = ('permissions',)


@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'project_key', 'created_at')
    list_filter = ('role', 'project_key')
    search_fields = ('user__username', 'role__name')


@admin.register(ResourcePermission)
class ResourcePermissionAdmin(admin.ModelAdmin):
    list_display = ('user', 'resource_type', 'resource_id', 'created_at')
    list_filter = ('resource_type',)
    search_fields = ('user__username', 'resource_type', 'resource_id')
    filter_horizontal = ('permissions',)

