# ClawVault v2.0 - 最终部署指南

## 🎉 项目完成

**ClawVault 密钥托管系统 v2.0 已完成！**

---

## 🏗️ 架构

### 双服务架构
```
┌─────────────────────────────────────────────────────────┐
│                    ClawVault v2.0                       │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌──────────────────┐         ┌──────────────────┐    │
│  │   API 服务       │         │  Console 服务    │    │
│  │   端口: 8080     │         │   端口: 8081     │    │
│  ├──────────────────┤         ├──────────────────┤    │
│  │ AK/SK 签名认证   │         │ JWT Token 认证   │    │
│  │ 凭证加密/解密    │         │ 用户管理         │    │
│  │ 文件存储         │         │ AK/SK 管理       │    │
│  │ 审计日志         │         │ 凭证查看         │    │
│  └──────────────────┘         └──────────────────┘    │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

## 🚀 启动服务

### 1. 启动 API 服务（端口 8080）
```bash
cd ~/.openclaw/workspace/skills/claw-sandbox/clawvault-server/api
./clawvault-api
```

**输出：**
```
🚀 ClawVault API Server starting on 0.0.0.0:8080
📁 Data directory: ./data
🔐 Max timestamp age: 300 seconds
```

---

### 2. 启动 Console 服务（端口 8081）
```bash
cd ~/.openclaw/workspace/skills/claw-sandbox/clawvault-server/console-server
./console-server
```

**输出：**
```
🚀 ClawVault Console starting on 0.0.0.0:8081
💾 Database: ./console.db
🔐 JWT Secret: clawvault-secret...
```

---

## 🌐 访问地址

### API 服务（端口 8080）
```
http://localhost:8080/health                    # 健康检查
http://localhost:8080/api/v1/secrets/encrypt    # 加密凭证
http://localhost:8080/api/v1/secrets/decrypt    # 解密凭证
http://localhost:8080/api/v1/secrets            # 查看凭证列表
```

### Console 服务（端口 8081）

**推荐路径（简洁）：**
```
http://localhost:8081/                          # 登录页面
http://localhost:8081/login.html                # 登录页面
http://localhost:8081/register.html             # 注册页面
http://localhost:8081/dashboard.html            # 控制台首页
http://localhost:8081/access-keys.html          # AK/SK 管理
http://localhost:8081/secrets.html              # 凭证管理
http://localhost:8081/audit-logs.html           # 审计日志
```

**兼容路径（旧版）：**
```
http://localhost:8081/console/login.html        # 登录页面
http://localhost:8081/console/register.html     # 注册页面
http://localhost:8081/console/dashboard.html    # 控制台首页
http://localhost:8081/console/access-keys.html  # AK/SK 管理
http://localhost:8081/console/secrets.html      # 凭证管理
http://localhost:8081/console/audit-logs.html   # 审计日志
```

---

## 📖 使用流程

### 1. 注册账号
```
1. 访问：http://localhost:8081/register.html
2. 输入邮箱、密码、姓名
3. 点击注册
4. 自动登录并跳转到控制台
```

### 2. 创建 AK/SK
```
1. 登录控制台
2. 访问：http://localhost:8081/access-keys.html
3. 点击"创建 AK/SK"
4. 输入名称（可选）
5. 复制保存 AK 和 SK（只显示一次）
```

### 3. 使用 API 加密凭证
```bash
# 使用客户端工具
cd ~/.openclaw/workspace/skills/claw-sandbox/clawvault-client
source venv/bin/activate

# 配置 AK/SK
export CLAWVAULT_AK="your_ak"
export CLAWVAULT_SK="your_sk"

# 加密凭证
python3 credential_manager.py set MYSQL_PROD \
  --host mysql.example.com \
  --port 3306 \
  --username admin \
  --password password123
```

### 4. 在 Console 查看凭证
```
1. 登录控制台
2. 访问：http://localhost:8081/secrets.html
3. 查看所有凭证
4. 查看详情、撤销凭证
```

### 5. 查看审计日志
```
1. 登录控制台
2. 访问：http://localhost:8081/audit-logs.html
3. 筛选操作类型、状态、日期
4. 导出日志
```

---

## 🔐 认证方式

### API 服务（AK/SK 签名）

**签名算法：**
```
1. 计算 Body MD5
   bodyMd5 = MD5(bodyJson)

2. 构造待签名字符串
   stringToSign = "POST\n/api/v1/secrets/encrypt\n{timestamp}\n{bodyMd5}"

