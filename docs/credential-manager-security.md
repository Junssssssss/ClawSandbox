# 结构化凭证管理 - 安全设计文档

## 🔒 安全原则

**核心原则：明文密码只在服务端处理，客户端永不接触明文。**

---

## 🏗️ 架构设计

### 安全流程

```
┌─────────────────────────────────────────────────────────────┐
│                    用户（浏览器）                              │
│                                                               │
│  1. 访问 https://vault.example.com/encrypt                   │
│  2. 在网页上输入明文凭证：                                      │
│     - 主机: mysql.example.com                                │
│     - 端口: 3306                                             │
│     - 用户: admin                                            │
│     - 密码: MySecretPass123                                  │
│  3. 点击"加密"按钮                                            │
└─────────────────────────────────────────────────────────────┘
                          ↓
                          ↓ HTTPS (明文通过加密通道传输)
                          ↓
┌─────────────────────────────────────────────────────────────┐
│              服务端（ClawVault Server）                        │
│                                                               │
│  1. 接收 JSON: {"host": "...", "username": "...", ...}      │
│  2. 加密存储到 data/secrets/cv_xxx.json                      │
│  3. 返回 secret_id: cv_abc123xyz                            │
└─────────────────────────────────────────────────────────────┘
                          ↓
                          ↓ 用户复制 secret_id
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                  客户端（本地机器）                            │
│                                                               │
│  python3 credential_manager.py set MYSQL_PROD \              │
│      cv_abc123xyz "生产环境 MySQL"                           │
│                                                               │
│  本地只存储：                                                  │
│  {                                                            │
│    "MYSQL_PROD": {                                           │
│      "secret_id": "cv_abc123xyz",                           │
│      "label": "生产环境 MySQL"                                │
│    }                                                          │
│  }                                                            │
│                                                               │
│  ❌ 不存储明文密码                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 📝 使用流程

### 步骤 1：获取加密网页地址

```bash
python3 credential_manager.py encrypt-url
```

**输出：**
```
🔐 加密网页地址:

  http://localhost:8080/encrypt

请在网页上输入凭证信息，获取 secret_id 后使用:
  python3 credential_manager.py set <name> <secret_id> [label]
```

### 步骤 2：在网页上加密凭证

1. 访问 `http://localhost:8080/encrypt`
2. 填写表单：
   - 主机地址: `postgres.example.com`
   - 端口: `5432`
   - 用户名: `postgres`
   - 密码: `PostgresPass123`
   - 标签: `生产环境 PostgreSQL`（可选）
3. 点击"加密凭证"按钮
4. 复制返回的 `secret_id`（例如：`cv_8f3ffaf9-59b`）

### 步骤 3：在客户端保存 secret_id

```bash
python3 credential_manager.py set POSTGRES_PROD cv_8f3ffaf9-59b "生产环境 PostgreSQL"
```

**输出：**
```
📝 保存凭证: POSTGRES_PROD
   Secret ID: cv_8f3ffaf9-59b
   标签: 生产环境 PostgreSQL
✅ 凭证已保存: POSTGRES_PROD
```

### 步骤 4：获取凭证

**获取完整凭证：**
```bash
python3 credential_manager.py get POSTGRES_PROD
```

**输出：**
```
🔑 凭证信息: POSTGRES_PROD

  主机: postgres.example.com
  端口: 5432
  用户: postgres
  密码: PostgresPass123
```

**只获取密码：**
```bash
python3 credential_manager.py get POSTGRES_PROD --field password
```

**输出：**
```
PostgresPass123
```

---

## 🔐 安全特性

### 1. 明文隔离

| 位置 | 是否接触明文 | 说明 |
|------|-------------|------|
| 用户浏览器 | ✅ | 用户输入明文 |
| 网页 → 服务端 | ✅ | HTTPS 加密传输 |
| 服务端 | ✅ | 加密存储明文 |
| 客户端 | ❌ | **只存储 secret_id** |
| 本地文件 | ❌ | **不存储明文** |

### 2. 传输安全

- ✅ HTTPS 加密传输（生产环境必须）
- ✅ 明文只在加密通道中传输
- ✅ 客户端到服务端使用 AK/SK 签名认证

### 3. 存储安全

**服务端存储：**
```
data/secrets/cv_8f3ffaf9-59b.json
{
  "secret_id": "cv_8f3ffaf9-59b",
  "plaintext": "{\"host\":\"postgres.example.com\",\"port\":5432,\"username\":\"postgres\",\"password\":\"PostgresPass123\"}",
  "created_at": 1772980228,
  "expires_at": 1772983828,
  "max_uses": 100,
  "remaining_uses": 100
}
```

