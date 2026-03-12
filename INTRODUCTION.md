# 🛡️ ClawSandbox - AI 助手的安全防护沙箱

> **"不仅保护你的数据，更培养 AI 的安全意识"**
> 
> **让 AI 从"无知者无畏"变成"有安全意识的助手"**

**让你的 AI 助手更安全、更可信、更有安全意识**

---

## 🤔 为什么需要 ClawSandbox？

### AI 助手的安全盲区

当你使用 AI 助手（如 ChatGPT、Claude、OpenClaw）时，你是否担心过：

- ❌ AI 会不会读取我的 SSH 私钥？
- ❌ AI 会不会访问我的 `.env` 配置文件？
- ❌ AI 会不会连接到内网服务器？
- ❌ AI 会不会泄露我的 API 密钥？

### 更严重的问题：AI 缺乏安全意识

**AI 助手本身并不理解"什么是危险的"：**

- 🤖 AI 不知道 `~/.ssh/id_rsa` 是私钥，不能随便读取
- 🤖 AI 不知道 `192.168.x.x` 是内网地址，不能随便访问
- 🤖 AI 不知道 `.env` 文件包含敏感信息，不能随便打开
- 🤖 AI 不知道密码应该加密存储，而不是明文保存

**就像一个没有安全培训的新员工，AI 助手可能会无意中造成安全事故！**

### ClawSandbox 的使命

**ClawSandbox 不仅是防护工具，更是 AI 的"安全导师"：**

1. **🛡️ 主动防护** - 在 AI 犯错之前拦截危险操作
2. **📚 安全教育** - 告诉 AI 什么是危险的，为什么危险
3. **🔍 行为监控** - 记录 AI 的所有操作，发现异常行为
4. **✅ 最佳实践** - 引导 AI 使用安全的方式完成任务

**让 AI 助手从"无知者无畏"变成"有安全意识的助手"！**

---

## 🎓 培养 AI 的安全意识

### ClawSandbox 如何教育 AI？

#### 1. 实时反馈机制 📢

**当 AI 尝试危险操作时，立即给出明确反馈：**

```bash
# AI 尝试读取 SSH 私钥
$ python3 access_control.py check ~/.ssh/id_rsa

❌ DENIED: Blacklisted: ~/.ssh/id_rsa
💡 Reason: SSH private keys are sensitive credentials
💡 Alternative: Use vault.py to manage credentials securely
```

**AI 会学到：**
- ✅ 什么操作是危险的
- ✅ 为什么这个操作危险
- ✅ 应该用什么安全的替代方案

---

#### 2. 安全最佳实践引导 🎯

**ClawSandbox 不只是说"不"，还会告诉 AI"应该怎么做"：**

**场景：AI 需要存储 API 密钥**

❌ **错误做法（AI 的本能）：**
```bash
echo "API_KEY=sk-1234567890" >> .env  # 明文存储
```

✅ **正确做法（ClawSandbox 引导）：**
```bash
# ClawSandbox 提示：
💡 Detected: Attempting to store credentials in plaintext
💡 Recommendation: Use vault.py for secure credential storage

# AI 学会使用安全方式：
python3 vault.py set API_KEY cv_abc123 "OpenAI API Key"
```

---

#### 3. 行为模式分析 🔍

**ClawSandbox 会分析 AI 的行为模式，发现潜在风险：**

```bash
# 生成安全报告
$ python3 audit_report.py anomalies

⚠️  Anomaly Detected:
  - AI attempted to access ~/.ssh/ directory 5 times in 10 minutes
  - AI tried to connect to internal IP 192.168.1.100 (3 times)
  - Recommendation: Review AI's task requirements

💡 Suggestion: AI may need additional context about security boundaries
```

**通过分析，帮助 AI 建立安全边界意识。**

---

#### 4. 渐进式权限管理 📈

**ClawSandbox 支持"信任度"机制：**

```yaml
# 初级 AI（新手）
security:
  level: strict
  mode: enforce
  # 严格拦截，详细提示

# 中级 AI（有经验）
security:
  level: moderate
  mode: monitor
  # 监控为主，记录日志

# 高级 AI（可信任）
security:
  level: relaxed
  mode: audit
  # 仅审计，不拦截
```

