# ClawVault 密钥托管服务设计文档

**版本：** v1.0  
**日期：** 2026-03-08  
**状态：** 设计阶段

---

## 1. 概述

### 1.1 背景

当前 OpenClaw 的凭证管理存在以下安全风险：
- 明文密码可能落盘到本地文件
- 明文密码会上传到大模型（存在泄露风险）
- 缺乏集中化的密钥管理和审计

### 1.2 目标

设计一个**密钥托管服务（ClawVault）**，实现：
- ✅ 明文密码不落盘
- ✅ 明文密码不上传到大模型
- ✅ 集中化密钥管理
- ✅ 完整的审计日志
- ✅ 灵活的访问控制

### 1.3 架构概览

```
┌─────────────────┐
│  用户（浏览器）  │
│  clawvault.com  │
└────────┬────────┘
         │ 1. 加密密码
         │ 返回 secret_id
         ▼
┌─────────────────┐      2. 存储 secret_id      ┌──────────────┐
│   OpenClaw      │◄──────────────────────────►│  vault.sh    │
│   (本地)        │                             │  (本地存储)  │
└────────┬────────┘                             └──────────────┘
         │ 3. 需要使用时
         │    调用解密 API
         ▼
┌─────────────────┐
│  ClawVault API  │
│  (服务端)       │
└─────────────────┘
         │ 4. 返回明文
         │    (仅在内存)
         ▼
    使用后立即清除
```

---

## 2. 认证机制

### 2.1 AK/SK 认证

**Access Key (AK)：** 公开标识符，用于识别用户  
**Secret Key (SK)：** 私密密钥，用于签名请求

#### 2.1.1 密钥生成

```bash
# 用户在 clawvault 网站注册后生成
AK: cv_ak_1234567890abcdef
SK: cv_sk_abcdefghijklmnopqrstuvwxyz1234567890
```

#### 2.1.2 请求签名算法

```
Signature = HMAC-SHA256(SK, StringToSign)

StringToSign = HTTP_METHOD + "\n" +
               REQUEST_PATH + "\n" +
               TIMESTAMP + "\n" +
               BODY_MD5
```

**示例：**
```http
POST /api/v1/secrets/decrypt
X-ClawVault-AK: cv_ak_1234567890abcdef
X-ClawVault-Timestamp: 1709913600
X-ClawVault-Signature: a1b2c3d4e5f6...
Content-Type: application/json

{"secret_id": "cv_abc123xyz"}
```

#### 2.1.3 防重放攻击

- 请求必须包含时间戳
- 服务端拒绝超过 5 分钟的请求
- 可选：使用 nonce 防止重放

---

## 3. API 设计

### 3.1 基础信息

**Base URL：** `https://vault.openclaw.ai`  
**API 版本：** v1  
**协议：** HTTPS only  
**认证：** AK/SK 签名

---

### 3.2 加密接口（网站调用）

#### 请求

```http
POST /api/v1/secrets/encrypt
Content-Type: application/json
Authorization: Bearer <user_token>

{
  "plaintext": "my_password_123",
  "label": "OpenAI API Key",           // 可选：标签
  "ttl": 3600,                         // 可选：过期时间（秒）
  "max_uses": 10,                      // 可选：最大使用次数
  "allowed_devices": ["device_id_1"],  // 可选：限制设备
  "metadata": {                        // 可选：元数据
    "service": "openai",
    "environment": "production"
  }
}
```

#### 响应

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "secret_id": "cv_abc123xyz",
    "label": "OpenAI API Key",
    "expires_at": "2026-03-08T22:07:00Z",
    "created_at": "2026-03-08T21:07:00Z",
    "max_uses": 10,
    "remaining_uses": 10
  }
}
```

---

### 3.3 解密接口（OpenClaw 调用）

#### 请求

```http
POST /api/v1/secrets/decrypt
Content-Type: application/json
X-ClawVault-AK: cv_ak_1234567890abcdef
X-ClawVault-Timestamp: 1709913600
X-ClawVault-Signature: a1b2c3d4e5f6...

{
  "secret_id": "cv_abc123xyz"
}
```

#### 响应（成功）

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "plaintext": "my_password_123",
    "remaining_uses": 9,
    "expires_at": "2026-03-08T22:07:00Z"
  }
}
```

#### 响应（失败）

```json
{
  "code": 4001,
  "message": "secret not found or expired",
  "data": null
}
```

