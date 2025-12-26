# -*- coding: utf-8 -*-
"""
CMSI通知服务适配器
支持直连CMSI API或降级处理
"""
from django.conf import settings
from itsm.component.direct_client import ComponentClientFactory
from itsm.component.adapters.base_adapter import BaseAdapter
from itsm.component.exceptions import ComponentCallError
from common.log import logger


class CMSIAdapter(BaseAdapter):
    """CMSI适配器，兼容原有接口"""
    
    def __init__(self):
        super().__init__("cmsi")
        self.client = ComponentClientFactory.get_cmsi_client()
        self._enabled = getattr(settings, 'ENABLE_CMSI', True) and self.client is not None
    
    def get_msg_type(self):
        """获取消息类型"""
        if not self._enabled:
            # 返回默认支持的消息类型
            return [
                {"type": "mail", "is_active": True},
                {"type": "sms", "is_active": True},
                {"type": "weixin", "is_active": True},
            ]
        
        try:
            result = self.client.get('/api/v1/msg_type/')
            if not result.get('result'):
                logger.warning(f"Failed to get msg_type, using defaults: {result.get('message')}")
                return [
                    {"type": "mail", "is_active": True},
                    {"type": "sms", "is_active": True},
                    {"type": "weixin", "is_active": True},
                ]
            return result.get('data', [])
        except Exception as e:
            logger.error(f"get_msg_type error: {e}")
            return [
                {"type": "mail", "is_active": True},
                {"type": "sms", "is_active": True},
                {"type": "weixin", "is_active": True},
            ]
    
    def send_msg(self, params: dict):
        """发送消息"""
        if not self._enabled:
            logger.warning("CMSI not configured, message not sent")
            return {"result": True, "message": "CMSI not configured, message skipped"}
        
        try:
            result = self.client.post('/api/v1/send_msg/', data=params)
            if not result.get('result'):
                raise ComponentCallError(result)
            return result
        except Exception as e:
            logger.error(f"send_msg error: {e}")
            # 对于通知失败，不抛出异常，只记录日志
            return {"result": False, "message": str(e), "data": {}}
    
    def send_sms(self, params: dict):
        """发送短信"""
        if not self._enabled:
            logger.warning("CMSI not configured, SMS not sent")
            return {"result": True, "message": "CMSI not configured, SMS skipped"}
        
        try:
            result = self.client.post('/api/v1/send_sms/', data=params)
            if not result.get('result'):
                raise ComponentCallError(result)
            return result
        except Exception as e:
            logger.error(f"send_sms error: {e}")
            return {"result": False, "message": str(e), "data": {}}
    
    def send_mail(self, params: dict):
        """发送邮件（兼容接口）"""
        params['msg_type'] = 'mail'
        return self.send_msg(params)

