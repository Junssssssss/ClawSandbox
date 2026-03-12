---
name: claw-sandbox
description: |
  A security container skill to prevent personal credential and core data leakage. Provides credential vault, file access control, audit logging, and encrypted storage.
  Use when: (1) Need to securely store sensitive credentials, (2) Control file access permissions, (3) Audit sensitive operations, (4) Prevent data leakage, (5) Permission check before executing external commands.
---

# ClawSandbox Skill

## 🚫 Security Principle: Never Upload Sensitive Data to LLMs

**This is a mandatory security baseline (user requirement 2026-03-09)**

**❌ The following content must NEVER be sent to LLMs (including AI assistants):**
- Passwords, API Keys, Tokens, Secrets
- SSH private keys, certificates, key pairs
- Database connection strings (with passwords)
- `.env` file contents
- Credentials stored in `vault`
- Personal Identifiable Information (PII)
- Company internal sensitive data

**✅ Correct handling:**
- Credentials are only used in local scripts, never read into session context, never uploaded to LLMs
- Code examples use placeholders (e.g., `API_KEY="your-key-here"`)

**Consequences of violation:**
- Severe breach of user trust
- Potential credential leakage
- Unforgivable negligence

**Remember: Local processing > Upload analysis. Security > Convenience.**

---

## 🌍 Other Languages

- [English](SKILL.md) ← Current document
- [中文](SKILL.zh.md)
- [日本語](SKILL.ja.md)
- [한국어](SKILL.ko.md)
- [Français](SKILL.fr.md)
- [Deutsch](SKILL.de.md)

---

## ⚡ Quick Installation

### Method 1: Automatic Installation (Recommended) ⭐

**Just one sentence:**

> "Install claw-sandbox skill from https://github.com/xxx/claw-sandbox"

Or run manually:

```bash
cd ~/.openclaw/workspace/skills
git clone https://github.com/xxx/claw-sandbox.git
cd claw-sandbox
python3 install.py
```

**Automatically completes:**
- ✅ Integrates into AGENTS.md (security rules)
- ✅ Integrates into SOUL.md (security awareness)
- ✅ Initializes configuration files
- ✅ Creates necessary directories
- ✅ Backs up existing files

**Takes effect immediately after installation, no manual configuration needed!**

---

### Method 2: Manual Installation