**错误码：**
- `4001` - Secret 不存在或已过期
- `4002` - 使用次数已耗尽
- `4003` - 设备未授权
- `4010` - 签名验证失败
- `4011` - 时间戳过期
- `5000` - 服务器内部错误

---

### 3.4 撤销接口

#### 请求

```http
DELETE /api/v1/secrets/{secret_id}
Authorization: Bearer <user_token>
```

#### 响应

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "secret_id": "cv_abc123xyz",
    "revoked": true,
    "revoked_at": "2026-03-08T21:30:00Z"
  }
}
```

---

### 3.5 列表接口（用户查看）

#### 请求

```http
GET /api/v1/secrets?page=1&limit=20&status=active
Authorization: Bearer <user_token>
```

**查询参数：**
- `page` - 页码（默认 1）
- `limit` - 每页数量（默认 20，最大 100）
- `status` - 状态过滤（active/expired/revoked）

#### 响应

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "total": 42,
    "page": 1,
    "limit": 20,
    "secrets": [
      {
        "secret_id": "cv_abc123",
        "label": "OpenAI API Key",
        "created_at": "2026-03-08T21:00:00Z",
        "expires_at": "2026-03-08T22:00:00Z",
        "status": "active",
        "uses": 5,
        "max_uses": 10,
        "remaining_uses": 5,
        "last_used_at": "2026-03-08T21:15:00Z"
      }
    ]
  }
}
```

---

### 3.6 审计日志接口

#### 请求

```http
GET /api/v1/secrets/{secret_id}/audit
Authorization: Bearer <user_token>
```

#### 响应

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "secret_id": "cv_abc123",
    "logs": [
      {
        "timestamp": "2026-03-08T21:15:00Z",
        "action": "decrypt",
        "device_id": "device_abc123",
        "ip": "192.168.1.100",
        "user_agent": "OpenClaw/1.0",
        "status": "success"
      },
      {
        "timestamp": "2026-03-08T21:10:00Z",
        "action": "decrypt",
        "device_id": "device_abc123",
        "ip": "192.168.1.100",
        "user_agent": "OpenClaw/1.0",
        "status": "success"
      }
    ]
  }
}
```

---

## 4. 本地存储设计

### 4.1 配置文件

**路径：** `~/.openclaw/workspace/skills/claw-sandbox/config/vault-config.json`

```json
{
  "version": "1.0",
  "endpoint": "https://vault.openclaw.ai",
  "ak": "cv_ak_1234567890abcdef",
  "sk_encrypted": "encrypted_sk_value",  // SK 本地加密存储
  "device_id": "device_abc123",
  "created_at": 1709913600
}
```

---

### 4.2 密钥存储

**路径：** `~/.openclaw/workspace/skills/claw-sandbox/vault/secrets.json`

```json
{
  "version": "1.0",
  "secrets": {
    "API_KEY": {
      "secret_id": "cv_abc123xyz",
      "label": "OpenAI API Key",
      "created_at": 1709913600,
      "expires_at": 1709917200,
      "max_uses": 10,
      "metadata": {
        "service": "openai"
      }
    },
    "DB_PASSWORD": {
      "secret_id": "cv_def456uvw",
      "label": "Database Password",
      "created_at": 1709913600,
      "expires_at": null,
      "max_uses": null,
      "metadata": {
        "service": "postgresql"
      }
    }
  }
}
```

**关键点：**
- ✅ 只存储 `secret_id`（密文ID）
- ✅ 不存储明文密码
- ✅ 不存储加密后的密文（避免离线破解）
- ✅ 存储元数据用于管理

---

### 4.3 审计日志

**路径：** `~/.openclaw/workspace/skills/claw-sandbox/logs/vault-audit.log`

```
[2026-03-08 21:15:00] DECRYPT | secret_id=cv_abc123 | status=success | duration=120ms
[2026-03-08 21:10:00] DECRYPT | secret_id=cv_abc123 | status=success | duration=95ms
[2026-03-08 21:05:00] SET | key=API_KEY | secret_id=cv_abc123 | status=success
```

**记录内容：**
- 时间戳
- 操作类型（SET/GET/DECRYPT/REVOKE）
- Secret ID
- 操作状态
- 耗时

---

## 5. vault.sh 命令设计

### 5.1 初始化

```bash
# 配置 AK/SK
vault.sh init --ak cv_ak_xxx --sk cv_sk_xxx

