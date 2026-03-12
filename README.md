# 🛡️ ClawSandbox - OpenClaw Security Protection Skill

[![Version](https://img.shields.io/badge/version-2.0.0-blue.svg)](https://github.com/yourusername/claw-sandbox)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![OpenClaw](https://img.shields.io/badge/OpenClaw-Compatible-orange.svg)](https://openclaw.ai)

**A security container skill to prevent personal credential and core data leakage.**

Provides a complete security protection system for OpenClaw AI assistants, including ClawVault credential management, file access control, network security protection, and comprehensive audit logging.

---

## 🌍 Other Languages

- [English](README.md) ← Current document
- [中文](README.zh.md)
- [日本語](README.ja.md)
- [한국어](README.ko.md)
- [Français](README.fr.md)
- [Deutsch](README.de.md)

---

## 📖 What is ClawSandbox?

ClawSandbox is a comprehensive security skill for OpenClaw that acts as a protective layer between your AI assistant and sensitive data. It prevents accidental credential leakage, unauthorized file access, and suspicious network operations through:

- **ClawVault Integration** - Plaintext passwords never touch disk
- **File Access Control** - Whitelist/blacklist mechanism
- **Network Security Guard** - Domain whitelist + IP blacklist
- **Comprehensive Audit Logging** - All security-relevant actions tracked

Think of it as a security guard for your AI assistant - it ensures that even if the AI makes a mistake, your sensitive data stays protected.

---

## ⚡ Quick Start

### Installation

```bash
cd ~/.openclaw/workspace/skills
git clone <repository-url> claw-sandbox
cd claw-sandbox
```

### Configure Vault Backend

**Edit `config/sandbox-config.json`:**

```json
{
  "vault": {
    "enable": true,
    "backend": "clawvault",  // or "1password"
    "comment": "backend options: clawvault | 1password"
  }
}
```

**Two modes:**
1. **ClawVault** - Requires server, supports encrypted transmission and access control
2. **1Password** - No server needed, uses 1Password CLI directly

---

### Mode 1: Using ClawVault

**Initialize (one-time):**
```bash
# Configure backend
echo '{"vault":{"enable":true,"backend":"clawvault"}}' > config/sandbox-config.json

# Initialize ClawVault configuration
python3 vault.py init https://vault.openclaw.ai cv_ak_xxx cv_sk_xxx
```

**Store Credentials:**
```bash
# 1. Encrypt password on ClawVault website, get secret_id
# 2. Save secret_id locally (plaintext never stored on disk)
python3 vault.py set API_KEY cv_abc123xyz "OpenAI API Key"

# Import from 1Password (auto-encrypt)
python3 vault.py import-from-1password "OpenAI API Key"

# Mock mode (for testing)
python3 vault.py --mock set TEST_KEY cv_test123 "Test Key"
```

**Retrieve Credentials:**
```bash
# Get plaintext (auto-decrypt)
python3 vault.py get API_KEY

# List all
python3 vault.py list

# Search by host
python3 vault.py search --host mysql.example.com

# Mock mode
python3 vault.py --mock get TEST_KEY
```

---

### Mode 2: Using 1Password

**Configure (one-time):**
```bash
# Configure backend
echo '{"vault":{"enable":true,"backend":"1password"}}' > config/sandbox-config.json

# Ensure op CLI is installed and logged in
eval $(op signin)
```

**Manage Credentials:**
```bash
# Link credential (one-time)
python3 vault.py link OPENAI_API_KEY "OpenAI API Key"
python3 vault.py link GITHUB_TOKEN "GitHub Token" token

# Get plaintext (read directly from 1Password)
python3 vault.py get OPENAI_API_KEY

# List all links
python3 vault.py list

# Unlink credential
python3 vault.py unlink OPENAI_API_KEY
```

**Benefits:**
- ✅ No ClawVault server needed
- ✅ Use 1Password directly
- ✅ Plaintext never stored on disk
- ✅ Supports all 1Password field types

---

### Switch Backend

**Just modify the config file:**
```bash
# Switch to ClawVault
sed -i '' 's/"backend": "1password"/"backend": "clawvault"/' config/sandbox-config.json

# Switch to 1Password
sed -i '' 's/"backend": "clawvault"/"backend": "1password"/' config/sandbox-config.json
```

---

## 🎯 Core Features

### 1. Flexible Credential Management

**Two Backend Options:**

**Option A: ClawVault**
- Server-based encryption and access control
- AK/SK signature authentication
- Automatic expiration (TTL)
- Usage count limits
- Complete audit logs

**Option B: 1Password**
- No server needed
- Direct integration with 1Password CLI
- Plaintext stored securely in 1Password
- Supports all 1Password field types

**Unified Commands:**
```bash
# Works with both backends!
python3 vault.py get API_KEY
python3 vault.py list
python3 vault.py set <key> <value>
```

**Switch backends with one line:**
```json
{"vault": {"backend": "clawvault"}}  // or "1password"
```

### 2. File Access Control

**Default Blacklist:**
- `~/.ssh/` (SSH keys)
- `~/.aws/` (AWS credentials)
- `~/.config/` (configuration files)
- `.env` files
- `*_key.pem` (private keys)
- `*.p12` (certificates)

**Commands:**
```bash
# Check access
python3 access_control.py check "/path/to/file"

# Add to whitelist
python3 access_control.py add-whitelist "/safe/directory"

# Add to blacklist
python3 access_control.py add-blacklist "*.secret"

# List rules
python3 access_control.py list
```

### 3. Network Security Guard

**Features:**
- ✅ Domain whitelist (api.openai.com, github.com, etc.)
- ✅ IP blacklist (192.168.x.x, 10.x.x.x, 172.16-31.x.x)
- ✅ Sensitive command detection (curl, wget, ssh, scp)

**Commands:**
```bash
# Check command
python3 network_guard.py check curl https://example.com

# Test domain
python3 network_guard.py test-domain api.openai.com

# Test IP
python3 network_guard.py test 192.168.1.1
```

### 4. Audit Logging

All operations are automatically logged:

```
[2026-03-08 21:40:00] VAULT_GET | API_KEY | SUCCESS
[2026-03-08 21:40:05] ACCESS_CHECK | ~/.ssh/id_rsa | DENIED_BLACKLIST
[2026-03-08 21:40:10] NETWORK_CHECK | curl https://api.openai.com | ALLOWED
```

**Log locations:**
- `logs/security-audit.log` - File access & network operations
- `logs/vault-audit.log` - Credential operations

**Commands:**
```bash
# View recent logs
python3 audit_logger.py tail 50

# Search logs
python3 audit_logger.py search "DENIED"

# View statistics
python3 audit_logger.py stats

# Real-time monitoring
python3 audit_logger.py watch
```

### 5. Security Reports

**Commands:**
```bash
# Generate text report
python3 audit_report.py text

# Generate daily report
python3 audit_report.py daily

# Detect anomalies
python3 audit_report.py anomalies
```

### 6. Safe Wrappers

**Commands:**
```bash
# Safe file read (automatic permission check)
python3 safe_read.py /path/to/file

# Safe command execution (automatic network security check)
python3 safe_exec.py curl https://example.com
```

---
## 🔧 Configuration

### File Access Rules

**config/rules.yaml (whitelist section):**
```
~/.openclaw/workspace/
/tmp/openclaw-*
~/projects/public/
```

**config/rules.yaml (blacklist section):**
```
~/.ssh/
~/.aws/
~/.config/
*.env
*_key.pem
*.p12
id_rsa*
```

### Network Rules

**config/rules.json:**
```json
{
  "allowed_domains": [
    "api.openai.com",
    "api.anthropic.com",
    "github.com",
    "gitlab.com"
  ],
  "block_ips": [
    "192.168.0.0/16",
    "10.0.0.0/8",
    "172.16.0.0/12"
  ]
}
```

---

## 🤖 AI Assistant Integration

### Add to AGENTS.md

```markdown
### 🛡️ ClawSandbox Integration (Mandatory)

**Before accessing files outside workspace:**
```bash
python3 ~/.openclaw/workspace/skills/claw-sandbox/access_control.py check "/path/to/file"
```

**Before network operations:**
```bash
python3 ~/.openclaw/workspace/skills/claw-sandbox/network_guard.py check <command> [args...]
```

**For credentials:**
```bash
# Initialize (one-time)
python3 vault.py init https://vault.openclaw.ai cv_ak_xxx cv_sk_xxx

# Save secret_id
python3 vault.py set API_KEY cv_abc123xyz

# Get plaintext
python3 vault.py get API_KEY
```
```

### Add to SOUL.md

```markdown
### 🔐 Security-First Workflow (Mandatory)

**Before accessing files:**
1. Check if outside workspace
2. Run `access_control.py check` first
3. If blocked → STOP, never bypass

**Before network operations:**
1. Check if sensitive command
2. Run `network_guard.py check` first
3. If blocked → STOP, never execute

**For credentials:**
- Never read `.env` or config files directly
- Always use `vault.py`
- Plaintext never touches disk
```

---

## 📦 Project Structure

```
claw-sandbox/
├── vault.py                      # Credential vault (ClawVault)
├── access_control.py             # File access control
├── network_guard.py              # Network security guard
├── audit_logger.py               # Audit log management
├── audit_report.py               # Security report generation
├── safe_exec.py                  # Safe command execution wrapper
├── safe_read.py                  # Safe file read wrapper
├── init.py                       # Initialization script
├── clawvault_wrapper.py          # ClawVault client wrapper
│
├── clawvault-client/             # Python client
│   ├── clawvault.py
│   ├── config.py
│   ├── crypto.py
│   ├── api_client.py
│   └── venv/
│
├── clawvault-server/             # Go server
│   ├── main.go
│   ├── config/
│   ├── middleware/
│   ├── storage/
│   ├── service/
│   └── api/
│
├── config/                       # Configuration
│   ├── rules.yaml (whitelist)
│   ├── rules.yaml (blacklist)
│   ├── rules.json
│   └── vault-config.json
│
├── logs/                         # Audit logs
│   ├── security-audit.log
│   └── vault-audit.log
│
├── reports/                      # Security reports
│
├── docs/                         # Documentation
│   └── clawvault-design.md
│
├── SKILL.md                      # Skill documentation
└── README.md                     # This file
```


## 🔐 ClawVault Architecture

### Client-Server Model

```
┌─────────────┐         ┌──────────────┐         ┌─────────────┐
│   Website   │         │    Client    │         │   Server    │
│  (Encrypt)  │────────▶│  (Store ID)  │────────▶│  (Decrypt)  │
└─────────────┘         └──────────────┘         └─────────────┘
     User                   Local Disk              Remote API
  Encrypts                 Only secret_id          Has plaintext
  Password                 No plaintext            AK/SK auth
```

### Security Features

1. **Plaintext Never Touches Disk**
   - User encrypts on website
   - Client stores only `secret_id`
   - Server decrypts on demand

2. **AK/SK Authentication**
   - HMAC-SHA256 signature
   - Timestamp防重放攻击
   - Request body MD5 verification

3. **Automatic Expiration**
   - TTL set during encryption
   - Max usage count
   - Device whitelist

4. **Complete Audit Trail**
   - All decrypt operations logged
   - IP + User-Agent recorded
   - Revocation tracked

---

## 🚀 Use Cases

### 1. Prevent Credential Leakage

**Using ClawVault:**
```bash
# Encrypt password on website → get cv_abc123xyz
python3 vault.py set OPENAI_API_KEY cv_abc123xyz

# AI retrieves securely
python3 vault.py get OPENAI_API_KEY
# Output: sk-xxx (plaintext, never stored)
```

**Using 1Password:**
```bash
# Link to 1Password item
python3 vault.py link OPENAI_API_KEY "OpenAI API Key"

# AI retrieves securely
python3 vault.py get OPENAI_API_KEY
# Output: sk-xxx (read from 1Password)
```

### 2. Protect SSH Keys

```bash
# AI tries to read SSH key
python3 access_control.py check ~/.ssh/id_rsa
# Output: ❌ Access denied (blacklist)
```

### 3. Block Internal IPs

```bash
# AI tries to access internal network
python3 network_guard.py check curl http://192.168.1.1
# Output: ❌ IP in blacklist
```

### 4. Audit AI Actions

```bash
# View security log
tail -f logs/security-audit.log

# Check for violations
grep "DENIED" logs/security-audit.log
```

### 5. Multi-Service Credential Management

**Using ClawVault:**
```bash
# Store credentials for different services
python3 vault.py set OPENAI_KEY cv_abc123 "OpenAI API Key"
python3 vault.py set GITHUB_TOKEN cv_def456 "GitHub Token"

# Search by host
python3 vault.py search --host api.openai.com
```

**Using 1Password:**
```bash
# Link credentials for different services
python3 vault.py link OPENAI_KEY "OpenAI API Key"
python3 vault.py link GITHUB_TOKEN "GitHub Token"

# List all
python3 vault.py list
```

---

## 📊 Audit Log Format

```
[2026-03-08 21:40:00] VAULT_GET | API_KEY | SUCCESS
[2026-03-08 21:40:05] ACCESS_CHECK | ~/.ssh/id_rsa | DENIED_BLACKLIST
[2026-03-08 21:40:10] NETWORK_CHECK | curl https://api.openai.com | ALLOWED
[2026-03-08 21:40:15] NETWORK_CHECK | curl http://192.168.1.1 | DENIED_IP_BLOCKED
```

---

## 🛠️ Development

### Run ClawVault Server

```bash
cd clawvault-server
go mod tidy
go run main.go
```

### Test with Mock Mode

```bash
# All commands support --mock flag
python3 vault.py --mock list
python3 vault.py --mock get TEST_KEY
python3 vault.py --mock status
```

---

## 📝 License

MIT License - see [LICENSE](LICENSE) for details

---

## 🤝 Contributing

Contributions welcome! Please open an issue or PR.

---

## 📧 Support

- Documentation: [SKILL.md](SKILL.md)
- Design Doc: [docs/clawvault-design.md](docs/clawvault-design.md)
- Issues: GitHub Issues
# ClawSandbox
