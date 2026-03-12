# ClawVault v2.0 - 最终目录结构

## 📁 清理后的目录结构

```
clawvault-server/
├── api/                        # API 服务（端口 8080）
│   ├── main.go                 # 主程序
│   ├── clawvault-api          # 可执行文件
│   ├── go.mod
│   ├── go.sum
│   ├── config.json            # 配置文件
│   ├── users.json             # AK/SK 用户配置
│   ├── api/
│   │   └── handler.go         # API 处理器
│   ├── middleware/
│   │   └── auth.go            # AK/SK 认证中间件
│   ├── service/
│   │   └── service.go         # 业务逻辑
│   ├── storage/
│   │   └── storage.go         # 文件存储
│   ├── config/
│   │   └── config.go          # 配置管理
│   └── data/                  # 数据目录
│       ├── secrets/           # 凭证存储
│       └── audit/             # 审计日志
│
└── console-server/             # Console 服务（端口 8081）
    ├── main.go                 # 主程序
    ├── console-server         # 可执行文件
    ├── console.db             # SQLite 数据库
    ├── go.mod
    ├── go.sum
    ├── api/
    │   ├── handler.go         # API 处理器
    │   ├── auth.go            # 认证 API
    │   ├── access_keys.go     # AK/SK 管理 API
    │   └── secrets.go         # 凭证查询 API
    ├── auth/
    │   └── jwt.go             # JWT 工具
    ├── database/
    │   └── database.go        # 数据库初始化
    ├── middleware/
    │   └── jwt.go             # JWT 认证中间件
    ├── models/
    │   └── models.go          # 数据模型
    └── web/                   # 前端页面（唯一位置）
        ├── login.html         # 登录页面
        ├── register.html      # 注册页面
        ├── dashboard.html     # 控制台首页
        ├── access-keys.html   # AK/SK 管理
        ├── secrets.html       # 凭证管理
        ├── audit-logs.html    # 审计日志
        └── encrypt.html       # 加密页面
```

---

## ✅ 清理说明

### 删除的目录
- ❌ `console/` - 旧的前端页面目录（已删除）

### 保留的目录
- ✅ `api/` - API 服务
- ✅ `console-server/` - Console 服务
- ✅ `console-server/web/` - 前端页面（唯一位置）

---

## 🌐 访问地址

### Console 服务（端口 8081）

**推荐路径：**
```
http://localhost:8081/login.html
http://localhost:8081/register.html
http://localhost:8081/dashboard.html
http://localhost:8081/access-keys.html
http://localhost:8081/secrets.html
http://localhost:8081/audit-logs.html
```

**兼容路径：**
```
http://localhost:8081/console/login.html
http://localhost:8081/console/register.html
http://localhost:8081/console/dashboard.html
http://localhost:8081/console/access-keys.html
http://localhost:8081/console/secrets.html
http://localhost:8081/console/audit-logs.html
```

---

## 📝 说明

1. **前端页面唯一位置：** `console-server/web/`
2. **Console 服务读取：** `./web/` 目录
3. **旧的 `console/` 目录已删除**
4. **所有路径都指向 `console-server/web/`**

---

## 🚀 启动服务

### API 服务
```bash
cd ~/.openclaw/workspace/skills/claw-sandbox/clawvault-server/api
./clawvault-api
```

### Console 服务
```bash
cd ~/.openclaw/workspace/skills/claw-sandbox/clawvault-server/console-server
./console-server
```

---

**版本：** 2.0.1  
**日期：** 2026-03-09  
**变更：** 清理重复的前端页面目录
