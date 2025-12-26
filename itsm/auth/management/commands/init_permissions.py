# -*- coding: utf-8 -*-
"""
初始化默认权限和角色
"""
from django.core.management.base import BaseCommand
from itsm.auth.permissions.models import Permission, Role, UserRole
from django.contrib.auth import get_user_model

User = get_user_model()


class Command(BaseCommand):
    help = '初始化默认权限和角色'
    
    def handle(self, *args, **options):
        self.stdout.write('开始初始化权限和角色...')
        
        # 创建默认权限
        permissions_data = [
            # 工单权限
            {'name': '工单查看', 'code': 'ticket_view', 'resource_type': 'ticket', 'action': 'view'},
            {'name': '工单创建', 'code': 'ticket_create', 'resource_type': 'ticket', 'action': 'create'},
            {'name': '工单编辑', 'code': 'ticket_edit', 'resource_type': 'ticket', 'action': 'edit'},
            {'name': '工单删除', 'code': 'ticket_delete', 'resource_type': 'ticket', 'action': 'delete'},
            {'name': '工单审批', 'code': 'ticket_approve', 'resource_type': 'ticket', 'action': 'approve'},
            
            # 服务权限
            {'name': '服务查看', 'code': 'service_view', 'resource_type': 'service', 'action': 'view'},
            {'name': '服务创建', 'code': 'service_create', 'resource_type': 'service', 'action': 'create'},
            {'name': '服务编辑', 'code': 'service_edit', 'resource_type': 'service', 'action': 'edit'},
            {'name': '服务删除', 'code': 'service_delete', 'resource_type': 'service', 'action': 'delete'},
            
            # 流程权限
            {'name': '流程查看', 'code': 'workflow_view', 'resource_type': 'workflow', 'action': 'view'},
            {'name': '流程创建', 'code': 'workflow_create', 'resource_type': 'workflow', 'action': 'create'},
            {'name': '流程编辑', 'code': 'workflow_edit', 'resource_type': 'workflow', 'action': 'edit'},
            {'name': '流程删除', 'code': 'workflow_delete', 'resource_type': 'workflow', 'action': 'delete'},
            
            # 项目权限
            {'name': '项目查看', 'code': 'project_view', 'resource_type': 'project', 'action': 'view'},
            {'name': '项目创建', 'code': 'project_create', 'resource_type': 'project', 'action': 'create'},
            {'name': '项目编辑', 'code': 'project_edit', 'resource_type': 'project', 'action': 'edit'},
            {'name': '项目删除', 'code': 'project_delete', 'resource_type': 'project', 'action': 'delete'},
        ]
        
        created_count = 0
        for perm_data in permissions_data:
            perm, created = Permission.objects.get_or_create(
                code=perm_data['code'],
                resource_type=perm_data['resource_type'],
                action=perm_data['action'],
                defaults={
                    'name': perm_data['name'],
                }
            )
            if created:
                created_count += 1
        
        self.stdout.write(self.style.SUCCESS(f'创建了 {created_count} 个权限'))
        
        # 创建默认角色
        admin_role, created = Role.objects.get_or_create(
            code='admin',
            defaults={
                'name': '管理员',
                'is_system': True,
                'description': '系统管理员，拥有所有权限'
            }
        )
        if created:
            # 管理员拥有所有权限
            admin_role.permissions.set(Permission.objects.all())
            self.stdout.write(self.style.SUCCESS('创建管理员角色'))
        
        user_role, created = Role.objects.get_or_create(
            code='user',
            defaults={
                'name': '普通用户',
                'is_system': True,
                'description': '普通用户，拥有基本查看和创建权限'
            }
        )
        if created:
            # 普通用户拥有查看和创建权限
            user_permissions = Permission.objects.filter(
                action__in=['view', 'create']
            )
            user_role.permissions.set(user_permissions)
            self.stdout.write(self.style.SUCCESS('创建普通用户角色'))
        
        # 为admin用户分配管理员角色
        try:
            admin_user = User.objects.get(username='admin')
            UserRole.objects.get_or_create(
                user=admin_user,
                role=admin_role,
                defaults={'project_key': None}
            )
            self.stdout.write(self.style.SUCCESS('为admin用户分配管理员角色'))
        except User.DoesNotExist:
            self.stdout.write(self.style.WARNING('admin用户不存在，跳过角色分配'))
        
        self.stdout.write(self.style.SUCCESS('权限和角色初始化完成！'))

