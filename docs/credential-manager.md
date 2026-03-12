# 结构化凭证管理 - 使用文档

## 📋 概述

`credential_manager.py` 提供结构化凭证管理功能，支持存储和检索包含主机、端口、用户名、密码的完整凭证信息。

**实现方案：** JSON 格式存储密码（方案 2）

---

## 🎯 功能特性

- ✅ 结构化存储（host + port + username + password）
- ✅ JSON 序列化/反序列化
- ✅ 端到端加密（ClawVault）
- ✅ 字段级访问（只获取密码/用户名等）
- ✅ 完整凭证显示
- ✅ 标签管理

---

## 📝 使用方式

### 1. 添加凭证

**基本用法：**
```bash
python3 credential_manager.py add <name> <host> <username> <password>
```

**带端口和标签：**
```bash
python3 credential_manager.py add <name> <host> <username> <password> --port <port> --label "<label>"
```

**示例：**
```bash
# MySQL 数据库
python3 credential_manager.py add MYSQL_PROD mysql.example.com admin MySecretPass123 --port 3306 --label "生产环境 MySQL"

# SSH 服务器
python3 credential_manager.py add SSH_SERVER 192.168.1.100 root MyRootPass456 --port 22 --label "SSH 服务器"

# Redis 缓存
python3 credential_manager.py add REDIS_CACHE redis.internal.com redis RedisPass789 --port 6379

# API 服务器
python3 credential_manager.py add API_SERVER api.example.com apiuser ApiPass999 --port 8080 --label "API 服务器"
```

### 2. 获取凭证

**获取完整凭证：**
```bash
python3 credential_manager.py get <name>
```

**只获取特定字段：**
```bash
python3 credential_manager.py get <name> --field <field>
```

**支持的字段：**
- `host` - 主机地址
- `port` - 端口号
- `username` - 用户名
- `password` - 密码

**示例：**
```bash
# 获取完整凭证
python3 credential_manager.py get MYSQL_PROD

# 只获取密码
python3 credential_manager.py get MYSQL_PROD --field password

# 只获取主机
python3 credential_manager.py get MYSQL_PROD --field host

# 只获取用户名
python3 credential_manager.py get MYSQL_PROD --field username
```

### 3. 列出所有凭证

```bash
python3 credential_manager.py list
```

### 4. 删除凭证

```bash
python3 credential_manager.py delete <name>
```

**示例：**
```bash
python3 credential_manager.py delete REDIS_CACHE
```

---

## 🧪 测试结果

### ✅ 功能测试

| 功能 | 状态 | 说明 |
|------|------|------|
| 添加凭证 | ✅ | 支持 host/port/username/password |
| 获取完整凭证 | ✅ | 显示所有字段 |
| 获取单个字段 | ✅ | 支持 host/port/username/password |
| 列出凭证 | ✅ | 显示所有凭证列表 |
| 删除凭证 | ✅ | 从本地和服务端删除 |
| 端到端加密 | ✅ | ClawVault 加密传输 |
| 标签管理 | ✅ | 自定义标签或自动生成 |

### 📊 测试数据

**已添加的凭证：**
```
1. MYSQL_PROD
   - 主机: mysql.example.com
   - 端口: 3306
   - 用户: admin
   - 标签: 生产环境 MySQL

2. SSH_SERVER
   - 主机: 192.168.1.100
   - 端口: 22
   - 用户: root
   - 标签: SSH 服务器

3. API_SERVER
   - 主机: api.example.com
   - 端口: 8080
   - 用户: apiuser
   - 标签: API 服务器
```

**获取测试：**
```bash
# 获取完整凭证
$ python3 credential_manager.py get MYSQL_PROD
🔑 凭证信息: MYSQL_PROD

  主机: mysql.example.com
  端口: 3306
  用户: admin
  密码: MySecretPass123

# 只获取密码
$ python3 credential_manager.py get MYSQL_PROD --field password
MySecretPass123

# 只获取用户名
$ python3 credential_manager.py get MYSQL_PROD --field username
admin
```

---

## 🔐 数据结构