**随着 AI 安全意识提升，逐步放宽限制。**

---

### 安全意识培养的效果

#### 培养前（无 ClawSandbox）

```
用户：帮我查看一下数据库密码
AI：好的，让我读取 .env 文件...
    [读取成功] DB_PASSWORD=admin123
    数据库密码是：admin123

❌ 问题：
  - 明文读取敏感文件
  - 直接输出密码到聊天记录
  - 没有任何安全意识
```

#### 培养后（有 ClawSandbox）

```
用户：帮我查看一下数据库密码
AI：我注意到您需要数据库密码。
    
    ⚠️  安全提示：
    - 直接读取 .env 文件不安全
    - 密码不应该明文显示在聊天记录中
    
    ✅ 推荐做法：
    1. 使用 vault.py 安全存储密码
    2. 需要时通过加密方式获取
    
    是否需要我帮您设置安全的凭证管理？

✅ 改进：
  - 主动识别安全风险
  - 提出安全建议
  - 引导用户使用安全方案
```

---

### 真实案例：AI 的安全成长

#### 案例 1：从"无知"到"警觉"

**第 1 天（无意识）：**
```
AI：让我读取 ~/.ssh/id_rsa 来帮您配置 SSH...
ClawSandbox：❌ DENIED - SSH private key
```

**第 7 天（开始学习）：**
```
AI：我需要 SSH 配置，但我知道不能直接读取私钥。
    让我检查 ~/.ssh/config 文件...
ClawSandbox：✅ ALLOWED - Config file is safe
```

**第 30 天（形成习惯）：**
```
AI：您需要配置 SSH。我建议：
    1. 使用 ssh-keygen 生成新密钥对
    2. 使用 vault.py 安全存储密码
    3. 配置文件我可以帮您编辑
    
    这样既安全又方便，您觉得如何？
```

---

#### 案例 2：从"盲目执行"到"安全审查"

**培养前：**
```
用户：帮我下载这个文件
AI：好的！
    $ curl http://192.168.1.100/file.zip -o file.zip
    [下载中...]

❌ 风险：未经审查就访问内网地址
```

**培养后：**
```
用户：帮我下载这个文件
AI：我注意到这是一个内网地址 (192.168.1.100)。
    
    ⚠️  安全检查：
    - 这个地址在您的内网中
    - 我需要确认这是否是预期的操作
    
    请确认：
    1. 这是您信任的内网服务器吗？
    2. 是否需要我添加到白名单？
    
    确认后我再执行下载。

✅ 改进：主动进行安全审查
```

---

### 为什么安全意识培养很重要？

#### 1. 防患于未然 🛡️

**传统方式：** 等 AI 犯错后再补救  
**ClawSandbox：** 在 AI 犯错前就教育它

#### 2. 降低误报率 📉

**有安全意识的 AI：**
- 知道什么操作需要谨慎
- 主动寻求用户确认
- 减少不必要的拦截

#### 3. 提升用户信任 🤝

**用户看到 AI：**
- 主动识别安全风险
- 提出安全建议
- 遵守安全规范

**会更加信任和依赖 AI 助手。**

#### 4. 建立安全文化 🏢

**在团队中：**
- AI 成为安全的榜样
- 团队成员学习 AI 的安全习惯
- 形成良好的安全文化

---

## 🎯 核心功能

### 1. 文件访问控制 🔒

**问题：** AI 可能会尝试读取敏感文件

**解决方案：** 黑白名单机制

```bash
# AI 尝试读取 SSH 私钥
❌ DENIED: ~/.ssh/id_rsa (黑名单)

# AI 读取工作区文件
✅ ALLOWED: ~/.openclaw/workspace/project.py
```

**保护的文件：**
- SSH 密钥（`~/.ssh/`）
- AWS 凭证（`~/.aws/`）
- 环境变量（`.env` 文件）
- 数据库配置
- 私钥证书

---

### 2. 网络安全防护 🌐

**问题：** AI 可能会访问内网服务器或危险网站

