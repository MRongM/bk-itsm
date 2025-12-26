# -*- coding: utf-8 -*-
"""
直连HTTP客户端，替代ESB调用
用于独立部署场景，直接调用组件服务API
"""
import requests
import json
from typing import Dict, Any, Optional
from django.conf import settings
from common.log import logger


class DirectHTTPClient:
    """直连HTTP客户端"""
    
    def __init__(self, base_url: str, app_code: str = None, app_secret: str = None):
        self.base_url = base_url.rstrip('/')
        self.app_code = app_code or getattr(settings, 'APP_ID', '')
        self.app_secret = app_secret or getattr(settings, 'APP_TOKEN', '')
        self.session = requests.Session()
        self.timeout = 30
    
    def _build_headers(self, username: str = None) -> Dict[str, str]:
        """构建请求头"""
        headers = {
            'Content-Type': 'application/json',
        }
        
        # 添加认证信息
        if self.app_code:
            headers['X-App-Code'] = self.app_code
        if self.app_secret:
            headers['X-App-Secret'] = self.app_secret
        if username:
            headers['X-Username'] = username
        elif hasattr(settings, 'SYSTEM_CALL_USER'):
            headers['X-Username'] = settings.SYSTEM_CALL_USER
        
        return headers
    
    def _sign_request(self, params: Dict) -> Dict:
        """请求签名（如果需要）"""
        # 可以在这里实现签名逻辑
        return params
    
    def get(self, path: str, params: Dict = None, username: str = None) -> Dict:
        """GET请求"""
        url = f"{self.base_url}{path}"
        headers = self._build_headers(username)
        
        try:
            response = self.session.get(
                url, 
                params=self._sign_request(params or {}),
                headers=headers,
                timeout=self.timeout,
                verify=False
            )
            response.raise_for_status()
            result = response.json()
            # 统一返回格式
            if 'result' not in result:
                return {"result": True, "data": result}
            return result
        except requests.exceptions.RequestException as e:
            logger.error(f"Direct HTTP GET failed: {url}, error: {e}")
            return {"result": False, "message": str(e), "data": {}}
        except json.JSONDecodeError as e:
            logger.error(f"Direct HTTP GET JSON decode failed: {url}, error: {e}")
            return {"result": False, "message": f"Invalid JSON response: {str(e)}", "data": {}}
    
    def post(self, path: str, data: Dict = None, username: str = None) -> Dict:
        """POST请求"""
        url = f"{self.base_url}{path}"
        headers = self._build_headers(username)
        
        try:
            response = self.session.post(
                url,
                json=self._sign_request(data or {}),
                headers=headers,
                timeout=self.timeout,
                verify=False
            )
            response.raise_for_status()
            result = response.json()
            # 统一返回格式
            if 'result' not in result:
                return {"result": True, "data": result}
            return result
        except requests.exceptions.RequestException as e:
            logger.error(f"Direct HTTP POST failed: {url}, error: {e}")
            return {"result": False, "message": str(e), "data": {}}
        except json.JSONDecodeError as e:
            logger.error(f"Direct HTTP POST JSON decode failed: {url}, error: {e}")
            return {"result": False, "message": f"Invalid JSON response: {str(e)}", "data": {}}


class ComponentClientFactory:
    """组件客户端工厂"""
    
    @staticmethod
    def get_cmsi_client():
        """获取CMSI客户端"""
        base_url = getattr(settings, 'CMSI_API_URL', '')
        if not base_url:
            return None
        return DirectHTTPClient(base_url)
    
    @staticmethod
    def get_sops_client():
        """获取SOPS客户端"""
        base_url = getattr(settings, 'SOPS_API_URL', '')
        if not base_url:
            return None
        return DirectHTTPClient(base_url)
    
    @staticmethod
    def get_cc_client():
        """获取CC客户端"""
        base_url = getattr(settings, 'CC_API_URL', '')
        if not base_url:
            return None
        return DirectHTTPClient(base_url)
    
    @staticmethod
    def get_job_client():
        """获取JOB客户端"""
        base_url = getattr(settings, 'JOB_API_URL', '')
        if not base_url:
            return None
        return DirectHTTPClient(base_url)
    
    @staticmethod
    def get_gse_client():
        """获取GSE客户端"""
        base_url = getattr(settings, 'GSE_API_URL', '')
        if not base_url:
            return None
        return DirectHTTPClient(base_url)