# 或交互式配置
vault.sh init
# 提示输入 AK/SK
```

---

### 5.2 存储密钥

```bash
# 存储 secret_id（从 clawvault 网站获取）
vault.sh set API_KEY cv_abc123xyz --label "OpenAI Key"

# 带元数据
vault.sh set DB_PASSWORD cv_def456 --label "DB Pass" --metadata service=postgresql
```

---

### 5.3 获取密钥

```bash
# 获取明文（自动调用解密 API）
vault.sh get API_KEY
# 输出：my_password_123

# 静默模式（用于脚本）
vault.sh get API_KEY --silent
```

**内部流程：**
1. 读取 `secrets.json` 获取 `secret_id`
2. 调用 ClawVault API 解密
3. 返回明文（仅在内存）
4. 记录审计日志
5. 使用完清除内存

---

### 5.4 列表管理

```bash
# 列出所有密钥
vault.sh list

# 输出示例：
# KEY           SECRET_ID      LABEL            EXPIRES_AT           USES
# API_KEY       cv_abc123      OpenAI Key       2026-03-08 22:07     5/10
# DB_PASSWORD   cv_def456      DB Pass          -                    -
```

---

### 5.5 撤销密钥

```bash
# 撤销本地密钥（不调用服务端）
vault.sh revoke API_KEY

# 撤销并删除服务端（需要 user_token）
vault.sh revoke API_KEY --remote --token <user_token>
```

---

### 5.6 审计日志

```bash
# 查看本地审计日志
vault.sh audit

# 查看最近 N 条
vault.sh audit --limit 10

# 查看特定密钥的日志
vault.sh audit --key API_KEY
```

---

## 6. 安全特性

### 6.1 传输安全

- ✅ HTTPS only（TLS 1.2+）
- ✅ 证书验证
- ✅ 请求签名（防篡改）
- ✅ 时间戳验证（防重放）

### 6.2 存储安全

- ✅ 明文不落盘
- ✅ SK 本地加密存储
- ✅ Secret ID 无法反向解密
- ✅ 审计日志权限保护（600）

### 6.3 访问控制

- ✅ AK/SK 认证
- ✅ 设备白名单（可选）
- ✅ 使用次数限制
- ✅ 自动过期
- ✅ 远程撤销

### 6.4 审计与监控

- ✅ 本地审计日志
- ✅ 服务端审计日志
- ✅ 异常访问告警（可选）
- ✅ 使用统计

---

## 7. 使用流程

### 7.1 首次配置

```bash
# 1. 用户在 clawvault.com 注册账号
# 2. 生成 AK/SK
# 3. 配置 OpenClaw
vault.sh init --ak cv_ak_xxx --sk cv_sk_xxx
```

---

### 7.2 存储密钥

```bash
# 1. 用户在 clawvault.com 加密密码
#    输入明文：my_password_123
#    返回：cv_abc123xyz

# 2. OpenClaw 保存 secret_id
vault.sh set API_KEY cv_abc123xyz --label "OpenAI Key"
```

---

### 7.3 使用密钥

```bash
# 方式 1：手动获取
API_KEY=$(vault.sh get API_KEY --silent)
curl -H "Authorization: Bearer $API_KEY" https://api.openai.com/v1/models

# 方式 2：自动注入（推荐）
vault.sh exec API_KEY -- curl -H "Authorization: Bearer \$API_KEY" https://api.openai.com/v1/models
```

**`vault.sh exec` 内部流程：**
1. 解密 `API_KEY`
2. 设置环境变量 `API_KEY=my_password_123`
3. 执行命令
4. 命令结束后清除环境变量

---

### 7.4 撤销密钥

```bash
# 本地撤销
vault.sh revoke API_KEY

