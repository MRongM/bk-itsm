# -*- coding: utf-8 -*-
"""
SOPS标准运维服务适配器
支持直连SOPS API
"""
from django.conf import settings
from itsm.component.direct_client import ComponentClientFactory
from itsm.component.adapters.base_adapter import BaseAdapter
from itsm.component.exceptions import ComponentCallError
from common.log import logger


class SOPSAdapter(BaseAdapter):
    """SOPS适配器，兼容原有接口"""
    
    def __init__(self):
        super().__init__("sops")
        self.client = ComponentClientFactory.get_sops_client()
        self._enabled = getattr(settings, 'ENABLE_SOPS', True) and self.client is not None
    
    def _call_api(self, method: str, path: str, params: dict = None, data: dict = None):
        """统一API调用方法"""
        if not self._enabled:
            raise ComponentCallError({
                "result": False,
                "message": "SOPS service not configured",
                "data": {}
            })
        
        try:
            if method.upper() == 'GET':
                result = self.client.get(path, params=params or {})
            else:
                result = self.client.post(path, data=data or params or {})
            
            if not result.get('result'):
                raise ComponentCallError(result)
            return result.get('data', {})
        except Exception as e:
            logger.error(f"SOPS API call failed: {path}, error: {e}")
            raise ComponentCallError({
                "result": False,
                "message": str(e),
                "data": {}
            })
    
    def get_template_list(self, **params):
        """获取模板列表"""
        return self._call_api('GET', '/api/v3/get_template_list/', params=params)
    
    def get_template_info(self, params: dict):
        """获取模板信息"""
        return self._call_api('GET', '/api/v3/get_template_info/', params=params)
    
    def get_common_template_list(self, **params):
        """获取公共模板列表"""
        return self._call_api('GET', '/api/v3/get_common_template_list/', params=params)
    
    def get_common_template_info(self, params: dict):
        """获取公共模板信息"""
        return self._call_api('GET', '/api/v3/get_common_template_info/', params=params)
    
    def create_task(self, params: dict):
        """创建任务"""
        return self._call_api('POST', '/api/v3/create_task/', data=params)
    
    def start_task(self, params: dict):
        """启动任务"""
        return self._call_api('POST', '/api/v3/start_task/', data=params)
    
    def get_task_status(self, params: dict):
        """获取任务状态"""
        return self._call_api('GET', '/api/v3/get_task_status/', params=params)
    
    def get_task_detail(self, params: dict):
        """获取任务详情"""
        return self._call_api('GET', '/api/v3/get_task_detail/', params=params)
    
    def get_task_list(self, params: dict):
        """获取任务列表"""
        return self._call_api('GET', '/api/v3/get_task_list/', params=params)
    
    def get_task_node_detail(self, params: dict):
        """获取任务节点详情"""
        return self._call_api('GET', '/api/v3/get_task_node_detail/', params=params)
    
    def get_template_schemes(self, params: dict):
        """获取模板方案"""
        return self._call_api('GET', '/api/v3/get_template_schemes/', params=params)
    
    def preview_task_tree(self, data: dict):
        """预览任务树"""
        return self._call_api('POST', '/api/v3/preview_task_tree/', data=data)
    
    def preview_common_task_tree(self, data: dict):
        """预览公共任务树"""
        return self._call_api('POST', '/api/v3/preview_common_task_tree/', data=data)
    
    def get_tasks_status(self, params: dict):
        """批量获取任务状态（兼容接口）"""
        return self.get_task_status(params)