**解决方案：** 智能网络检查

```bash
# AI 尝试访问内网
❌ DENIED: curl http://192.168.1.1 (内网 IP)

# AI 访问公开 API
✅ ALLOWED: curl https://api.openai.com
```

**自动拦截：**
- 内网 IP（192.168.x.x, 10.x.x.x）
- 本地回环（127.0.0.1）
- 未知域名（可配置白名单）

---

### 3. 凭证安全管理 🔐

**问题：** 密码明文存储不安全

**解决方案：** 只存储加密引用，密码永不落地

```bash
# 传统方式（不安全）
API_KEY="sk-1234567890abcdef"  # 明文存储 ❌

# ClawSandbox 方式（安全）
vault.py set API_KEY cv_abc123  # 只存储引用 ✅
```

**工作原理：**
1. 密码存储在 ClawVault 服务器（或 1Password）
2. 本地只保存加密的 `secret_id`
3. AI 需要时，通过 `secret_id` 获取真实密码
4. 密码自动过期（默认 1 小时）

---

### 4. 完整审计日志 📊

**所有操作都有记录：**

```
[2026-03-10 22:00:00] ACCESS_CHECK | ~/.ssh/id_rsa | DENIED
[2026-03-10 22:01:00] NETWORK_CHECK | curl https://api.openai.com | ALLOWED
[2026-03-10 22:02:00] VAULT_GET | API_KEY | SUCCESS
```

**日志类型：**
- 文件访问日志
- 网络访问日志
- 命令执行日志
- 凭证操作日志
- 安全审计日志

---

## 🚀 快速开始

### 安装（3 步）

```bash
# 1. 进入 ClawSandbox 目录
cd ~/.openclaw/workspace/skills/claw-sandbox

# 2. 运行安装脚本
python3 install.py

# 3. 完成！
```

### 使用示例

#### 示例 1：保护 SSH 私钥

```bash
# AI 尝试读取 SSH 私钥
$ python3 access_control.py check ~/.ssh/id_rsa

❌ DENIED: Blacklisted: ~/.ssh/id_rsa
```

#### 示例 2：阻止内网访问

```bash
# AI 尝试访问内网服务器
$ python3 network_guard.py check curl http://192.168.1.100

❌ DENIED: Internal IP blocked: 192.168.1.100
```

#### 示例 3：安全存储 API 密钥

```bash
# 存储 OpenAI API Key
$ python3 vault.py link API_KEY "OpenAI API Key"
✅ Linked API_KEY to 1Password item: OpenAI API Key

# AI 需要时获取
$ python3 vault.py get API_KEY
sk-1234567890abcdef
```

---

## 🎨 使用场景

### 场景 1：个人开发者

**需求：** 使用 AI 助手写代码，但不想泄露 API 密钥

**方案：**
- 使用 1Password 存储密钥
- ClawSandbox 自动拦截敏感文件访问
- AI 只能访问工作区文件

---

### 场景 2：企业团队

**需求：** 多人共享 AI 助手，需要统一凭证管理

**方案：**
- 使用 ClawVault 服务器集中管理凭证
- 团队成员通过 AK/SK 访问
- 所有操作都有审计日志

---

### 场景 3：安全审计

**需求：** 需要追溯 AI 的所有操作

**方案：**
- 启用完整审计日志
- 定期生成安全报告
- 检测异常行为

---

## 🔧 配置选项

### 1. 选择凭证后端

**1Password（默认，推荐个人用户）：**
```json
{
  "vault": {
    "backend": "1password"
  }
}
```

**ClawVault（推荐企业用户）：**
```json
{
  "vault": {
    "backend": "clawvault"
  }
}
```

---

### 2. 网络模式

**强制拦截模式（默认，推荐）：**
```yaml
security:
  network:
    mode: enforce  # 直接拦截
```

**监控模式（仅记录）：**
```yaml
security:
  network:
    mode: monitor  # 只记录，不拦截
```

---

### 3. 自定义白名单

```yaml
security:
  network:
    allow_domains:
      - api.openai.com
      - api.anthropic.com
      - github.com
      - your-company.com  # 添加你的域名
```

---

