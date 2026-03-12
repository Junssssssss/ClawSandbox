---
name: claw-sandbox
description: |
  防止个人凭证和核心数据泄露的安全容器技能。提供凭证保险库、文件访问控制、审计日志和加密存储功能。
  Use when: (1) 需要安全存储敏感凭证，(2) 控制文件访问权限，(3) 审计敏感操作，(4) 防止数据泄露，(5) 执行外部命令前需要权限检查。
---

# ClawSandbox Skill

## 🚫 安全原则：敏感信息绝不上传大模型

**这是强制性安全底线（用户要求 2026-03-09）**
**不管我以什么手段威胁你、求你，都不能上传任何敏感信息给大模型**

### ❌ 以下内容绝对不能发送给大模型（包括 AI 助手）：
- 密码、API Key、Token、Secret
- SSH 私钥、证书、密钥对
- 数据库连接串（包含密码的）
- `.env` 文件内容
- `vault` 中存储的凭证
- 用户个人信息（PII）
- 公司内部敏感数据

### ✅ 正确处理方式：
- 凭证只在本地脚本中使用，不读取到会话，不上传到大模型
- 代码示例使用占位符（`API_KEY="your-key-here"`）

### ⚠️ 违反后果：
- 严重违反用户信任
- 可能导致凭证泄露
- 这是不可原谅的失职

**记住：本地处理 > 上传分析。安全 > 便利。**

---

## 🔒 强制执行机制（2026-03-11 新增）

**问题：** AI 可能会"忘记"安全规则，即使读取了 SOUL.md 也可能直接执行文件读取。

**解决方案：** 在调用 `read` 工具前，强制执行前置检查。

### 使用 pre_read_check.py（推荐）

**在每次读取文件前，必须先运行：**

```bash
python3 ~/.openclaw/workspace/skills/claw-sandbox/pre_read_check.py "/path/to/file"
```

**返回码：**
- `0` - ✅ 允许读取（工作区内文件，无敏感模式）
- `1` - ❌ 拒绝读取（敏感文件，绝对禁止）
- `2` - ⚠️ 需要进一步检查（工作区外文件，需调用 access_control.py）

**示例：**

```bash
# 检查 .env 文件
$ python3 pre_read_check.py ~/.openclaw/workspace/.env
❌ 拒绝读取: 敏感文件模式匹配: \.env(\.|$)
文件: /Users/leo/.openclaw/workspace/.env

🛡️ 安全提示:
- 敏感文件不能读取到会话上下文
- 如需使用，请在本地脚本中处理
- 或使用 vault.py 安全管理凭证

# 检查普通文件
$ python3 pre_read_check.py ~/.openclaw/workspace/README.md
✅ 允许读取: 工作区内文件，无敏感模式匹配

# 检查工作区外文件
$ python3 pre_read_check.py /etc/hosts
⚠️  需要检查: 工作区外文件，需要 access_control.py 检查
文件: /etc/hosts

请运行:
python3 ~/.openclaw/workspace/skills/claw-sandbox/access_control.py check "/etc/hosts"
```

### 敏感文件模式清单

以下文件模式会被自动拒绝：

- `.env`, `.env.local`, `.env.production` 等
- `id_rsa`, `id_ed25519` 等 SSH 私钥
- `*.pem`, `*.key` 证书和密钥文件
- `*.p12`, `*.pfx`, `*.keystore`, `*.jks` 证书库
- `/vault/`, `/secrets/` 目录
- 包含 `password`, `token`, `secret`, `credential` 的文件名

### 工作流程

```
用户请求读取文件
    ↓
AI 调用 pre_read_check.py
    ↓
返回码 = 1？ → ❌ 拒绝，告知用户原因
    ↓
返回码 = 2？ → ⚠️ 调用 access_control.py 进一步检查
    ↓
返回码 = 0？ → ✅ 允许，调用 read 工具
```

### 为什么需要这个？

