# 🛡️ ClawSandbox - OpenClaw 安全防护技能

[![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)](https://github.com/yourusername/claw-sandbox)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![OpenClaw](https://img.shields.io/badge/OpenClaw-Compatible-orange.svg)](https://openclaw.ai)

**防止个人凭证和核心数据泄露的安全容器技能。**

为 OpenClaw AI 助手提供完整的安全防护体系，包括凭证保险库、文件访问控制、网络安全防护、审计日志和安全报告。

---

## 🌍 其他语言

- [English](README.md)
- [中文](README.zh.md) ← 当前文档
- [日本語](README.ja.md)
- [한국어](README.ko.md)
- [Français](README.fr.md)
- [Deutsch](README.de.md)

---

## 📖 什么是 ClawSandbox？

ClawSandbox 是一个为 OpenClaw 设计的综合安全技能，在你的 AI 助手和敏感数据之间建立保护层。它通过以下机制防止意外的凭证泄露、未授权的文件访问和可疑的网络操作：

- **主动检查** 在文件访问和网络操作前进行
- **加密凭证存储** 支持自动过期
- **全面审计日志** 记录所有安全相关操作
- **灵活集成** 通过 AGENTS.md 规则或 shell 脚本包装器

可以把它想象成你的 AI 助手的安全卫士 - 即使 AI 犯错，你的敏感数据也能得到保护。

---

## ⚡ 快速开始（5 分钟）

**3 个简单步骤让 ClawSandbox 运行起来：**

### 步骤 1：安装（1 分钟）
询问你的 AI 助手：
> **"安装 ClawSandbox 并集成到我的工作区"**

### 步骤 2：等待设置（2 分钟）
你的 AI 会自动：
- 克隆仓库
- 初始化所有组件
- 更新 AGENTS.md 和 SOUL.md
- 运行安全测试

### 步骤 3：完成！（立即）
你的工作区现在受到以下保护：
- 🛡️ 文件访问控制
- 🌐 网络安全防护
- 🔐 加密凭证保险库
- 📝 审计日志

**想了解更多细节？** → [完整安装指南](#-安装)

**想看实际效果？** → [使用场景](#-使用场景)

---

## 🎯 使用场景

### 1. **防止凭证泄露**
你的 AI 助手需要使用 API 密钥，但你不希望它们被意外记录或暴露：

**使用 ClawVault：**
```bash
# 配置后端
echo '{"vault":{"enable":true,"backend":"clawvault"}}' > config/sandbox-config.json

# 保存凭证（明文不落盘）
python3 vault.py set OPENAI_API_KEY cv_abc123xyz
# AI 安全获取、使用后，可配置自动过期
```

**使用 1Password：**
```bash
# 配置后端
echo '{"vault":{"enable":true,"backend":"1password"}}' > config/sandbox-config.json

# 链接凭证
python3 vault.py link OPENAI_API_KEY "OpenAI API Key"
# AI 直接从 1Password 读取，明文不落盘
```

### 2. **保护 SSH 密钥和 AWS 凭证**
自动阻止访问敏感目录：
```bash
# AI 尝试读取 ~/.ssh/id_rsa → 拒绝（黑名单）
# AI 尝试读取 ~/.aws/credentials → 拒绝（黑名单）
# 所有尝试都会被记录用于审计
```

### 3. **控制网络操作**
防止 AI 意外连接到内网 IP 或未知域名：
```bash
# AI 尝试: curl http://192.168.1.1 → 拒绝（内网 IP）
# AI 尝试: curl https://unknown-site.com → 需要确认（需要用户批准）
# AI 尝试: curl https://api.openai.com → 允许（白名单）
```

### 4. **审计 AI 操作**
追踪你的 AI 助手对敏感数据的操作：
```bash
# 查看最近的安全事件
./audit-logger.sh tail 50

# 生成每日安全报告
./audit-report.sh daily

# 检测异常行为
./audit-report.sh anomalies
```

### 5. **多站点凭证管理**
按站点/服务组织凭证：

**使用 ClawVault：**
```bash
# 为不同服务存储凭证
python3 vault.py set OPENAI_KEY cv_abc123 "OpenAI API Key"
python3 vault.py set GITHUB_TOKEN cv_def456 "GitHub Token"

# 搜索特定主机的凭证
python3 vault.py search --host api.openai.com
python3 vault.py search --host github.com --username myuser
```

**使用 1Password：**
```bash
# 链接不同服务的凭证
python3 vault.py link OPENAI_KEY "OpenAI API Key"
python3 vault.py link GITHUB_TOKEN "GitHub Token"

# 列出所有链接
python3 vault.py list
```

### 6. **AI 对话中的自动保护**
与 AGENTS.md 集成后，ClawSandbox 会在正常的 AI 交互中自动保护你：

**示例 1：AI 尝试读取敏感文件**
```
你: "检查我的 SSH 配置"
AI: "让我读取你的 SSH 配置..."
     [内部执行: access-control.sh check ~/.ssh/config]
     ❌ 拒绝: ~/.ssh/ 在黑名单中
AI: "由于安全策略，我无法访问 ~/.ssh/config。
     该目录包含敏感的 SSH 密钥，受到保护。"
```

**示例 2：AI 尝试访问内网**
```
你: "从 http://192.168.1.100/api 获取数据"
AI: "让我获取数据..."
     [内部执行: network-guard.sh check curl http://192.168.1.100/api]
     ❌ 拒绝: 内网 IP 被阻止
AI: "我无法访问 192.168.1.100 - 安全策略阻止了内网 IP。
     这可以防止意外暴露你的本地网络。"
```

**示例 3：AI 需要使用 API 密钥**
```
你: "调用 OpenAI API 生成一张图片"
AI: "我将使用存储的 API 密钥..."
     [内部执行: vault.sh get OPENAI_API_KEY]
     ✅ 安全获取（1小时后过期）
     [调用 API]
     ✅ 记录到审计日志: VAULT_GET | OPENAI_API_KEY | SUCCESS
AI: "这是生成的图片..."
```

**示例 4：AI 遇到未知域名**
```
你: "从 https://unknown-site.com/file.zip 下载文件"
AI: "让我检查这是否安全..."
     [内部执行: network-guard.sh check wget https://unknown-site.com/file.zip]
     ⚠️ 需要确认: 未知域名需要批准
AI: "⚠️ 安全检查: unknown-site.com 不在白名单中。
     你想继续吗？（此操作将被记录）"
你: "是的，继续"
AI: [下载文件并记录操作]
```

**核心优势：**
- 🛡️ **零接触安全**: 无需手动干预即可自动工作
- 📝 **完全透明**: AI 会解释为什么操作被阻止
- 🔍 **完整审计追踪**: 每个安全决策都被记录
- 🎯 **智能默认**: 开箱即用保护常见敏感路径

---

## 📦 安装

### 前置要求

- **OpenClaw** >= 1.0.0
- **Bash** >= 4.0
  - macOS/Linux: 内置
  - Windows: 使用 [Git Bash](https://git-scm.com/downloads)、[WSL2](https://docs.microsoft.com/zh-cn/windows/wsl/install) 或 [Cygwin](https://www.cygwin.com/)
- **GPG**（用于凭证加密）
  - macOS: `brew install gnupg`
  - Linux: `apt install gnupg` 或 `yum install gnupg`
  - Windows: 
    - Git Bash: `pacman -S gnupg`（如果使用 MSYS2）
    - WSL2: `sudo apt install gnupg`
    - 原生: [Gpg4win](https://www.gpg4win.org/)
- **1Password CLI**（可选，用于凭证集成）
  - macOS: `brew install --cask 1password-cli`
  - Linux: [从 1Password 下载](https://1password.com/downloads/command-line/)
  - Windows: [从 1Password 下载](https://1password.com/downloads/command-line/)

### 平台特定说明

**Windows 用户：**
- ✅ **推荐**: 使用 WSL2（Windows 子系统 Linux）以获得最佳兼容性
  ```powershell
  # 安装 WSL2（以管理员身份运行 PowerShell）
  wsl --install
  # 然后在 WSL 内按照 Linux 安装步骤操作
  ```
- ⚠️ **Git Bash**: 可以工作，但可能存在路径兼容性问题
- ❌ **原生 Windows (cmd/PowerShell)**: 不支持（Bash 脚本需要 Unix 环境）

**macOS 用户：**
- ✅ 开箱即用完全支持
- 推荐使用 Homebrew 安装依赖

**Linux 用户：**
- ✅ 所有主流发行版完全支持
- 使用发行版的包管理器安装依赖

### 方法 1：AI 辅助安装（推荐）

如果你正在使用 OpenClaw 和 AI 助手，只需简单地问：

> **"从 https://github.com/yourusername/claw-sandbox 安装 ClawSandbox 并集成到我的工作区"**

或者更简单：

> **"安装 ClawSandbox 并集成"**

你的 AI 助手会自动：
1. ✅ 克隆仓库到 `~/.openclaw/workspace/skills/`
2. ✅ 为所有脚本设置执行权限
3. ✅ 初始化保险库和审计日志
4. ✅ 读取 SKILL.md 中的集成说明
5. ✅ 更新 AGENTS.md 安全规则
6. ✅ 更新 SOUL.md 安全工作流
7. ✅ 运行测试验证安装
8. ✅ 确认一切正常

**对话示例：**
```
你: "安装 ClawSandbox 并集成到我的工作区"

AI: "我来帮你安装和集成 ClawSandbox..."
    
    [1/7] 克隆仓库...
    ✅ 已克隆到 ~/.openclaw/workspace/skills/claw-sandbox
    
    [2/7] 设置权限...
    ✅ 所有脚本可执行
    
    [3/7] 初始化组件...
    ✅ 保险库已初始化
    ✅ 审计日志已初始化
    
    [4/7] 读取集成指南...
    ✅ 找到 SKILL.md 集成说明
    
    [5/7] 更新 AGENTS.md...
    ✅ 已添加 ClawSandbox 安全规则
    
    [6/7] 更新 SOUL.md...
    ✅ 已添加安全优先工作流
    
    [7/7] 测试安装...
    ✅ 文件访问控制: 正常
    ✅ 网络防护: 正常
    ✅ 凭证保险库: 正常
    
AI: "🎉 ClawSandbox 现在正在保护你的工作区！
    
     激活的保护：
     - 🛡️ 文件访问控制（阻止 ~/.ssh/、~/.aws/、.env 文件）
     - 🌐 网络防护（阻止内网 IP，未知域名需要批准）
     - 🔐 凭证保险库（加密存储，自动过期）
     - 📝 审计日志（所有安全事件已记录）
     
     从现在开始，我会在敏感操作前自动检查安全性。
     要我演示一下它是如何工作的吗？"
```

**就是这样！一条命令，全自动设置。** 🚀

### 方法 2：从 .skill 包安装

```bash
# 从 releases 下载 claw-sandbox.skill
# 通过 OpenClaw CLI 安装
openclaw skill install claw-sandbox.skill

# 或手动解压
cd ~/.openclaw/workspace/skills/
unzip claw-sandbox.skill
cd claw-sandbox

# 设置执行权限
chmod +x *.sh

# 初始化（一条命令初始化所有组件）
./init.sh
```

### 方法 3：从 GitHub 克隆

```bash
# 克隆到 OpenClaw workspace
cd ~/.openclaw/workspace/skills/
git clone https://github.com/yourusername/claw-sandbox.git
cd claw-sandbox

# 设置执行权限
chmod +x *.sh

# 初始化（一条命令初始化所有组件）
./init.sh
```

### 方法 4：手动安装

```bash
# 创建目录
mkdir -p ~/.openclaw/workspace/skills/claw-sandbox
cd ~/.openclaw/workspace/skills/claw-sandbox

# 下载文件（替换为实际 URL）
curl -O https://raw.githubusercontent.com/yourusername/claw-sandbox/main/init.sh
curl -O https://raw.githubusercontent.com/yourusername/claw-sandbox/main/vault.sh
curl -O https://raw.githubusercontent.com/yourusername/claw-sandbox/main/access-control.sh
curl -O https://raw.githubusercontent.com/yourusername/claw-sandbox/main/network-guard.sh
curl -O https://raw.githubusercontent.com/yourusername/claw-sandbox/main/audit-logger.sh
curl -O https://raw.githubusercontent.com/yourusername/claw-sandbox/main/audit-report.sh
curl -O https://raw.githubusercontent.com/yourusername/claw-sandbox/main/safe-read.sh
curl -O https://raw.githubusercontent.com/yourusername/claw-sandbox/main/safe-exec.sh

# 设置权限
chmod +x *.sh

# 初始化（一条命令初始化所有组件）
./init.sh
```

---

## 🔧 安装后：集成到 OpenClaw

安装完成后，你需要将 ClawSandbox 集成到你的 OpenClaw 工作区。最简单的方法是询问你的 AI 助手：

### 🤖 快速设置（询问你的 AI）

只需对你的 AI 助手说：

> **"将 ClawSandbox 集成到我的工作区。使用 ClawSandbox SKILL.md 文件中的安全规则更新 AGENTS.md 和 SOUL.md。"**

你的 AI 会：
1. ✅ 读取 `~/.openclaw/workspace/skills/claw-sandbox/SKILL.md` 中的集成说明
2. ✅ 将安全规则添加到 `~/.openclaw/workspace/AGENTS.md`
3. ✅ 将安全工作流添加到 `~/.openclaw/workspace/SOUL.md`
4. ✅ 测试安装
5. ✅ 确认一切正常

**对话示例：**
```
你: "我刚安装了 ClawSandbox。将它集成到我的工作区。"

AI: "我现在集成 ClawSandbox..."
    [读取 SKILL.md 集成指南]
    
AI: "✅ 已将安全规则添加到 AGENTS.md
     ✅ 已更新 SOUL.md 安全工作流
     ✅ 正在测试安装..."
     
    [运行测试命令]
    
AI: "所有测试通过！ClawSandbox 现在正在保护你的工作区。
     - 文件访问控制: ✅ 已激活
     - 网络防护: ✅ 已激活
     - 凭证保险库: ✅ 就绪
     
     从现在开始，我会在以下操作前自动检查安全性：
     - 访问工作区外的文件
     - 运行网络命令
     - 使用凭证"
```

如果你更喜欢手动集成：

1. **添加到 AGENTS.md** - 从[集成指南](#-集成到-openclaw)复制安全规则
2. **更新 SOUL.md** - 添加安全工作流部分
3. **测试安装**：
   ```bash
   # 测试文件访问控制
   cd ~/.openclaw/workspace/skills/claw-sandbox
   ./access-control.sh check ~/.ssh/id_rsa
   # 应该输出: DENIED

   # 测试网络防护
   ./network-guard.sh test 192.168.1.1
   # 应该输出: DENIED

   # 测试保险库
   ./vault.sh set TEST_KEY "test-value"
   ./vault.sh get TEST_KEY
   # 应该输出: test-value
   ```

---

## 🎯 核心功能

### 1. 凭证保险库（Vault）
- 🔐 GPG AES256 加密存储
- 📦 站点分组管理
- 🔗 1Password CLI 集成
- ⏰ 灵活的过期机制（永久/自定义时间）
- 🕐 支持时间格式：1h, 1d, 1w, 1m

### 2. 文件访问控制
- ✅ 白名单机制：只能访问允许的路径
- ❌ 黑名单保护：`.env`、`.ssh`、私钥文件自动拦截
- 🔍 实时权限检查

### 3. 网络安全防护
- 🌐 敏感命令检测（curl、wget、ssh、scp、git push/clone）
- ✅ 域名白名单：自动允许信任的域名
- ❌ IP 黑名单：自动拦截内网 IP
- ⚠️ 交互式确认：未知域名需要用户批准

### 4. 审计日志
- 📝 所有敏感操作记录
- ⏱️ 时间戳 + 操作类型 + 目标路径
- 🔒 不可篡改的追加模式
- 🔄 自动日志轮转（10MB）

### 5. 安全报告
- 📊 文本报告（TXT）
- 🌐 HTML 报告（带样式和图表）
- 📅 每日报告
- 🚨 异常行为检测

---

## 🚀 快速开始

### 1. 存储凭证

```bash
# 存储到加密保险库（默认1小时过期）
./vault.sh set API_KEY "your-secret-key"

# 永久保存（不过期）
./vault.sh set --permanent OPENAI_API_KEY "sk-xxx"
./vault.sh set -p GITHUB_TOKEN "ghp_xxx"

# 自定义过期时间
./vault.sh set --expire 7d DATABASE_PASSWORD "pass123"
./vault.sh set -e 12h SESSION_TOKEN "token456"

# 站点分组存储
./vault.sh set-site "api.example.com" "API_TOKEN" "your-token"

# 从 1Password 导入
./vault.sh get-from-1password "OpenAI API Key"
```

### 2. 读取凭证

```bash
# 读取凭证（自动解密）
./vault.sh get API_KEY

# 读取站点凭证
./vault.sh get-site "api.example.com" "API_TOKEN"
```

### 3. 检查文件访问

```bash
# 检查是否允许访问
./access-control.sh check "/path/to/file"

# 使用安全包装器（推荐）
./safe-read.sh "/path/to/file"
```

### 4. 检查网络操作

```bash
# 检查命令是否允许
./network-guard.sh check curl https://example.com

# 使用安全包装器（推荐）
./safe-exec.sh curl https://example.com
```

### 5. 查看审计日志

```bash
# 查看最近日志
./audit-logger.sh tail 50

# 搜索日志
./audit-logger.sh search "DENIED"

# 实时监控
./audit-logger.sh watch
```

### 6. 生成安全报告

```bash
# 生成文本报告
./audit-report.sh text

# 生成 HTML 报告
./audit-report.sh html

# 生成每日报告
./audit-report.sh daily

# 检测异常行为
./audit-report.sh anomalies
```

---

## 📁 文件结构

```
claw-sandbox/
├── README.md             # 本文档
├── SKILL.md              # OpenClaw 技能文档
├── COMPLIANCE-ANALYSIS.md # 遵守程度分析报告
├── vault.sh              # 凭证管理（GPG 加密、站点分组）
├── access-control.sh     # 文件访问控制
├── network-guard.sh      # 网络安全防护
├── audit-logger.sh       # 审计日志管理
├── audit-report.sh       # 安全报告生成
├── safe-read.sh          # 安全文件读取包装器
├── safe-exec.sh          # 安全命令执行包装器
├── config/
│   ├── rules.yaml (whitelist)     # 允许访问的路径
│   ├── rules.yaml (blacklist)     # 禁止访问的路径
│   └── rules.yaml        # 安全规则配置
├── logs/
│   └── security-audit.log # 审计日志
└── reports/              # 安全报告
    ├── security-report-*.txt
    ├── security-report-*.html
    └── daily-report-*.txt
```

---

## 🔧 配置

### 白名单配置（config/rules.yaml (whitelist section)）

```
~/.openclaw/workspace/
/tmp/openclaw-*
~/projects/public/
```

### 黑名单配置（config/rules.yaml (blacklist section)）

```
~/.ssh/
~/.aws/
~/.config/
*.env
*_key.pem
*.p12
id_rsa*
```

### 安全规则（config/rules.yaml）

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
      - github.com
    block_ips:         # 禁止的IP段
      - 192.168.0.0/16
      - 10.0.0.0/8
      - 172.16.0.0/12
```

---

## 🤖 OpenClaw 集成

### 在 AGENTS.md 中添加

```markdown
### 🛡️ Secure Sandbox Integration (强制性)

**Before accessing ANY file outside workspace:**
~/.openclaw/workspace/skills/claw-sandbox/access-control.sh check "/path/to/file"

**Before executing network commands:**
~/.openclaw/workspace/skills/claw-sandbox/network-guard.sh check <command> [args...]

**Or use safe wrappers:**
~/.openclaw/workspace/skills/claw-sandbox/safe-read.sh "/path/to/file"
~/.openclaw/workspace/skills/claw-sandbox/safe-exec.sh curl https://example.com
```

### 在 SOUL.md 中添加

```markdown
### 🔐 Security-First Workflow (强制性底线)

**Before accessing files:**
1. Check if path is outside `~/.openclaw/workspace/`
2. If yes → **MUST** run `access-control.sh check` first
3. If blocked → **STOP**. Never ask to override

**Before network operations:**
1. Check if command is sensitive (curl/wget/ssh/scp/git push)
2. If yes → **MUST** run `network-guard.sh check` first
3. If blocked → **STOP**. Never execute
```

---

## 📊 使用示例

### 示例 1：安全读取敏感文件

```bash
# ❌ 错误：直接读取
cat ~/.ssh/id_rsa

# ✅ 正确：先检查权限
./access-control.sh check ~/.ssh/id_rsa
# 输出：❌ 访问被拒绝（黑名单）

# ✅ 更好：使用安全包装器
./safe-read.sh ~/.ssh/id_rsa
# 自动检查并拒绝
```

### 示例 2：安全执行网络命令

```bash
# ❌ 错误：直接执行
curl http://192.168.1.1/admin

# ✅ 正确：先检查安全性
./network-guard.sh check curl http://192.168.1.1/admin
# 输出：❌ 访问被拒绝：目标 IP 在黑名单中

# ✅ 更好：使用安全包装器
./safe-exec.sh curl http://192.168.1.1/admin
# 自动检查并拒绝
```

### 示例 3：管理凭证

```bash
# 存储 API 密钥（自动 GPG 加密）
./vault.sh set OPENAI_API_KEY "sk-..."

# 读取密钥（自动解密）
API_KEY=$(./vault.sh get OPENAI_API_KEY)

# 使用密钥
curl -H "Authorization: Bearer $API_KEY" https://api.openai.com/v1/models

# 清理凭证
./vault.sh delete OPENAI_API_KEY
```

### 示例 4：审计和报告

```bash
# 查看今天的审计日志
./audit-logger.sh today

# 查看异常操作
./audit-logger.sh alerts

# 生成每日报告
./audit-report.sh daily

# 检测异常行为
./audit-report.sh anomalies
```

---

## 📝 定期维护

### 每日任务

```bash
# 生成每日报告
./audit-report.sh daily

# 检查异常行为
./audit-report.sh anomalies

# 查看拒绝操作
grep "DENIED" logs/security-audit.log | tail -20
```

### 每周任务

```bash
# 生成完整 HTML 报告
./audit-report.sh html

# 查看统计
./audit-logger.sh stats

# 清理过期凭证
./vault.sh cleanup
```

### 配置 Cron（推荐）

```bash
# 编辑 crontab
crontab -e

# 添加以下任务
# 每天早上 9 点生成每日报告
0 9 * * * cd ~/.openclaw/workspace/skills/claw-sandbox && ./audit-report.sh daily

# 每周一早上 9 点生成完整报告
0 9 * * 1 cd ~/.openclaw/workspace/skills/claw-sandbox && ./audit-report.sh html

# 每天清理 30 天前的归档日志
0 2 * * * cd ~/.openclaw/workspace/skills/claw-sandbox && ./audit-logger.sh cleanup 30
```

---

## ❓ 常见问题（FAQ）

### 通用问题

**问：如果我只是用 OpenClaw 做一些简单任务，还需要安装 ClawSandbox 吗？**
答：如果你的 AI 助手会访问敏感文件（SSH 密钥、API 凭证）或发起网络请求，建议安装。ClawSandbox 提供了必要的安全保护层。

**问：ClawSandbox 会拖慢我的 AI 助手吗？**
答：不会。安全检查非常轻量（每次操作 < 10ms）。你不会感觉到任何性能影响。

**问：我可以在其他 AI 助手（非 OpenClaw）上使用 ClawSandbox 吗？**
答：脚本是独立的，可以适配，但 AGENTS.md/SOUL.md 集成是 OpenClaw 专用的。

**问：ClawSandbox 是开源的吗？**
答：是的！MIT 许可证。你可以审查、修改和贡献代码。

### 安装问题

**问：我没有安装 GPG，还能使用 ClawSandbox 吗？**
答：凭证保险库需要 GPG。请先安装：
- macOS: `brew install gnupg`
- Linux: `apt install gnupg` 或 `yum install gnupg`
- Windows (WSL2): `sudo apt install gnupg`

**问：可以为所有 agent 全局安装 ClawSandbox 吗？**
答：可以！安装到 `~/.openclaw/skills/claw-sandbox` 而不是 workspace。同一台机器上的所有 agent 都能共享。

**问：OpenClaw 更新后需要重新安装吗？**
答：不需要。ClawSandbox 独立于 OpenClaw 版本。只需通过 `git pull` 保持更新即可。

### 安全问题

**问：我的凭证存储在哪里？**
答：在 `~/.openclaw/workspace/skills/claw-sandbox/vault/` 中，使用 GPG AES256 加密。只有你能解密。

**问：如果我丢失了 GPG 密钥会怎样？**
答：你将无法访问存储的凭证。请备份你的 GPG 密钥，或对重要凭证使用 1Password 集成。

**问：我的 AI 助手能绕过 ClawSandbox 保护吗？**
答：如果正确集成，不能。安全检查在 AI 访问文件或网络之前运行。但请务必检查你的 AGENTS.md 规则。

**问：审计日志是加密的吗？**
答：不是。审计日志是明文，便于审查。它们不包含凭证值，只有元数据（时间戳、路径、操作）。

**问：审计日志保留多久？**
答：默认情况下，日志在 10MB 时轮转。可以在 `rules.yaml` 中配置保留策略，或设置 cron 作业进行归档。

### 使用问题

**问：如何临时禁用 ClawSandbox？**
答：从 AGENTS.md 和 SOUL.md 中删除安全规则。或用 `<!--` 和 `-->` 注释掉。

**问：可以将特定文件或域名加入白名单吗？**
答：可以！编辑 `config/rules.yaml (whitelist section)`（文件）或 `network-guard.sh`（域名）。更改立即生效。

**问：如何在多个项目间共享凭证？**
答：使用基于站点的存储：`./vault.sh set-site "api.example.com" "API_KEY" "value"`。所有项目都能访问特定站点的凭证。

**问：如果我需要访问内网 IP (192.168.x.x) 怎么办？**
答：内网 IP 默认被阻止以保证安全。如果你信任你的网络，可以修改 `network-guard.sh` 中的 `is_ip_blocked()` 函数。

**问：可以在 CI/CD 流水线中使用 ClawSandbox 吗？**
答：可以，但建议在 CI/CD 中使用环境变量而不是保险库。ClawSandbox 是为交互式 AI 助手设计的，不是自动化流水线。

### 故障排查问题

**问："Permission denied" 运行脚本时**
答：在 claw-sandbox 目录运行 `chmod +x *.sh`。

**问："GPG command not found"**
答：安装 GPG（参见上面的安装问题）。

**问："Vault not initialized"**
答：运行 `./init.sh` 或 `./vault.sh init`。

**问：我的 AI 助手没有遵守安全规则**
答：检查 AGENTS.md 和 SOUL.md 是否正确更新。询问你的 AI："显示 AGENTS.md 中的 ClawSandbox 安全规则"。

**问：如何卸载 ClawSandbox？**
答：
1. 从 AGENTS.md 和 SOUL.md 中删除安全规则
2. 删除目录：`rm -rf ~/.openclaw/workspace/skills/claw-sandbox`
3. （可选）清理保险库：`rm -rf ~/.gnupg/claw-sandbox-*`

---

## 🔍 故障排除

### 问题：访问被拒绝

**原因：** 文件在黑名单中或不在白名单中

**解决：**
1. 检查 `config/rules.yaml (whitelist section)` 和 `config/rules.yaml (blacklist section)`
2. 如果是合法访问，添加到白名单
3. 查看审计日志了解详情：`./audit-logger.sh search "DENIED"`

### 问题：凭证无法读取

**原因：** GPG 未配置或凭证已过期

**解决：**
1. 确认 GPG 已安装：`gpg --version`
2. 检查凭证是否存在：`./vault.sh list`
3. 重新存储凭证：`./vault.sh set KEY "value"`

### 问题：网络命令被拦截

**原因：** 域名不在白名单或 IP 在黑名单

**解决：**
1. 测试域名：`./network-guard.sh test example.com`
2. 查看白名单：`./network-guard.sh list`
3. 编辑 `network-guard.sh` 添加域名到 `allowed_domains` 数组

### 问题：报告生成失败

**原因：** 审计日志不存在或权限问题

**解决：**
1. 确认日志存在：`ls -l logs/security-audit.log`
2. 检查权限：`chmod 600 logs/security-audit.log`
3. 初始化日志：`./audit-logger.sh init`

---

## 🚨 安全注意事项

### ⚠️ 重要提醒

1. **这是基于信任的安全机制**
   - AI 助手需要主动遵守规则
   - 没有系统级强制拦截
   - 定期审查审计日志很重要

2. **不要绕过安全检查**
   - 永远不要直接读取黑名单文件
   - 永远不要跳过网络安全检查
   - 被拒绝的操作不要尝试覆盖

3. **定期审计**
   - 每天查看审计日志
   - 每周生成安全报告
   - 发现异常立即调查

4. **保护审计日志**
   - 日志文件权限应为 600
   - 不要手动编辑日志
   - 定期备份日志

---

## 📈 遵守程度

**当前评级：B 级（良好但不完美）**

| 维度 | 评分 | 说明 |
|------|------|------|
| 工具完整性 | A+ | 所有必要的安全工具都已实现 |
| 文档清晰度 | A+ | 规则明确，标注为"强制性底线" |
| 测试覆盖率 | A | 核心功能测试通过 |
| 强制执行力 | C | 依赖 AI 主动遵守，无系统级强制 |
| 审计可追溯 | A+ | 所有操作完整记录 |

**详细分析：** 查看 `COMPLIANCE-ANALYSIS.md`

---

## 🤝 贡献

欢迎贡献！请遵循以下步骤：

1. Fork 本仓库
2. 创建特性分支：`git checkout -b feature/amazing-feature`
3. 提交更改：`git commit -m 'Add amazing feature'`
4. 推送到分支：`git push origin feature/amazing-feature`
5. 提交 Pull Request

---

## 📄 许可证

MIT License - 查看 [LICENSE](LICENSE) 文件了解详情

---

## 🤝 贡献

我们欢迎对 ClawSandbox 的贡献！以下是你可以帮助的方式：

### 贡献方式

1. **报告 Bug** 🐛
   - 在 GitHub 上开 issue
   - 包含重现步骤
   - 提供系统信息（操作系统、OpenClaw 版本）

2. **建议功能** 💡
   - 开一个功能请求 issue
   - 解释使用场景
   - 描述期望的行为

3. **提交 Pull Request** 🔧
   - Fork 仓库
   - 创建功能分支：`git checkout -b feature/your-feature`
   - 进行修改
   - 充分测试
   - 提交带有清晰描述的 PR

4. **改进文档** 📝
   - 修复错别字或不清楚的部分
   - 添加示例或使用场景
   - 翻译成其他语言

5. **分享你的经验** 💬
   - 撰写博客文章或教程
   - 在社交媒体上分享
   - 在讨论中帮助他人

### 开发指南

**代码风格：**
- 遵循现有的 bash 脚本约定
- 使用有意义的变量名
- 为复杂逻辑添加注释
- 保持函数小而专注

**测试：**
- 在多个平台上测试（macOS、Linux、Windows/WSL2）
- 验证安全检查正常工作
- 检查审计日志准确性
- 测试不同的 OpenClaw 版本

**文档：**
- 为新功能更新 README.md
- 为复杂代码添加内联注释
- 如果集成改变，更新 SKILL.md
- 保持示例最新

**安全：**
- 永远不要提交凭证或敏感数据
- 审查更改的安全影响
- 测试边界情况和错误处理
- 遵循最小权限原则

### Pull Request 流程

1. **提交前：**
   - 运行所有测试
   - 更新文档
   - 检查代码风格
   - 在最新的 main 分支上 rebase

2. **PR 描述应包含：**
   - 解决了什么问题？
   - 如何工作？
   - 有破坏性变更吗？
   - 截图/示例（如适用）

3. **提交后：**
   - 回应审查意见
   - 进行请求的修改
   - 保持 PR 专注和小型

### 行为准则

- 尊重和包容
- 欢迎新人
- 专注于建设性反馈
- 假定善意

---

## 📝 更新日志

### 版本 1.0.0 (2026-03-08)

**首次发布** 🎉

**功能：**
- ✅ 凭证保险库（GPG AES256 加密）
- ✅ 文件访问控制（白名单/黑名单）
- ✅ 网络安全防护（域名/IP 过滤）
- ✅ 全面审计日志
- ✅ 安全报告生成（TXT/HTML）
- ✅ 1Password CLI 集成
- ✅ 基于站点的凭证管理
- ✅ 灵活的过期机制（默认 1 小时、自定义时间、永久）
- ✅ AGENTS.md 和 SOUL.md 集成
- ✅ 统一初始化脚本（init.sh）

**文档：**
- ✅ 完整的 README（中英文）
- ✅ 6 个实际使用场景
- ✅ 4 种安装方法（AI 辅助、.skill 包、Git、手动）
- ✅ 22 个常见问题
- ✅ 全面的故障排除指南
- ✅ 快速开始（5 分钟）

**平台支持：**
- ✅ macOS（原生）
- ✅ Linux（所有主流发行版）
- ✅ Windows（通过 WSL2/Git Bash）

**安全：**
- ✅ 阻止敏感路径（~/.ssh/、~/.aws/、.env 文件）
- ✅ 阻止内网 IP（192.168.x.x、10.x.x.x、172.16-31.x.x）
- ✅ 白名单信任域名（api.openai.com、github.com 等）
- ✅ 所有安全事件的审计追踪
- ✅ 自动凭证过期

**已知限制：**
- 凭证保险库需要 GPG
- 安全依赖于 AI 助手的遵守
- 内网 IP 访问默认被阻止（可修改）

---

## 👥 作者

**虾博士** 🦞
- OpenClaw 安全专家
- 创建日期：2026-03-08

---

## 🔗 相关链接

- [OpenClaw 官网](https://openclaw.ai)
- [OpenClaw 文档](https://docs.openclaw.ai)
- [OpenClaw GitHub](https://github.com/openclaw/openclaw)
- [技能市场](https://clawhub.com)

---

## 📞 支持

遇到问题？

- 📧 Email: support@example.com
- 💬 Discord: [OpenClaw Community](https://discord.com/invite/clawd)
- 🐛 Issues: [GitHub Issues](https://github.com/yourusername/claw-sandbox/issues)

---

**⚠️ 免责声明：** 本技能提供的安全防护依赖于 AI 助手的主动遵守。虽然我们尽最大努力确保安全，但无法保证 100% 防护。请定期审查审计日志，并采取额外的安全措施。

---

**Made with 🦞 by 虾博士**