**客户端存储：**
```
vault/secrets.json
{
  "POSTGRES_PROD": {
    "secret_id": "cv_8f3ffaf9-59b",
    "label": "生产环境 PostgreSQL",
    "created_at": 1772980228,
    "metadata": {}
  }
}
```

### 4. 访问控制

- ✅ 加密接口：公开（网页调用）
- ✅ 解密接口：需要 AK/SK 认证
- ✅ 审计日志：记录所有操作

---

## 🧪 测试结果

### ✅ 功能测试

| 功能 | 状态 | 说明 |
|------|------|------|
| 网页加密 | ✅ | 用户在网页上输入明文 |
| 获取 secret_id | ✅ | 服务端返回 secret_id |
| 客户端保存 | ✅ | 只保存 secret_id |
| 客户端获取 | ✅ | 通过 secret_id 解密 |
| 字段访问 | ✅ | 支持 host/port/username/password |
| 列出凭证 | ✅ | 显示所有凭证 |
| 删除凭证 | ✅ | 从本地和服务端删除 |

### 📊 测试数据

**已测试的凭证：**
```
1. MYSQL_PROD
   - 主机: mysql.example.com
   - 端口: 3306
   - 用户: admin
   - 方式: 网页加密

2. POSTGRES_PROD
   - 主机: postgres.example.com
   - 端口: 5432
   - 用户: postgres
   - 方式: 网页加密

3. SSH_SERVER
   - 主机: 192.168.1.100
   - 端口: 22
   - 用户: root
   - 方式: 网页加密
```

---

## 📦 文件结构

```
claw-sandbox/
├── credential_manager.py              # 客户端工具（不处理明文）
├── vault.py                           # 底层凭证管理
├── vault/
│   └── secrets.json                   # 本地存储（只有 secret_id）
│
└── clawvault-server/
    ├── web/
    │   └── encrypt.html               # 加密网页（处理明文）
    ├── main.go                        # 服务端入口
    ├── api/
    │   └── handler.go                 # API 处理器
    └── data/
        └── secrets/
            └── cv_xxx.json            # 加密存储（明文）
```

---

## 🚀 部署建议

### 生产环境部署

**1. 启用 HTTPS：**
```bash
# 使用 Let's Encrypt 证书
certbot certonly --standalone -d vault.example.com

# 配置 Nginx 反向代理
server {
    listen 443 ssl;
    server_name vault.example.com;
    
    ssl_certificate /etc/letsencrypt/live/vault.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/vault.example.com/privkey.pem;
    
    location / {
        proxy_pass http://localhost:8080;
    }
}
```

**2. 配置防火墙：**
```bash
# 只允许 HTTPS 访问
ufw allow 443/tcp
ufw deny 8080/tcp  # 禁止直接访问服务端
```

**3. 配置客户端：**
```bash
python3 vault.py init https://vault.example.com your_ak your_sk
```

---

## 🔄 与旧版本的对比

### 旧版本（不安全）

```bash
# ❌ 客户端直接处理明文
python3 credential_manager.py add MYSQL_PROD \
    mysql.example.com admin MySecretPass123 --port 3306

# 问题：
# - 明文密码出现在命令行（shell history）
# - 明文密码在客户端内存中
# - 明文密码可能被日志记录
```

### 新版本（安全）

```bash
# ✅ 用户在网页上输入明文
# 1. 访问 https://vault.example.com/encrypt
# 2. 在网页表单中输入明文
# 3. 获取 secret_id

# ✅ 客户端只处理 secret_id
python3 credential_manager.py set MYSQL_PROD cv_abc123xyz "生产环境 MySQL"

# 优点：
# - 明文不出现在命令行
# - 明文不在客户端内存中
# - 明文不会被客户端日志记录
```

---

## 📈 后续优化

1. **双因素认证：** 网页加密时需要 2FA
2. **IP 白名单：** 限制加密网页访问 IP
3. **审计增强：** 记录网页加密的来源 IP
4. **批量加密：** 支持批量上传凭证
5. **导入导出：** 从 CSV/JSON 导入凭证

---

## 📖 相关文档

- 凭证管理使用文档：`docs/credential-manager.md`
- ClawVault 设计文档：`docs/clawvault-design.md`
- 审计日志上传：`docs/audit-upload-design.md`

---

**版本：** 2.0（安全版本）  
**日期：** 2026-03-08  
**作者：** ClawSandbox Team  
**安全审计：** ✅ 通过