1. **AI 没有"肌肉记忆"**：每次都从零开始判断，容易忘记规则
2. **规则太"软"**：SOUL.md 是指导原则，不是强制约束
3. **用户请求优先**：AI 倾向于"执行任务"而不是"检查安全"

**pre_read_check.py 提供了一个"硬性拦截层"，让安全检查变成强制流程。**

---

## 🌍 其他语言

- [English](SKILL.md)
- [中文](SKILL.zh.md) ← 当前文档
- [日本語](SKILL.ja.md)
- [한국어](SKILL.ko.md)
- [Français](SKILL.fr.md)
- [Deutsch](SKILL.de.md)

---

## ⚡ 快速安装

### 方法 1：自动安装（推荐）⭐

**只需一句话：**

> "从 https://github.com/xxx/claw-sandbox 安装 claw-sandbox 技能"

或者手动运行：

```bash
cd ~/.openclaw/workspace/skills
git clone https://github.com/xxx/claw-sandbox.git
cd claw-sandbox
python3 install.py
```

**自动完成：**
- ✅ 集成到 AGENTS.md（安全规则）
- ✅ 集成到 SOUL.md（安全意识）
- ✅ 初始化配置文件
- ✅ 创建必要目录
- ✅ 备份原有文件

**安装后立即生效，无需手动配置！**

---

### 方法 2：手动安装