### 存储格式

**本地存储（vault/secrets.json）：**
```json
{
  "MYSQL_PROD": {
    "secret_id": "cv_9fd34384-0d5",
    "label": "生产环境 MySQL",
    "created_at": 1772978902,
    "metadata": {}
  }
}
```

**服务端加密存储（明文）：**
```json
{
  "host": "mysql.example.com",
  "port": 3306,
  "username": "admin",
  "password": "MySecretPass123"
}
```

**工作流程：**
```
添加凭证:
1. 构造 JSON: {"host": "...", "username": "...", "password": "..."}
2. 序列化为字符串
3. 调用 ClawVault 加密 → 获取 secret_id
4. 本地只存储 secret_id

获取凭证:
1. 从本地读取 secret_id
2. 调用 ClawVault 解密 → 获取 JSON 字符串
3. 反序列化为对象
4. 显示指定字段或全部字段
```

---

## 🔒 安全特性

- ✅ **端到端加密：** 密码在服务端加密存储
- ✅ **本地不存明文：** 只存储 secret_id
- ✅ **AK/SK 认证：** 所有请求需要签名
- ✅ **审计日志：** 所有操作记录到 vault-audit.log
- ✅ **TTL 过期：** 支持密码过期时间
- ✅ **使用次数限制：** 支持最大使用次数

---

## 🚀 实际应用场景

### 1. 数据库连接

```bash
# 添加数据库凭证
python3 credential_manager.py add DB_PROD db.example.com dbuser dbpass --port 5432

# 在脚本中使用
DB_HOST=$(python3 credential_manager.py get DB_PROD --field host)
DB_USER=$(python3 credential_manager.py get DB_PROD --field username)
DB_PASS=$(python3 credential_manager.py get DB_PROD --field password)

psql -h $DB_HOST -U $DB_USER -d mydb
```

### 2. SSH 连接

```bash
# 添加 SSH 凭证
python3 credential_manager.py add SSH_PROD 192.168.1.100 root sshpass --port 22

# 使用 sshpass 连接
SSH_PASS=$(python3 credential_manager.py get SSH_PROD --field password)
SSH_HOST=$(python3 credential_manager.py get SSH_PROD --field host)
sshpass -p "$SSH_PASS" ssh root@$SSH_HOST
```

### 3. API 认证

```bash
# 添加 API 凭证
python3 credential_manager.py add API_KEY api.example.com apiuser apitoken --port 443

# 在脚本中使用
API_TOKEN=$(python3 credential_manager.py get API_KEY --field password)
curl -H "Authorization: Bearer $API_TOKEN" https://api.example.com/data
```

---

## 📦 文件结构

```
claw-sandbox/
├── credential_manager.py          # 结构化凭证管理工具
├── vault.py                       # 底层凭证管理
├── vault/
│   └── secrets.json               # 本地存储（只有 secret_id）
├── logs/
│   └── vault-audit.log            # 审计日志
└── config/
    └── vault-config.json          # ClawVault 配置
```

---

## 🔄 与 vault.py 的关系

**credential_manager.py：**
- 高级接口
- 结构化数据（host/port/username/password）
- JSON 序列化/反序列化
- 用户友好的命令行

**vault.py：**
- 底层接口
- 简单 key-value 存储
- 直接调用 ClawVault 客户端
- 通用凭证管理

**兼容性：**
- credential_manager.py 使用 vault.py 作为底层
- 旧格式密码仍然可以通过 vault.py 访问
- 新格式凭证可以通过 vault.py get 获取（返回 JSON 字符串）

---

## 📈 后续优化

1. **自定义字段：** 支持添加自定义字段（如 database、schema）
2. **批量导入：** 从 CSV/JSON 文件批量导入凭证
3. **导出功能：** 导出凭证列表（不含密码）
4. **搜索功能：** 按主机、用户名搜索凭证
5. **分组管理：** 按环境（dev/staging/prod）分组
6. **连接测试：** 添加凭证后自动测试连接

---

**版本：** 1.0  
**日期：** 2026-03-08  
**作者：** ClawSandbox Team
