# -*- coding: utf-8 -*-
"""
ESB客户端适配层
根据配置选择使用ESB或直连方式
"""
from django.conf import settings
from itsm.component.adapters.cmsi_adapter import CMSIAdapter
from itsm.component.adapters.sops_adapter import SOPSAdapter
from itsm.component.adapters.cc_adapter import CCAdapter
from itsm.component.adapters.usermanage_adapter import BuiltinUserManageAdapter
from itsm.component.adapters.base_adapter import EmptyAdapter
from common.log import logger


class ESBAdapter:
    """ESB适配器，统一接口"""
    
    def __init__(self):
        self.use_esb = getattr(settings, 'USE_ESB', True)
        self._cmsi = None
        self._sops = None
        self._cc = None
        self._usermanage = None
        self._esb_client = None
        
        if self.use_esb:
            try:
                from itsm.component.esb.esbclient import client_backend as esb_client_backend
                self._esb_client = esb_client_backend
                logger.info("ESB mode enabled, using ESB client")
            except ImportError as e:
                logger.warning(f"Failed to import ESB client: {e}, falling back to direct mode")
                self.use_esb = False
        else:
            logger.info("Standalone mode enabled, using direct adapters")
    
    @property
    def cmsi(self):
        """CMSI服务"""
        if self._cmsi is None:
            if self.use_esb and self._esb_client:
                self._cmsi = self._esb_client.cmsi
            else:
                self._cmsi = CMSIAdapter()
        return self._cmsi
    
    @property
    def sops(self):
        """SOPS服务"""
        if self._sops is None:
            if self.use_esb and self._esb_client:
                self._sops = self._esb_client.sops
            else:
                self._sops = SOPSAdapter()
        return self._sops
    
    @property
    def cc(self):
        """CC服务"""
        if self._cc is None:
            if self.use_esb and self._esb_client:
                self._cc = self._esb_client.cc
            else:
                self._cc = CCAdapter()
        return self._cc
    
    @property
    def usermanage(self):
        """用户管理服务"""
        if self._usermanage is None:
            if self.use_esb and self._esb_client:
                self._usermanage = self._esb_client.usermanage
            else:
                self._usermanage = BuiltinUserManageAdapter()
        return self._usermanage
    
    def __getattr__(self, name):
        """动态获取其他服务"""
        if self.use_esb and self._esb_client:
            try:
                return getattr(self._esb_client, name)
            except AttributeError:
                logger.warning(f"ESB service {name} not found, using empty adapter")
                return EmptyAdapter(name)
        else:
            # 独立部署模式，返回空适配器
            logger.debug(f"Service {name} not implemented in standalone mode, using empty adapter")
            return EmptyAdapter(name)


# 全局适配器实例
# 优先使用适配器，如果适配器不可用则回退到ESB客户端
try:
    client_backend = ESBAdapter()
except Exception as e:
    logger.error(f"Failed to create ESB adapter: {e}, falling back to ESB client")
    try:
        from itsm.component.esb.esbclient import client_backend
    except ImportError:
        # 最后的回退方案
        client_backend = EmptyAdapter("default")