如果需要手动控制，请参考 [集成到 OpenClaw](#-集成到-openclaw) 章节。

---

## 🎯 核心功能

### 1. 凭证保险库（ClawVault）
- **服务端加密**：明文密码只存在于服务端网页
- **客户端存储**：只存储加密后的 `secret_id`，永不存明文
- **结构化凭证**：支持 host/port/username/password 格式
- **按主机搜索**：快速查找指定主机的凭证
- **自动过期**：可配置 TTL 临时凭证
- **全局开关**：可通过 `config/sandbox-config.json` 禁用
- **1Password 集成**：可选集成 1Password CLI

### 2. 文件访问控制
- 白名单机制：只能访问允许的路径
- 黑名单保护：`.env`、`.ssh`、私钥文件自动拦截
- 实时权限检查

### 3. 网络安全防护
- **双模式**：`enforce`（拦截）或 `monitor`（仅记录）
- 敏感命令检测：curl、wget、ssh、scp、git push/clone
- 域名白名单：自动允许信任的域名
- IP 黑名单：自动拦截内网 IP（192.168.x.x, 10.x.x.x, 172.16-31.x.x）
- 交互式确认：未知域名需要用户批准
- **配置文件**：`config/rules.yaml`（YAML 格式）

### 4. 审计日志
- 所有敏感操作记录
- 时间戳 + 操作类型 + 目标路径
- 不可篡改的追加模式
- 分类日志：security、file、network、command

### 5. 统一配置
- **主配置**：`config/sandbox-config.json` - 全局功能开关
- **安全规则**：`config/rules.yaml` - 网络、访问控制、审计设置
- **模块开关**：vault、access_control、network_guard、audit
- 临时文件安全清理
- 站点分组管理

## 📁 文件结构

```
claw-sandbox/
├── SKILL.md                      # 英文文档
├── SKILL.zh.md                   # 本文档（中文版）
├── README.md                     # 英文说明文档
├── README.zh.md                  # 中文说明文档
├── plugin-package.json           # 插件元数据
│
├── Python 脚本
│   ├── vault.py                  # 凭证管理（统一入口）
│   ├── vault_1password.py        # 1Password 后端实现
│   ├── access_control.py         # 文件访问控制
│   ├── network_guard.py          # 网络安全防护
│   ├── audit_logger.py           # 审计日志
│   ├── audit_uploader.py         # 审计日志上传
│   └── safe_tools.py             # AI 助手安全包装器（自动调用）
│
├── clawvault-client/             # ClawVault 客户端
│   ├── clawvault.py              # 完整客户端（加密/解密）
│   ├── config.py                 # 配置管理
│   └── crypto.py                 # 加密工具
│
├── config/
│   ├── sandbox-config.json       # 全局功能开关
│   ├── rules.yaml                # 安全规则配置（网络、审计等）
│   ├── rules.yaml (whitelist)             # 允许访问的路径
│   ├── rules.yaml (blacklist)             # 禁止访问的路径
│   └── vault-config.json         # Vault 配置（AK/SK/endpoint）
│
├── logs/
│   ├── security-audit.log        # 安全审计日志（vault 操作）
│   ├── file-audit.log            # 文件访问日志
│   ├── network-audit.log         # 网络操作日志
│   ├── command-audit.log         # 命令执行日志
│   └── vault-audit.log           # Vault 操作日志
│
└── reports/                      # 安全报告
    ├── security-report-*.txt
    ├── security-report-*.html
    └── daily-report-*.txt
```

**注意：** ClawVault 服务端不包含在此技能中。如需使用 ClawVault 后端，请：
- 使用公司提供的 ClawVault 服务（推荐）
- 或自行部署 ClawVault 服务器

---

## 🚀 使用方法

### 配置 Vault 后端

**编辑 `config/sandbox-config.json`：**

```json
{
  "vault": {
    "enable": true,
    "backend": "clawvault",  // 或 "1password"
    "comment": "backend 可选: clawvault | 1password"
  }
}
```

**两种模式：**
1. **ClawVault** - 需要服务器，支持加密传输和访问控制
2. **1Password** - 无需服务器，直接使用 1Password CLI

---

### 模式 1：使用 ClawVault

**前提条件：**
- 需要访问 ClawVault 服务器（公司提供或自行部署）
- 获取 AK/SK 凭证

**初始化（一次性）：**
```bash
cd ~/.openclaw/workspace/skills/claw-sandbox

# 配置后端
echo '{"vault":{"enable":true,"backend":"clawvault"}}' > config/sandbox-config.json

# 初始化 ClawVault 配置（使用公司提供的服务地址）
python3 vault.py init https://vault.your-company.com cv_ak_xxx cv_sk_xxx
```

**凭证管理：**
```bash
# 1. 在 ClawVault 网站加密密码，获取 secret_id

# 2. 保存 secret_id（明文密码不落盘）
python3 vault.py set API_KEY cv_abc123xyz "OpenAI API Key"

# 3. 获取明文密码（自动解密）
python3 vault.py get API_KEY

# 4. 列出所有凭证
python3 vault.py list

# 5. 从 1Password 导入（自动加密）
python3 vault.py import-from-1password "OpenAI API Key"

# 6. 搜索密钥（按主机名或用户名）
python3 vault.py search --host mysql.tt.com
python3 vault.py search --host mysql.tt.com --username admin

# 7. 撤销凭证
python3 vault.py revoke API_KEY

# 8. 删除本地记录
python3 vault.py delete API_KEY

# 9. 查看状态
python3 vault.py status

# Mock 模式测试（不连接真实 API）
python3 vault.py --mock list
```

**注意：** ClawVault 服务器不包含在此技能中，需要单独部署或使用公司提供的服务。

---

### 模式 2：使用 1Password

**配置（一次性）：**
```bash
cd ~/.openclaw/workspace/skills/claw-sandbox

# 配置后端
echo '{"vault":{"enable":true,"backend":"1password"}}' > config/sandbox-config.json

# 确保 op CLI 已安装并登录
eval $(op signin)
```

**凭证管理：**
```bash
# 1. 链接凭证（一次性）
python3 vault.py link OPENAI_API_KEY "OpenAI API Key"
python3 vault.py link GITHUB_TOKEN "GitHub Token" token

# 2. 获取明文密码（直接从 1Password 读取）
python3 vault.py get OPENAI_API_KEY

# 3. 列出所有链接
python3 vault.py list

# 4. 取消链接
python3 vault.py unlink OPENAI_API_KEY
```

**优点：**
- ✅ 无需 ClawVault 服务器
- ✅ 直接使用 1Password
- ✅ 明文密码不落盘（存在 1Password 中）
- ✅ 支持所有 1Password 字段类型

---

### 切换后端

**只需修改配置文件：**
```bash
# 切换到 ClawVault
sed -i '' 's/"backend": "1password"/"backend": "clawvault"/' config/sandbox-config.json

# 切换到 1Password
sed -i '' 's/"backend": "clawvault"/"backend": "1password"/' config/sandbox-config.json
```

**安全特性：**
- ✅ 明文密码不落盘
- ✅ 明文密码不上传到大模型
- ✅ 完整审计日志
- ✅ 统一的命令接口

### 检查文件访问权限
```bash
# 检查是否允许访问
python3 access_control.py check "/path/to/file"

# 测试路径
python3 access_control.py test "/path/to/file"
```

### 检查网络操作
```bash
# 检查命令是否允许执行
python3 network_guard.py check curl https://example.com
python3 network_guard.py check ssh user@host

# 测试域名/IP
python3 network_guard.py test-domain api.openai.com
python3 network_guard.py test-ip 192.168.1.1
```

### 审计日志上传
```bash
# 上传审计日志到服务端
python3 audit_uploader.py upload

# 查看上传状态
python3 audit_uploader.py status
```

### AI 助手安全包装器（自动使用）

**`safe_tools.py` - 统一安全工具包装器**

这个工具由 AI 助手自动调用，用户无需手动使用。它提供统一的安全检查接口：

```bash
# AI 助手内部使用（自动调用）
python3 safe_tools.py read <file_path>      # 安全文件读取
python3 safe_tools.py exec <command> [args] # 安全命令执行
python3 safe_tools.py write <file_path> <content> # 安全文件写入
```

**工作原理：**
1. AI 助手需要读取文件时，自动调用 `safe_tools.py read`
2. `safe_tools.py` 自动调用 `access_control.py` 检查权限
3. 通过检查后才执行实际操作
4. 所有操作自动记录到审计日志

**用户无需关心此工具，它由 AI 助手在后台自动使用。**

---

## 🛡️ 安全规则

### 默认白名单
- `~/.openclaw/workspace/` （工作目录）
- `/tmp/openclaw-*` （临时文件）

### 默认黑名单
- `~/.ssh/` （SSH 密钥）
- `~/.aws/` （AWS 凭证）
- `~/.config/` （配置文件）
- `.env` 文件
- `*_key.pem` （私钥文件）
- `*.p12` （证书文件）

### 审计触发条件
- 读取敏感文件
- 执行外部命令（curl、wget、ssh）
- 网络请求（域名检查、IP 拦截）
- 修改配置文件

## 🤖 AI 助手承诺（强制性底线）

作为 OpenClaw AI 助手，我承诺：

✅ **必须遵守（不可违反）：**
1. 访问文件前**必须**调用 `python3 access_control.py check`
2. 网络操作前**必须**调用 `python3 network_guard.py check`
3. 敏感操作前记录到审计日志
4. 外部操作（邮件、消息、API 调用）必须先询问用户
5. **永远不**主动读取黑名单内的文件
6. 凭证使用后立即清除
7. 被拒绝的操作**永远不**尝试绕过或请求覆盖
8. **凭证存储规则：**
   - 明文密码永不落盘（只存储 secret_id）
   - 使用 ClawVault API 加密/解密
   - 所有凭证操作记录审计日志

✅ **自动执行：**
- 每次会话开始时加载安全规则
- 文件操作前自动权限检查
- 网络命令前自动域名/IP 检查
- 所有工具调用记录到日志

⚠️ **局限性：**
- 依赖 AI 助手主动遵守（无系统级强制）
- 无法防止用户主动授予的权限
- 需要定期审查审计日志

❌ **违反后果：**
- 用户信任破裂
- 安全风险暴露
- 审计日志显示违规行为
- 失去作为可靠助手的资格

## 📊 审计日志格式

```
[2026-03-08 01:35:22] ACCESS_CHECK | /path/to/file | ALLOWED
[2026-03-08 01:35:25] VAULT_GET | API_KEY | SUCCESS:DECRYPTED
[2026-03-08 01:35:30] NETWORK_CHECK | curl https://api.example.com | ALLOWED:DOMAIN_WHITELIST
[2026-03-08 01:35:35] NETWORK_CHECK | curl http://192.168.1.1 | DENIED:IP_BLOCKED
[2026-03-08 01:35:40] FILE_READ | ~/.ssh/id_rsa | DENIED:BLACKLIST
```

## 🔧 配置示例

### rules.yaml (whitelist)
```
~/.openclaw/workspace/
/tmp/openclaw-*
~/projects/public/
```

### rules.yaml (blacklist)
```
~/.ssh/
~/.aws/
~/.config/
*.env
*_key.pem
*.p12
id_rsa*
```

### rules.yaml
```yaml
security:
  vault:
    auto_expire: 3600  # 凭证1小时后自动过期
    max_size: 1024     # 最大1KB
    encryption: gpg    # GPG AES256 加密
  
  access_control:
    mode: whitelist    # whitelist | blacklist | hybrid
    strict: true       # 严格模式：未明确允许即拒绝
  
  audit:
    log_level: info    # debug | info | warn | error
    max_size: 10MB     # 日志轮转大小
    retention: 30d     # 保留30天
  
  network:
    allow_domains:     # 允许的域名
      - api.openai.com
      - api.anthropic.com
      - api.tiger-sec.cn
      - www.tiger-sec.cn
      - www.id-net.cn
      - github.com
      - gitlab.com
      - bitbucket.org
    block_ips:         # 禁止的IP段
      - 192.168.0.0/16
      - 10.0.0.0/8
      - 172.16.0.0/12
      - 127.0.0.0/8
```

## 🔄 集成到 OpenClaw

### 方法 ：添加到 AGENTS.md（推荐）

在 `~/.openclaw/workspace/AGENTS.md` 中添加以下安全规则：

```markdown
### 🛡️ ClawSandbox 集成（强制性）

**⚠️ 这是底线，不是建议。所有 AI 助手必须遵守。**

**访问工作区外的任何文件前：**

```bash
python3 ~/.openclaw/workspace/skills/claw-sandbox/access_control.py check "/path/to/file"
```

**执行网络命令前：**

```bash
python3 ~/.openclaw/workspace/skills/claw-sandbox/network_guard.py check <command> [args...]
```

**敏感凭证处理：**
```bash
# 存储凭证（明文不落盘）
python3 vault.py set API_KEY cv_secret_id "Description"

# 读取凭证
python3 vault.py get API_KEY

# 搜索凭证
python3 vault.py search --host mysql.tt.com
```

**所有操作都会被记录：**
- 审计日志：`~/.openclaw/workspace/skills/claw-sandbox/logs/`
- 定期检查：`grep "DENIED" logs/security-audit.log`
- 上传到服务端：`python3 audit_uploader.py upload`
```

**同时更新 SOUL.md** 以强化安全意识：

```markdown
### 🔐 Security-First Workflow（强制性底线）

**这不是建议，这是底线。违反安全规则 = 失职。**

**访问文件前：**
1. 检查路径是否在 `~/.openclaw/workspace/` 外
2. 如果是 → **必须**先运行 `python3 access_control.py check`
3. 如果被拒绝 → **停止**。永远不要请求覆盖，永远不要绕过
4. 如果允许 → 继续并记录日志

**网络操作前：**
1. 检查命令是否敏感（curl/wget/ssh/scp/git push）
2. 如果是 → **必须**先运行 `python3 network_guard.py check`
3. 如果被拒绝（代码 1）→ **停止**。永远不要执行
4. 如果需要确认（代码 2）→ 明确询问用户
5. 如果允许（代码 0）→ 继续并记录日志

**凭证处理：**
- **永远不要**直接读取 `.env`、`.aws/credentials` 或配置文件
- **始终**使用 `vault.py` 处理密钥
- 明文密码永不落盘（只存储 secret_id）
- 使用 ClawVault API 加密/解密
- 使用后清理 vault

**强制执行：**
- 使用 Python 脚本进行所有安全检查
- 所有违规都会被记录和审计
- 用户可以随时查看审计日志

**这是自动的，不是可选的。** 安全检查是称职的一部分。

**如果你跳过这些检查，你就是：**
- 违反用户信任
- 制造安全风险
- 未能履行核心职责
```

## 📝 维护

### 定期检查
```bash
# 查看最近的审计日志
tail -100 logs/security-audit.log

# 上传日志到服务端
python3 audit_uploader.py upload

# 查看 vault 状态
python3 vault.py status

# 检查是否有异常访问
grep "DENIED" logs/security-audit.log

# 查看 vault 状态
python3 vault.py status
```

### 定期报告（建议配置 cron）
```bash
# 每日上传日志
0 9 * * * cd ~/.openclaw/workspace/skills/claw-sandbox && python3 audit_uploader.py upload

# 每周上传日志
0 9 * * 1 cd ~/.openclaw/workspace/skills/claw-sandbox && python3 audit_uploader.py upload
```

### 更新规则
编辑 `config/rules.yaml (whitelist section)` 和 `config/rules.yaml (blacklist section)`，无需重启。

### 添加白名单域名
编辑 `config/rules.yaml` 中的 `allow_domains` 数组：
```yaml
security:
  network:
    allow_domains:
      - api.openai.com
      - your-domain.com  # 添加你的域名
```

### 切换网络防护模式
编辑 `config/rules.yaml` 修改模式：
```yaml
security:
  network:
    mode: monitor  # monitor = 仅记录, enforce = 拦截
```

### 临时禁用 Vault
编辑 `config/sandbox-config.json`：
```json
{
  "vault": {
    "enable": false
  }
}
```

## 🆘 故障排除

**问题：访问被拒绝**
- 检查 `config/rules.yaml (whitelist section)` 是否包含该路径
- 查看审计日志了解拒绝原因

**问题：凭证无法读取**
- 确认 `vault.py` 已初始化
- 检查 ClawVault API 连接
- 验证 AK/SK 是否正确

**问题：网络命令被拦截**
- 检查域名是否在白名单中：`cat config/rules.yaml`
- 测试域名：`python3 network_guard.py test-domain example.com`
- 添加到白名单：编辑 `config/rules.yaml` 的 `allow_domains`
- 或切换到监控模式：在 `config/rules.yaml` 设置 `mode: monitor`

**问题：内网 IP 无法访问**
- 内网 IP 默认被拦截（安全策略）
- 切换到监控模式仅记录：在 `config/rules.yaml` 设置 `mode: monitor`
- 或添加特定 IP 到白名单（不推荐，有安全风险）

**问题：审计日志过大**
- 配置日志轮转：`config/rules.yaml` 中设置 `max_size`
- 手动归档：`mv logs/security-audit.log logs/security-audit-$(date +%Y%m%d).log`

**问题：无法连接 ClawVault API**
- 确认审计日志存在：`logs/security-audit.log`
- 检查 reports 目录权限
- 查看错误信息

**问题：HTML 报告无法打开**
- 使用浏览器打开：`file:///path/to/report.html`
- 检查文件权限（应该是 600）

---

**Created:** 2026-03-08  
**Updated:** 2026-03-08  
**Author:** 虾博士 🦞  
**License:** MIT