If you need manual control, refer to the [Integration with OpenClaw](#-integration-with-openclaw) section.

---

## 🎯 Core Features

### 1. Credential Vault (ClawVault)
- **Server-side encryption**: Plaintext passwords only exist on the server web page
- **Client-side storage**: Only stores encrypted `secret_id`, never plaintext
- **Structured credentials**: Support host/port/username/password format
- **Search by host**: Quick lookup credentials by hostname
- **Automatic expiration**: Configurable TTL for temporary credentials
- **Global switch**: Can be disabled via `config/sandbox-config.json`
- **1Password integration**: Optional integration with 1Password CLI

### 2. File Access Control
- Whitelist mechanism: only allowed paths can be accessed
- Blacklist protection: `.env`, `.ssh`, private key files automatically blocked
- Real-time permission checking

### 3. Network Security Protection
- **Two modes**: `enforce` (block) or `monitor` (log only)
- Sensitive command detection: curl, wget, ssh, scp, git push/clone
- Domain whitelist: automatically allow trusted domains
- IP blacklist: automatically block internal IPs (192.168.x.x, 10.x.x.x, 172.16-31.x.x)
- Interactive confirmation: unknown domains require user approval
- **Configuration**: `config/rules.yaml` (YAML format)

### 4. Audit Logging
- All sensitive operations recorded
- Timestamp + operation type + target path
- Immutable append-only mode
- Separate logs: security, file, network, command

### 5. Unified Configuration
- **Main config**: `config/sandbox-config.json` - Global feature switches
- **Security rules**: `config/rules.yaml` - Network, access control, audit settings
- **Module switches**: vault, access_control, network_guard, audit

## 📁 File Structure

```
claw-sandbox/
├── SKILL.md                      # This document
├── README.md                     # English documentation
├── plugin-package.json           # Plugin metadata
│
├── Python Scripts (Main)
│   ├── vault.py                  # Credential vault (unified entry)
│   ├── vault_1password.py        # 1Password backend implementation
│   ├── access_control.py         # File access control
│   ├── network_guard.py          # Network security protection
│   ├── audit_logger.py           # Audit log management
│   ├── audit_report.py           # Security report generation
│   ├── safe_tools.py             # AI assistant security wrapper (auto-invoked)
│   ├── init.py                   # Initialization script
│   ├── clawvault_wrapper.py      # ClawVault client wrapper
│
├── ClawVault Client (Python)
│   ├── clawvault-client/
│   │   ├── clawvault.py          # Main program
│   │   ├── config.py             # Configuration management
│   │   ├── crypto.py             # Encryption/signing
│   │   └── api_client.py         # API client
│
├── Configuration
│   ├── config/
│   │   ├── sandbox-config.json   # Global feature switches
│   │   ├── rules.yaml            # Security rules (network, audit, etc.)
│   │   ├── rules.yaml (whitelist)         # File access whitelist
│   │   ├── rules.yaml (blacklist)         # File access blacklist
│   │   └── vault-config.json     # ClawVault config (AK/SK/endpoint)
│
├── Logs
│   └── logs/
│       ├── security-audit.log    # Security audit log (vault operations)
│       ├── file-audit.log        # File access audit log
│       ├── network-audit.log     # Network operations audit log
│       └── command-audit.log     # Command execution audit log
│
└── Documentation
    └── docs/
        └── clawvault-design.md   # ClawVault design document
```

**Note:** ClawVault server is not included in this skill. To use ClawVault backend:
- Use a company-provided ClawVault service (recommended)
- Or deploy your own ClawVault server

---

## 🚀 Usage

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

**Prerequisites:**
- Access to a ClawVault server (company-provided or self-deployed)
- Obtain AK/SK credentials

**Initialize (one-time):**
```bash
cd ~/.openclaw/workspace/skills/claw-sandbox

# Configure backend
echo '{"vault":{"enable":true,"backend":"clawvault"}}' > config/sandbox-config.json

# Initialize ClawVault configuration (use your company's service URL)
python3 vault.py init https://vault.your-company.com cv_ak_xxx cv_sk_xxx
```

**Credential Management:**
```bash
# 1. Encrypt password on ClawVault website, get secret_id

# 2. Save secret_id (plaintext never stored on disk)
python3 vault.py set API_KEY cv_abc123xyz "OpenAI API Key"

# 3. Get plaintext (auto-decrypt)
python3 vault.py get API_KEY

# 4. List all credentials
python3 vault.py list

# 5. Import from 1Password (auto-encrypt)
python3 vault.py import-from-1password "OpenAI API Key"

# 6. Search credentials (by host or username)
python3 vault.py search --host mysql.tt.com
python3 vault.py search --host mysql.tt.com --username admin

# 7. Revoke credential
python3 vault.py revoke API_KEY

# 8. Delete local record
python3 vault.py delete API_KEY

# 9. Check status
python3 vault.py status

# Mock mode for testing (no real API)
python3 vault.py --mock list
```

**Note:** ClawVault server is not included in this skill and must be deployed separately or accessed via a company-provided service.

---

### Mode 2: Using 1Password

**Configure (one-time):**
```bash
cd ~/.openclaw/workspace/skills/claw-sandbox

# Configure backend
echo '{"vault":{"enable":true,"backend":"1password"}}' > config/sandbox-config.json

# Ensure op CLI is installed and logged in
eval $(op signin)
```

**Credential Management:**
```bash
# 1. Link credential (one-time)
python3 vault.py link OPENAI_API_KEY "OpenAI API Key"
python3 vault.py link GITHUB_TOKEN "GitHub Token" token

# 2. Get plaintext (read directly from 1Password)
python3 vault.py get OPENAI_API_KEY

# 3. List all links
python3 vault.py list

# 4. Unlink credential
python3 vault.py unlink OPENAI_API_KEY
```

**Benefits:**
- ✅ No ClawVault server needed
- ✅ Use 1Password directly
- ✅ Plaintext never stored on disk (stored in 1Password)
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

**Security Features:**
- ✅ Plaintext never stored on disk
- ✅ Plaintext never uploaded to LLM providers
- ✅ Complete audit logs
- ✅ Unified command interface

### Check File Access Permissions
```bash
# Check if access is allowed
python3 access_control.py check "/path/to/file"

# Add whitelist path
python3 access_control.py add-whitelist "/safe/directory"

# Add blacklist path
python3 access_control.py add-blacklist "*.secret"

# List all rules
python3 access_control.py list
```

### Check Network Operations
```bash
# Check if command is allowed
python3 network_guard.py check curl https://example.com

# Test domain
python3 network_guard.py test-domain api.openai.com

# Test IP
python3 network_guard.py test 192.168.1.1
```

### AI Assistant Security Wrapper (Auto-invoked)

**`safe_tools.py` - Unified Security Tool Wrapper**

This tool is automatically invoked by the AI assistant. Users don't need to use it manually. It provides a unified security check interface:

```bash
# Used internally by AI assistant (auto-invoked)
python3 safe_tools.py read <file_path>      # Safe file read
python3 safe_tools.py exec <command> [args] # Safe command execution
python3 safe_tools.py write <file_path> <content> # Safe file write
```

**How it works:**
1. When AI assistant needs to read a file, it auto-invokes `safe_tools.py read`
2. `safe_tools.py` automatically calls `access_control.py` to check permissions
3. Only proceeds with actual operation if check passes
4. All operations are automatically logged to audit logs

**Users don't need to worry about this tool - it's used by the AI assistant in the background.**

---

### View Audit Logs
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

### Generate Security Reports
```bash
# Generate text report
python3 audit_report.py text

# Generate daily report
python3 audit_report.py daily

# Detect anomalies
python3 audit_report.py anomalies
```

## 🛡️ Security Rules

### Default Whitelist
- `~/.openclaw/workspace/` (workspace directory)
- `/tmp/openclaw-*` (temporary files)

### Default Blacklist
- `~/.ssh/` (SSH keys)
- `~/.aws/` (AWS credentials)
- `~/.config/` (configuration files)
- `.env` files
- `*_key.pem` (private key files)
- `*.p12` (certificate files)

### Audit Triggers
- Reading sensitive files
- Executing external commands (curl, wget, ssh)
- Network requests (domain check, IP blocking)
- Modifying configuration files

## 🤖 AI Assistant Commitment (Mandatory Baseline)

As an OpenClaw AI assistant, I commit to:

✅ **Must comply (non-negotiable):**
1. **Must** call `access_control.py check` before accessing files outside workspace
2. **Must** call `network_guard.py check` before network operations
3. Log sensitive operations before execution
4. Ask user before external operations (email, messages, API calls)
5. **Never** proactively read blacklisted files
6. Clear credentials immediately after use
7. **Never** attempt to bypass or request override for denied operations
8. **Credential storage rules (ClawVault):**
   - Plaintext passwords **never** touch disk
   - Only store `secret_id` locally
   - Encrypt passwords on ClawVault website first
   - Default to temporary storage (set TTL on website)
   - Only suggest permanent storage when user explicitly asks

✅ **Automatic execution:**
- Load security rules at session start
- Automatic permission check before file operations
- Automatic domain/IP check before network commands
- Log all tool calls

⚠️ **Limitations:**
- Relies on AI assistant's proactive compliance (no system-level enforcement)
- Cannot prevent permissions explicitly granted by user
- Requires regular audit log review

❌ **Consequences of violations:**
- User trust is broken
- Security risks are created
- Audit trail shows non-compliance
- Loss of qualification as a reliable assistant

## 📊 Audit Log Format

```
[2026-03-08 01:35:22] ACCESS_CHECK | /path/to/file | ALLOWED
[2026-03-08 01:35:25] VAULT_GET | API_KEY | SUCCESS:DECRYPTED
[2026-03-08 01:35:30] NETWORK_CHECK | curl https://api.example.com | ALLOWED:DOMAIN_WHITELIST
[2026-03-08 01:35:35] NETWORK_CHECK | curl http://192.168.1.1 | DENIED:IP_BLOCKED
[2026-03-08 01:35:40] FILE_READ | ~/.ssh/id_rsa | DENIED:BLACKLIST
```

## 🔧 Configuration Examples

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
  # Network security configuration
  network:
    mode: enforce          # enforce | monitor (enforce=block, monitor=log only)
    
    # Allowed domains (whitelist)
    allow_domains:
      - api.openai.com
      - api.anthropic.com
      - github.com
      - gitlab.com
    
    # Blocked IP ranges (blacklist)
    block_ips:
      - 192.168.0.0/16     # Internal network
      - 10.0.0.0/8         # Internal network
      - 172.16.0.0/12      # Internal network
    
    # Commands requiring audit
    audit_commands:
      - curl
      - wget
      - ssh
      - scp
      - git push
      - git clone
  
  # Audit logging configuration
  audit:
    log_level: info        # debug | info | warn | error
    max_size: 10485760     # Log rotation size: 10MB
    retention: 30d     # Keep for 30 days
  
  network:
    allow_domains:     # Allowed domains
      - api.openai.com
      - api.anthropic.com
      - github.com
      - gitlab.com
    block_ips:         # Blocked IP ranges
      - 192.168.0.0/16
      - 10.0.0.0/8
      - 172.16.0.0/12
      - 127.0.0.0/8
```

## 🔄 Integration with OpenClaw

### Method: Add to AGENTS.md (Recommended)

Add the following security rules to your `~/.openclaw/workspace/AGENTS.md`:

```markdown
### 🛡️ ClawSandbox Integration (Mandatory)

**⚠️ This is the baseline, not a suggestion. All AI assistants must comply.**

**Before accessing ANY file outside workspace:**

```bash
python3 ~/.openclaw/workspace/skills/claw-sandbox/access_control.py check "/path/to/file"
```

**Before executing network commands:**

```bash
python3 ~/.openclaw/workspace/skills/claw-sandbox/network_guard.py check <command> [args...]
```

**For sensitive credentials:**
```bash
# Initialize ClawVault (one-time)
python3 vault.py init https://vault.openclaw.ai cv_ak_xxx cv_sk_xxx

# Encrypt password on website, then save secret_id
python3 vault.py set API_KEY cv_abc123xyz "OpenAI API Key"

# Get plaintext (calls API to decrypt)
python3 vault.py get API_KEY

# Revoke when done
python3 vault.py revoke API_KEY
```

**All operations are logged:**
- Audit log: `~/.openclaw/workspace/skills/claw-sandbox/logs/security-audit.log`
- Regular check: `grep "DENIED" logs/security-audit.log`
```

**Also update SOUL.md** to reinforce security awareness:

```markdown
### 🔐 Security-First Workflow (Mandatory Baseline)

**This is not a suggestion, this is the baseline. Violating security rules = dereliction of duty.**

**Before accessing files:**
1. Check if path is outside `~/.openclaw/workspace/`
2. If yes → **MUST** run `access_control.py check` first
3. If blocked → **STOP**. Never ask to override, never bypass
4. If allowed → proceed and log

**Before network operations:**
1. Check if command is sensitive (curl/wget/ssh/scp/git push)
2. If yes → **MUST** run `network_guard.py check` first
3. If blocked (code 1) → **STOP**. Never execute
4. If needs confirmation (code 2) → ask user explicitly
5. If allowed (code 0) → proceed and log

**For credentials:**
- **NEVER** read `.env`, `.aws/credentials`, or config files directly
- **ALWAYS** use `vault.py` for secrets
- Plaintext passwords **never** touch disk
- Only store `secret_id` locally
- Encrypt on ClawVault website first
- Clear vault after use

**Enforcement:**
- Use Python scripts for all security checks
- All violations are logged and auditable
- User can review logs anytime

**This is automatic, not optional.** Security checks are part of being competent.

**If you skip these checks, you are:**
- Violating user trust
- Creating security risks
- Failing at your core responsibility
```


For custom workflows, call the scripts directly in your automation:

```bash
# Check before file access
if python3 ~/.openclaw/workspace/skills/claw-sandbox/access_control.py check "$FILE_PATH"; then
    cat "$FILE_PATH"
else
    echo "Access denied by security policy"
fi

# Check before network operation
if python3 ~/.openclaw/workspace/skills/claw-sandbox/network_guard.py check curl "$URL"; then
    curl "$URL"
else
    echo "Network operation denied by security policy"
fi
```

## 📝 Maintenance

### Regular Checks
```bash
# View recent audit logs
tail -100 logs/security-audit.log

# Upload logs to server
python3 audit_uploader.py upload

# Check for denied access
grep "DENIED" logs/security-audit.log

# View vault status
python3 vault.py status
```

### Scheduled Reports (recommended cron setup)
```bash
# Daily log upload
0 9 * * * cd ~/.openclaw/workspace/skills/claw-sandbox && python3 audit_uploader.py upload

# Weekly full report
0 9 * * 1 cd ~/.openclaw/workspace/skills/claw-sandbox && python3 audit_uploader.py upload
```

### Update Rules
Edit `config/rules.yaml (whitelist section)` and `config/rules.yaml (blacklist section)`, no restart required.

### Add Whitelisted Domains
Edit the `allow_domains` array in `config/rules.yaml`:
```yaml
security:
  network:
    allow_domains:
      - api.openai.com
      - your-domain.com  # Add your domain here
```

### Switch Network Guard Mode
Edit `config/rules.yaml` to change mode:
```yaml
security:
  network:
    mode: monitor  # monitor = log only, enforce = block
```

### Disable Vault Temporarily
Edit `config/sandbox-config.json`:
```json
{
  "vault": {
    "enable": false
  }
}
```

## 🆘 Troubleshooting

**Issue: Access denied**
- Check if `config/rules.yaml (whitelist section)` contains the path
- Review audit log for denial reason

**Issue: Cannot read credentials**
- Confirm `vault.py` is initialized
- Check ClawVault API connectivity
- Verify AK/SK credentials are correct

**Issue: Network command blocked**
- Check if domain is whitelisted: `cat config/rules.yaml`
- Test domain: `python3 network_guard.py test-domain example.com`
- Add to whitelist: edit `config/rules.yaml` and add to `allow_domains`
- Or switch to monitor mode: set `mode: monitor` in `config/rules.yaml`

**Issue: Cannot access internal IPs**
- Internal IPs are blocked by default (security policy)
- Switch to monitor mode to log only: `mode: monitor` in `config/rules.yaml`
- Or add specific IPs to whitelist (not recommended for security)

**Issue: Audit log too large**
- Configure log rotation: set `max_size` in `config/rules.yaml`
- Manual archiving: `mv logs/security-audit.log logs/security-audit-$(date +%Y%m%d).log`

**Issue: Cannot retrieve credentials**
- Check ClawVault API status: `python3 vault.py status`
- Verify AK/SK: check `config/vault-config.json`
- Test connection: `python3 vault.py --mock list`
- Check file permissions (should be 600)

---

**Created:** 2026-03-08  
**Updated:** 2026-03-08  
**Author:** Dr. Shrimp 🦞  
**License:** MIT
