# -*- coding: utf-8 -*-
"""
CC配置平台服务适配器
支持直连CC API或降级处理
"""
from django.conf import settings
from itsm.component.direct_client import ComponentClientFactory
from itsm.component.adapters.base_adapter import BaseAdapter
from itsm.component.exceptions import ComponentCallError
from common.log import logger


class CCAdapter(BaseAdapter):
    """CC适配器，兼容原有接口"""
    
    def __init__(self):
        super().__init__("cc")
        self.client = ComponentClientFactory.get_cc_client()
        self._enabled = getattr(settings, 'ENABLE_CC', True) and self.client is not None
    
    def _call_api(self, method: str, path: str, params: dict = None, data: dict = None):
        """统一API调用方法"""
        if not self._enabled:
            logger.warning(f"CC service not configured, returning empty result for {path}")
            return {}
        
        try:
            if method.upper() == 'GET':
                result = self.client.get(path, params=params or {})
            else:
                result = self.client.post(path, data=data or params or {})
            
            if not result.get('result'):
                logger.warning(f"CC API call failed: {path}, {result.get('message')}")
                return {}
            return result.get('data', {})
        except Exception as e:
            logger.error(f"CC API call error: {path}, error: {e}")
            return {}
    
    def search_business(self, params: dict):
        """搜索业务"""
        result = self._call_api('POST', '/api/v3/search_business/', data=params)
        # 兼容原有返回格式
        if isinstance(result, dict) and 'info' in result:
            return result
        return {"info": result if isinstance(result, list) else []}
    
    def search_inst(self, params: dict):
        """搜索实例"""
        result = self._call_api('POST', '/api/v3/search_inst/', data=params)
        if isinstance(result, dict) and 'info' in result:
            return result
        return {"info": result if isinstance(result, list) else []}
    
    def search_object_attribute(self, params: dict):
        """搜索对象属性"""
        result = self._call_api('POST', '/api/v3/search_object_attribute/', data=params)
        return result if isinstance(result, list) else []
    
    def search_inst_association_topo(self, params: dict):
        """搜索实例关联拓扑"""
        result = self._call_api('POST', '/api/v3/search_inst_association_topo/', data=params)
        return result if isinstance(result, list) else []

