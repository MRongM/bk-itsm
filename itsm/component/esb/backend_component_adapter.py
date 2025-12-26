# -*- coding: utf-8 -*-
"""
backend_component适配器
用于独立部署场景，提供backend_component.bk的替代实现
"""
from django.conf import settings
from itsm.component.direct_client import DirectHTTPClient
from itsm.component.adapters.base_adapter import BaseAdapter
from common.log import logger


class BackendComponentAdapter:
    """backend_component适配器，兼容BkComponent接口"""
    
    def __init__(self):
        super().__init__("backend_component")
        self.use_esb = getattr(settings, 'USE_ESB', True)
        self._bk_component = None
        
        if self.use_esb:
            try:
                from itsm.component.esb.backend_component import bk
                self._bk_component = bk
            except ImportError:
                logger.warning("Failed to import backend_component.bk, using adapter")
                self.use_esb = False
    
    @property
    def bk(self):
        """获取BkComponent实例"""
        if self._bk_component is None:
            if self.use_esb:
                try:
                    from itsm.component.esb.backend_component import bk
                    self._bk_component = bk
                except ImportError:
                    logger.warning("backend_component.bk not available, using empty adapter")
                    return EmptyBackendComponent()
            else:
                return EmptyBackendComponent()
        return self._bk_component
    
    def http(self, config):
        """HTTP调用（独立部署时使用直连）"""
        if self.use_esb and self._bk_component:
            return self._bk_component.http(config)
        
        # 独立部署模式，使用直连HTTP
        path = config.get("path", "")
        method = config.get("method", "GET").upper()
        query_params = config.get("query_params", {})
        system_domain = config.get("system_domain")
        
        # 从path中提取服务地址
        base_url = system_domain or self._get_base_url_from_path(path)
        if not base_url:
            logger.error(f"Cannot determine base URL for path: {path}")
            return {
                "result": False,
                "message": f"Service not configured for path: {path}",
                "data": {}
            }
        
        client = DirectHTTPClient(base_url)
        
        try:
            if method == "GET":
                result = client.get(path, params=query_params)
            else:
                result = client.post(path, data=query_params)
            
            # 处理返回数据
            rsp_data = config.get("rsp_data")
            if result.get("result") and rsp_data:
                return {
                    "result": True,
                    "message": "success",
                    "data": self._handle_response(result, rsp_data)
                }
            return result
        except Exception as e:
            logger.error(f"HTTP call failed: {path}, error: {e}")
            return {
                "result": False,
                "message": str(e),
                "data": {}
            }
    
    def _get_base_url_from_path(self, path: str) -> str:
        """从path中提取基础URL"""
        # 根据path判断服务类型
        if "/esb/" in path:
            # ESB相关，返回空（独立部署时不需要）
            return ""
        # 可以添加更多路径判断逻辑
        return ""
    
    def _handle_response(self, response: dict, rsp_data: str):
        """处理响应数据"""
        # 简化实现，直接返回data
        return response.get("data", {})


class EmptyBackendComponent:
    """空的BkComponent，用于独立部署"""
    
    def http(self, config):
        """返回空结果"""
        logger.warning(f"backend_component.bk.http called but not configured: {config.get('path')}")
        return {
            "result": False,
            "message": "backend_component not available in standalone mode",
            "data": {}
        }


# 创建适配器实例
_adapter = BackendComponentAdapter()

# 导出bk对象，兼容原有代码
bk = _adapter.bk if _adapter.use_esb else EmptyBackendComponent()

