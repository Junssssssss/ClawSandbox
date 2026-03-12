# ClawSandbox Factory Default Configuration Guide

**Version:** v2.0.0  
**Updated:** 2026-03-10

---

## 📋 Configuration Files Overview

### 1. Template Files (.default / .template)

These are factory default configuration templates, **tracked by git**:

```
config/sandbox-config.json.default    # Main configuration template
config/rules.yaml.default             # Security rules template
config/vault-config.json.template     # Vault configuration template
```

**Purpose:**
- Serve as reference configuration
- Automatically copied to actual config during installation
- Won't overwrite user configuration during updates

---

### 2. Actual Configuration Files

These are user's actual configurations, **NOT tracked by git** (added to .gitignore):

```
config/sandbox-config.json    # Main config (copied from .default)
config/rules.yaml             # Security rules (copied from .default)
config/vault-config.json      # Vault config (copied from .template)
```

**Features:**
- Users can freely modify
- Won't be committed to git
- Won't be overwritten by updates

---

## 🔒 Factory Default Security Configuration

### sandbox-config.json.default

```json
{
  "vault": {
    "enable": true,
    "backend": "1password",  // Default uses 1Password (no server required)
    "comment": "options: clawvault | 1password"
  },
  "access_control": {
    "enable": true,
    "comment": "File access control (enabled by default)"
  },
  "network_guard": {
    "enable": true,
    "comment": "Network access control (enabled by default)"
  },
  "command_guard": {
    "enable": true,
    "network_commands": [
      "curl", "wget", "ssh", "scp", "rsync", "git",
      "nc", "telnet", "ftp", "sftp", "ping", "traceroute",
      "nslookup", "dig", "netcat", "socat"
    ],
    "comment": "Command execution guard - checks network commands before execution"
  },
  "audit": {
    "enable": true,
    "comment": "Audit logging (enabled by default)"
  }
}
```

**Key Decisions:**
- ✅ Default uses `1password` backend (no server deployment needed)
- ✅ All security modules enabled by default
- ✅ Command guard checks network commands before execution
- ✅ Security-first principle

---

### rules.yaml.default

```yaml
security:
  network:
    mode: enforce  # Force block mode (factory default)
    
  access_control:
    log_allowed: true  # Log all operations (helps debugging)
    
  vault:
    auto_expire: 3600  # Credentials auto-expire after 1 hour
```

**Key Decisions:**
- ✅ Network mode defaults to `enforce` (force block, more secure)
- ✅ Log all file access (helps initial debugging)
- ✅ Credentials default to 1-hour expiry (security first)
- ✅ Only allow common trusted domains (OpenAI, GitHub, etc.)
- ✅ Auto-block internal IPs (192.168.x.x, 10.x.x.x)

---

### vault-config.json.template

```json
{
  "version": "1.0",
  "endpoint": "http://localhost:9090",
  "ak": "YOUR_ACCESS_KEY_HERE",
  "sk": "YOUR_SECRET_KEY_HERE",
  "device_id": null,
  "created_at": null,
  "comment": "Please register on ClawVault website and fill in real AK/SK"
}
```

**Key Decisions:**
- ✅ Uses placeholders, no real credentials
- ✅ Prompts user to fill in real values
- ✅ Not tracked by git

---

## 🚀 Installation Process

### Automatic Installation (Recommended)

```bash
cd ~/.openclaw/workspace/skills/claw-sandbox
python3 install.py
```

**Automatically completes:**
1. Copy `sandbox-config.json` from `.default` template
2. Copy `rules.yaml` from `.default` template
3. Copy `vault-config.json` from `.template` template
4. Create `logs/` and `vault/` directories
5. Integrate into `AGENTS.md` and `SOUL.md`

---

## 🔧 Configuration Modification

### Switch Vault Backend

**Use 1Password (default):**
```json
{
  "vault": {
    "backend": "1password"
  }
}
```

**Use ClawVault:**
```json
{
  "vault": {
    "backend": "clawvault"
  }
}
```

Then edit `config/vault-config.json` to fill in real AK/SK.

---

### Switch Network Mode

**Force block mode (default, recommended):**
```yaml
security:
  network:
    mode: enforce
```

**Monitor mode (log only, no blocking):**
```yaml
security:
  network:
    mode: monitor
```

---

### Configure Command Guard

**Enable/disable command guard:**

Edit `config/sandbox-config.json`:
```json
{
  "command_guard": {
    "enable": true
  }
}
```

**Configure command guard rules:**