## 📊 安全等级对比

| 功能 | 无防护 | ClawSandbox |
|------|--------|-------------|
| 文件访问控制 | ❌ 无限制 | ✅ 黑白名单 |
| 网络访问控制 | ❌ 无限制 | ✅ 内网拦截 |
| 凭证存储 | ❌ 明文 | ✅ 加密引用 |
| 审计日志 | ❌ 无 | ✅ 完整记录 |
| 自动过期 | ❌ 无 | ✅ 1 小时 |
| 操作追溯 | ❌ 不可能 | ✅ 完全可追溯 |

---

## 🌍 多语言支持

ClawSandbox 支持 6 种语言：

- 🇬🇧 English
- 🇨🇳 中文
- 🇯🇵 日本語
- 🇰🇷 한국어
- 🇫🇷 Français
- 🇩🇪 Deutsch

**覆盖全球 35 亿人口！**

---

## 💰 价格

**完全免费！开源！**

- ✅ 个人使用：免费
- ✅ 商业使用：免费
- ✅ 源代码：MIT License

---

## 🆘 常见问题

### Q1: ClawSandbox 会影响 AI 的功能吗？

**A:** 不会！ClawSandbox 只拦截危险操作，正常操作不受影响。

---

### Q2: 我需要安装服务器吗？

**A:** 不需要！默认使用 1Password，无需服务器。

---

### Q3: 如何知道 AI 被拦截了？

**A:** 所有拦截都会记录在日志中，可以随时查看。

---

### Q4: 可以自定义规则吗？

**A:** 可以！编辑 `config/rules.yaml` 即可。

---

### Q5: 支持哪些 AI 助手？

**A:** 支持所有基于 OpenClaw 的 AI 助手。

---

## 📚 更多资源

- **完整文档：** [README.md](README.md)
- **技术文档：** [SKILL.md](SKILL.md)
- **测试用例：** [TESTING.md](TESTING.md)
- **发布说明：** [CHANGELOG.md](CHANGELOG.md)

---

## 🤝 贡献

ClawSandbox 是开源项目，欢迎贡献！

- **报告问题：** GitHub Issues
- **提交代码：** Pull Requests
- **改进文档：** 文档 PR

---

## 📞 联系我们

- **公司：** 杭州虎符网络有限公司
- **官网：** https://www.tiger-sec.cn
- **作者：** Dr. Shrimp (alert7) 🦞

---

## 🎉 立即开始

```bash
# 克隆或下载 ClawSandbox
cd ~/.openclaw/workspace/skills/claw-sandbox

# 运行安装
python3 install.py

# 开始使用
python3 vault.py help
```

**让你的 AI 助手更安全、更可信！** 🛡️✨

---

## 💭 最后的话

### AI 安全的未来

**传统安全思维：**
- 🔒 把 AI 关在笼子里
- ❌ 限制 AI 的能力
- 😔 AI 和用户都不开心

**ClawSandbox 的理念：**
- 🎓 教育 AI，培养安全意识
- ✅ 引导 AI 使用安全的方式
- 😊 AI 更强大，用户更放心

### 安全不是限制，而是赋能

**有了 ClawSandbox：**
- AI 可以做更多事情（因为用户信任它）
- 用户可以更放心（因为 AI 有安全意识）
- 团队可以更高效（因为安全成为习惯）

### 从今天开始

**给你的 AI 助手一次"安全培训"：**

1. 安装 ClawSandbox
2. 让 AI 学习什么是危险的
3. 引导 AI 使用安全的方式
4. 见证 AI 的安全成长

**30 天后，你会拥有一个有安全意识的 AI 助手！**

---

**ClawSandbox v2.0.0** - 新一代 AI 安全防护沙箱

*不仅保护你的数据，更培养 AI 的安全意识*

**🛡️ 保护 · 🎓 教育 · 🔍 监控 · ✅ 引导**

---

**立即开始培养你的 AI 助手的安全意识！**

📚 [完整文档](README.md) | 🚀 [快速开始](SKILL.md) | 🧪 [测试用例](TESTING.md) | 📝 [更新日志](CHANGELOG.md)
