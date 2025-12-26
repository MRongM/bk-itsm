# -*- coding: utf-8 -*-
"""
基础适配器类
"""
from abc import ABC, abstractmethod
from typing import Dict, Any
from common.log import logger


class BaseAdapter(ABC):
    """基础适配器抽象类"""
    
    def __init__(self, service_name: str):
        self.service_name = service_name
        self._enabled = True
    
    @property
    def enabled(self) -> bool:
        """服务是否启用"""
        return self._enabled
    
    @enabled.setter
    def enabled(self, value: bool):
        self._enabled = value
    
    def _handle_error(self, error: Exception, method_name: str) -> Dict:
        """统一错误处理"""
        logger.error(f"[{self.service_name}] {method_name} failed: {error}")
        return {
            "result": False,
            "message": f"{self.service_name} service error: {str(error)}",
            "data": {}
        }
    
    def _not_configured_response(self, method_name: str) -> Dict:
        """服务未配置的响应"""
        logger.warning(f"[{self.service_name}] {method_name}: service not configured")
        return {
            "result": True,
            "message": f"{self.service_name} not configured, operation skipped",
            "data": {}
        }


class EmptyAdapter(BaseAdapter):
    """空适配器，用于未实现的服务"""
    
    def __init__(self, service_name: str):
        super().__init__(service_name)
    
    def __getattr__(self, name: str):
        """动态方法，返回空操作"""
        def _empty_method(*args, **kwargs):
            logger.warning(f"Service {self.service_name}.{name} not implemented in standalone mode")
            return {
                "result": False,
                "message": f"Service {self.service_name}.{name} not available in standalone mode",
                "data": {}
            }
        return _empty_method