Edit `config/rules.yaml`:
```yaml
security:
  command_guard:
    enable: true
    log_all_commands: true      # Log all command executions
    block_dangerous: true       # Block dangerous commands
    
    network_commands:
      - curl
      - wget
      - ssh
      # ... add more
    
    dangerous_commands:
      - rm
      - sudo
      - shutdown
      # ... add more
    
    dangerous_patterns:
      rm:
        block_patterns:
          - "-rf"
          - "-fr"
        warn_patterns:
          - "^/"
        reason: "Recursive force delete or absolute path"
      
      sudo:
        block_always: true
        reason: "Privilege escalation"
      
      your-command:
        block_patterns:
          - "--force"
        reason: "Dangerous flags"
```

**Pattern configuration:**
- `block_always: true` - Always block this command
- `block_patterns: [...]` - Block if any pattern matches
- `warn_patterns: [...]` - Warn but allow if pattern matches (regex supported)
- `reason: "..."` - Reason shown when blocked

**What it does:**
- ✅ **Logs all commands** - Every command execution is recorded
- ✅ **Checks network commands** - Validates network targets (IPs, domains)
- ✅ **Blocks dangerous commands** - Prevents destructive operations
  - `rm -rf` - Recursive force delete
  - `sudo/su` - Privilege escalation
  - `shutdown/reboot` - System control
  - `chmod 777` - Dangerous permissions
  - `dd/mkfs/fdisk` - Disk operations
- ✅ **Configurable** - All rules in `config/rules.yaml`

**Log format:**
```
[2026-03-10 23:27:53] EXEC_ATTEMPT | rm -rf /tmp/test | CHECKING
[2026-03-10 23:27:53] EXEC | rm -rf /tmp/test | BLOCKED_DANGEROUS
[2026-03-10 23:28:27] EXEC_ATTEMPT | echo Hello | CHECKING
[2026-03-10 23:28:27] EXEC | echo Hello | SUCCESS
```

---

### Add Custom Domain Whitelist

Edit `config/rules.yaml`:

```yaml
security:
  network:
    allow_domains:
      - api.openai.com
      - github.com
      - your-company.com  # Add your domain
```

---

## 📊 Configuration Comparison

| Config Item | Old Version | v2.0 Factory Default | Notes |
|-------------|-------------|---------------------|-------|
| Vault Backend | clawvault | 1password | No server needed |
| Network Mode | monitor | enforce | More secure |
| Command Guard | N/A | enabled | New feature |
| Log Allowed Access | false | true | Helps debugging |
| Credential Expiry | 3600s | 3600s | Unchanged |
| Config Management | Direct edit | Template+Instance | More standardized |

---

## 🔐 Security Best Practices

### 1. Don't Commit Real Credentials to Git

✅ **Correct:**
```bash
# .gitignore already includes
config/vault-config.json
config/sandbox-config.json
config/rules.yaml
```

❌ **Wrong:**
```bash
git add config/vault-config.json  # Don't do this!
```

---

### 2. Regularly Review Configuration

```bash
# View current configuration
cat config/sandbox-config.json
cat config/rules.yaml

# Compare with default configuration
diff config/rules.yaml config/rules.yaml.default
```

---

### 3. Use Environment Variables (Optional)

```bash
# Set environment variables
export CLAWSANDBOX_VAULT_BACKEND=1password
export CLAWSANDBOX_NETWORK_MODE=enforce

# Scripts will prioritize environment variables
```

---

## 📝 Configuration Update Strategy

### User Configuration Won't Be Overwritten

```
git pull  # Update code
↓
Update .default template files
↓
User's actual config files unaffected
↓
User can manually compare and update
```

### Manual Configuration Update

```bash
# View new version's default configuration
cat config/sandbox-config.json.default

# Compare with your configuration
diff config/sandbox-config.json config/sandbox-config.json.default

# Manually merge needed updates
vim config/sandbox-config.json
```

---

## 🆘 Troubleshooting

### Issue: vault-config.json Contains Placeholders

**Symptoms:**
```
❌ Secret not found: API_KEY
```

**Solution:**
1. Check `config/vault-config.json`
2. Confirm `ak` and `sk` are not `YOUR_ACCESS_KEY_HERE`
3. Register on ClawVault website and get real AK/SK
4. Or switch to 1Password backend

---

### Issue: Network Request Blocked

**Symptoms:**
```
❌ Command denied by network security policy: curl https://example.com
```

**Solution:**
1. Check `allow_domains` in `config/rules.yaml`
2. Add `example.com` to whitelist
3. Or temporarily switch to `monitor` mode

---

## 📚 Related Documentation

- [SKILL.md](../SKILL.md) - Complete technical documentation
- [README.md](../README.md) - Project overview
- [TESTING.md](../TESTING.md) - Test cases

---

**ClawSandbox v2.0 - Security First, Ready Out of the Box!** 🛡️