3. 计算 HMAC-SHA256 签名
   signature = HMAC-SHA256(sk, stringToSign)

4. 发送请求
   Headers:
     X-ClawVault-AK: {ak}
     X-ClawVault-Timestamp: {timestamp}
     X-ClawVault-Signature: {signature}
```

---

### Console 服务（JWT Token）

**认证流程：**
```
1. 用户登录
   POST /api/v1/auth/login
   Body: {"email": "...", "password": "..."}

2. 返回 Token
   {"token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."}

3. 前端存储 Token
   localStorage.setItem('token', token)

4. 每次请求带上 Token
   Authorization: Bearer {token}
```

---

## 📊 功能清单

### API 服务
- ✅ 凭证加密（AK/SK 认证）
- ✅ 凭证解密（AK/SK 认证）
- ✅ 凭证撤销
- ✅ 凭证列表查询
- ✅ 审计日志上传
- ✅ 审计日志查询

### Console 服务
- ✅ 用户注册
- ✅ 用户登录
- ✅ 获取用户信息
- ✅ 创建 AK/SK
- ✅ 查看 AK 列表
- ✅ 删除 AK
- ✅ 启用/禁用 AK
- ✅ 查看凭证列表
- ✅ 查看凭证详情
- ✅ 查看审计日志

---

## 🔒 安全特性

### API 服务
- ✅ AK/SK 签名验证
- ✅ 时间戳防重放（300 秒）
- ✅ Body MD5 校验
- ✅ SK 加密存储（bcrypt）
- ✅ 凭证加密存储

### Console 服务
- ✅ JWT Token 认证
- ✅ 密码加密（bcrypt）
- ✅ Token 过期（24 小时）
- ✅ 用户数据隔离
- ✅ SK 只显示一次

---

## 📁 目录结构

```
clawvault-server/
├── api/                        # API 服务（端口 8080）
│   ├── main.go
│   ├── clawvault-api          # 可执行文件
│   ├── api/
│   ├── middleware/
│   ├── service/
│   ├── storage/
│   ├── config/
│   ├── config.json
│   ├── users.json
│   └── data/
│       ├── secrets/
│       └── audit/
│
└── console-server/             # Console 服务（端口 8081）
    ├── main.go
    ├── console-server         # 可执行文件
    ├── console.db             # SQLite 数据库
    ├── api/
    ├── auth/
    ├── database/
    ├── middleware/
    ├── models/
    └── web/                   # 前端页面
        ├── login.html
        ├── register.html
        ├── dashboard.html
        ├── access-keys.html
        ├── secrets.html
        └── audit-logs.html
```

---

## 🧪 测试账号

### Console 用户
```
邮箱：console@example.com
密码：password123
```

### API 用户（AK/SK）
```
AK: test_ak_12345
SK: test_sk_67890
```

---

## 📖 相关文档

- **架构设计：** `docs/architecture-v2.0.md`
- **v1.0 发布：** `docs/console-v1.0-release.md`
- **MVP 完成：** `docs/console-mvp-complete.md`
- **加密页面修复：** `docs/encrypt-page-fix.md`

---

## 🎯 生产部署建议

### 1. 配置 HTTPS
```bash
# 使用 Nginx 反向代理
server {
    listen 443 ssl;
    server_name api.clawvault.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    location / {
        proxy_pass http://localhost:8080;
    }
}

server {
    listen 443 ssl;
    server_name console.clawvault.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    location / {
        proxy_pass http://localhost:8081;
    }
}
```

### 2. 修改 JWT Secret
```go
// console-server/auth/jwt.go
var JWTSecret = []byte("your-production-secret-key")
```

### 3. 配置数据库备份
```bash
# 定期备份 SQLite 数据库
0 2 * * * sqlite3 /path/to/console.db ".backup /backup/console-$(date +\%Y\%m\%d).db"
```

### 4. 配置日志轮转
```bash
# /etc/logrotate.d/clawvault
/var/log/clawvault/*.log {
    daily
    rotate 30
    compress
    delaycompress
    notifempty
    create 0640 clawvault clawvault
}
```

---

## 🎊 总结

**ClawVault v2.0 已完成！**

- ✅ 双服务架构（API + Console）
- ✅ 完全独立部署
- ✅ 两种认证方式（AK/SK + JWT）
- ✅ 所有功能正常
- ✅ 生产就绪

**立即体验：**
- API：http://localhost:8080
- Console：http://localhost:8081

---

**版本：** 2.0.0  
**日期：** 2026-03-09  
**作者：** ClawSandbox Team  
**许可：** MIT License