# 或在网站上撤销（立即生效）
```

---

## 8. 服务端实现要点

### 8.1 技术栈建议

- **语言：** Go / Rust（高性能、安全）
- **数据库：** PostgreSQL（存储加密后的密钥）
- **缓存：** Redis（加速解密请求）
- **加密：** AES-256-GCM（密钥加密）
- **部署：** Docker + Kubernetes

---

### 8.2 数据库设计

#### secrets 表

```sql
CREATE TABLE secrets (
    id BIGSERIAL PRIMARY KEY,
    secret_id VARCHAR(64) UNIQUE NOT NULL,
    user_id BIGINT NOT NULL,
    encrypted_data TEXT NOT NULL,  -- AES-256-GCM 加密
    label VARCHAR(255),
    ttl INT,                       -- 过期时间（秒）
    max_uses INT,                  -- 最大使用次数
    remaining_uses INT,            -- 剩余使用次数
    allowed_devices TEXT[],        -- 允许的设备列表
    metadata JSONB,
    status VARCHAR(20) DEFAULT 'active',  -- active/expired/revoked
    created_at TIMESTAMP DEFAULT NOW(),
    expires_at TIMESTAMP,
    last_used_at TIMESTAMP,
    revoked_at TIMESTAMP,
    INDEX idx_user_id (user_id),
    INDEX idx_secret_id (secret_id),
    INDEX idx_status (status)
);
```

#### audit_logs 表

```sql
CREATE TABLE audit_logs (
    id BIGSERIAL PRIMARY KEY,
    secret_id VARCHAR(64) NOT NULL,
    user_id BIGINT NOT NULL,
    action VARCHAR(20) NOT NULL,   -- encrypt/decrypt/revoke
    device_id VARCHAR(64),
    ip_address INET,
    user_agent TEXT,
    status VARCHAR(20),            -- success/failed
    error_message TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    INDEX idx_secret_id (secret_id),
    INDEX idx_user_id (user_id),
    INDEX idx_created_at (created_at)
);
```

---

### 8.3 加密方案

```
主密钥（Master Key）
    ↓
数据加密密钥（DEK）
    ↓
用户密钥加密（AES-256-GCM）
    ↓
存储到数据库
```

**主密钥管理：**
- 使用 HSM（硬件安全模块）或 KMS（密钥管理服务）
- 定期轮换
- 多副本备份

---

### 8.4 性能优化

- ✅ Redis 缓存热点密钥（带 TTL）
- ✅ 连接池复用
- ✅ 批量解密接口（可选）
- ✅ CDN 加速（静态资源）

---

## 9. 待讨论问题

### 9.1 离线场景

**问题：** 如果 ClawVault 服务不可用，OpenClaw 如何处理？

**可能方案：**
1. **完全拒绝** - 无法解密，操作失败（最安全）
2. **本地缓存** - 缓存最近解密的明文（有风险）
3. **降级模式** - 允许用户临时输入明文（需明确提示）

**建议：** 方案 1（完全拒绝），配合服务端高可用部署。

---

### 9.2 密钥轮换

**问题：** 如何自动轮换 secret_id？

**可能方案：**
1. **手动轮换** - 用户定期重新加密
2. **自动轮换** - 服务端定期生成新 secret_id，通知客户端更新
3. **版本管理** - 支持多版本 secret_id，逐步迁移

**建议：** 先实现方案 1（手动），后续扩展方案 2。

---

## 10. 实施计划

### Phase 1：核心功能（2 周）
- [ ] ClawVault API 服务端开发
  - [ ] 加密/解密接口
  - [ ] AK/SK 认证
  - [ ] 数据库设计
- [ ] vault.sh 客户端开发
  - [ ] init/set/get 命令
  - [ ] API 调用封装
  - [ ] 本地存储

### Phase 2：安全增强（1 周）
- [ ] 请求签名验证
- [ ] 防重放攻击
- [ ] 审计日志
- [ ] 设备白名单

### Phase 3：用户体验（1 周）
- [ ] ClawVault 网站开发
  - [ ] 用户注册/登录
  - [ ] 密钥加密界面
  - [ ] 密钥管理界面
- [ ] 文档和示例

### Phase 4：运维部署（1 周）
- [ ] Docker 镜像
- [ ] Kubernetes 部署
- [ ] 监控告警
- [ ] 备份恢复

---

## 11. 附录

### 11.1 术语表

- **AK (Access Key)：** 访问密钥，公开标识符
- **SK (Secret Key)：** 私密密钥，用于签名
- **Secret ID：** 密文标识符，如 `cv_abc123xyz`
- **TTL (Time To Live)：** 生存时间，密钥过期时间
- **HSM (Hardware Security Module)：** 硬件安全模块
- **KMS (Key Management Service)：** 密钥管理服务

### 11.2 参考资料

- [AWS Signature Version 4](https://docs.aws.amazon.com/general/latest/gr/signature-version-4.html)
- [HashiCorp Vault](https://www.vaultproject.io/)
- [OWASP Key Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Key_Management_Cheat_Sheet.html)

---

**文档维护：**
- 创建日期：2026-03-08
- 最后更新：2026-03-08
- 维护者：虾博士 🦞
