# ESB替换独立部署说明

## 概述

本项目已实现ESB调用的适配层，支持两种模式：
1. **ESB模式**：使用蓝鲸ESB/API Gateway（默认）
2. **独立部署模式**：直连组件服务或使用内置实现

## 配置说明

### 环境变量配置

#### ESB模式（默认）
```bash
USE_ESB=true  # 使用ESB模式
```

#### 独立部署模式
```bash
# 禁用ESB
USE_ESB=false

# 配置直连服务地址（可选）
CMSI_API_URL=http://cmsi.example.com  # CMSI通知服务
SOPS_API_URL=http://sops.example.com  # SOPS标准运维
CC_API_URL=http://cc.example.com      # CC配置平台
JOB_API_URL=http://job.example.com    # JOB作业平台
GSE_API_URL=http://gse.example.com   # GSE管控平台

# 服务开关（控制是否启用）
ENABLE_CMSI=true   # 启用CMSI通知
ENABLE_SOPS=true   # 启用SOPS
ENABLE_CC=true    # 启用CC
ENABLE_JOB=false  # 禁用JOB
ENABLE_GSE=false  # 禁用GSE
```

### 配置文件

#### config/standalone.py（独立部署配置）
已包含独立部署所需的所有配置项。

#### config/default.py
已添加ESB和服务配置项，支持通过环境变量控制。

## 实现说明

### 1. 直连HTTP客户端
- **文件**: `itsm/component/direct_client.py`
- **功能**: 提供直连HTTP调用能力，替代ESB调用

### 2. 组件服务适配器
- **目录**: `itsm/component/adapters/`
- **适配器**:
  - `cmsi_adapter.py`: CMSI通知服务适配器
  - `sops_adapter.py`: SOPS标准运维适配器
  - `cc_adapter.py`: CC配置平台适配器
  - `usermanage_adapter.py`: 内置用户管理适配器
  - `base_adapter.py`: 基础适配器类

### 3. ESB适配层
- **文件**: `itsm/component/esb/adapter.py`
- **功能**: 根据配置自动选择ESB或直连方式

### 4. backend_component适配器
- **文件**: `itsm/component/esb/backend_component_adapter.py`
- **功能**: 适配backend_component.bk接口

## 代码修改

所有使用`client_backend`的文件已更新为使用适配器：
- `itsm/component/notify.py`
- `itsm/workflow/utils.py`
- `itsm/task/tasks.py`
- `itsm/task/models.py`
- `itsm/task/serializers.py`
- `itsm/role/models.py`
- `itsm/iadmin/validators.py`
- `itsm/helper/utils.py`
- `itsm/gateway/views.py`
- `itsm/component/utils/client_backend_query.py`
- `itsm/component/tasks.py`
- `itsm/pipeline_plugins/components/collections/bk_sops.py`
- `itsm/postman/views.py`
- `itsm/postman/models.py`
- `itsm/trigger/action/components/api.py`
- `itsm/pipeline_plugins/components/collections/itsm_auto.py`

## 依赖说明

### ESB模式依赖
- `blueapps[opentelemetry,bkcrypto]==4.14.0` - 蓝鲸组件SDK

### 独立部署模式依赖
- `requests==2.27.1` - HTTP客户端（已包含）

### requirements.txt
`blueapps`依赖已注释，独立部署时可以移除。ESB模式需要取消注释。

## 使用方式

### 代码中使用
```python
# 导入方式（已自动适配）
from itsm.component.esb.adapter import client_backend

# 使用方式不变
result = client_backend.cmsi.send_msg(params)
result = client_backend.sops.get_task_status(params)
result = client_backend.cc.search_business(params)
```

### 切换模式
只需修改环境变量`USE_ESB`，代码无需修改。

## 降级处理

所有适配器都实现了降级处理：
- 服务不可用时返回空结果或跳过操作
- 记录警告日志，不影响主流程
- 可选服务（如SOPS、JOB）失败时流程可继续

## 注意事项

1. **用户管理**：独立部署模式下使用内置用户管理，功能简化
2. **部门管理**：目前返回空列表，需要实现部门模型
3. **服务地址**：独立部署时需要配置正确的服务API地址
4. **认证方式**：直连模式可能需要配置不同的认证方式

## 测试建议

1. 单元测试：测试适配器功能
2. 集成测试：测试服务调用
3. 降级测试：测试服务不可用时的降级行为
4. 兼容性测试：测试ESB模式和独立部署模式的切换

