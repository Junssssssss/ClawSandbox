# Changelog

All notable changes to ClawSandbox will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [2.0.0] - 2026-03-10

### 🎉 Major Release - Production Ready

ClawSandbox v2.0.0 is a complete rewrite with enhanced security, internationalization, and production-ready features.

---

### ✨ Added

#### Core Features
- **Unified Vault Entry Point**: Single `vault.py` with automatic backend routing (ClawVault/1Password)
- **1Password Integration**: Full support for 1Password CLI as credential backend
- **Safe Tools Wrapper**: `safe_tools.py` for secure file read/write/exec operations
- **6-Layer Command Security**: Command injection detection, dangerous command blacklist, network checks, file access control, sensitive command monitoring, audit logging
- **Automatic Installation**: `install.py` script for one-command setup
- **Configuration Template System**: Separate template files (.default/.template) and actual config files

#### Security Enhancements
- **Factory Default Security**: Enforce mode by default, 1-hour credential expiry, comprehensive logging
- **Credential Protection**: Plaintext passwords never touch disk, only encrypted secret_id stored
- **Network Security**: Auto-block internal IPs (192.168.x.x, 10.x.x.x, 172.16.x.x), domain whitelist
- **File Access Control**: Whitelist/blacklist mechanism, auto-protect sensitive files (.ssh/, .aws/, .env)
- **Audit Logging**: 5 separate log files (security, file, network, command, vault) with rotation

#### Internationalization
- **6 Language Support**: English, 中文, 日本語, 한국어, Français, Deutsch
- **12 Multilingual Documents**: 6 SKILL.md + 6 README.md
- **Fully Translated**: All Python code, config files, and documentation in English
- **Language Navigation**: Cross-references between all language versions

#### Documentation
- **Comprehensive Guides**: SKILL.md, README.md, TESTING.md, DEFAULT-CONFIG.md
- **Architecture Docs**: architecture-v2.0.md, deployment-guide-v2.0.md
- **Security Docs**: credential-manager-security.md, audit-log-format.md
- **40+ Test Cases**: Functional tests in TESTING.md
- **17 AI Interaction Tests**: AI assistant security tests in TESTING-AI.md (internal)

---

### 🔄 Changed

#### Architecture
- **Backend Switching**: One-line config change to switch between ClawVault and 1Password
- **Simplified Structure**: Removed redundant shell wrappers, unified Python entry points
- **Config Management**: Template-based configuration prevents user config overwrite during updates

#### Security Defaults
- **Network Mode**: Changed from `monitor` to `enforce` (force block by default)
- **Access Logging**: Changed from `log_allowed: false` to `true` (helps debugging)
- **Vault Backend**: Changed from `clawvault` to `1password` (no server required)
- **Credential Expiry**: Explicit 1-hour default (was implicit)

#### Code Quality
- **English Codebase**: All Python files, config files, and comments translated to English
- **Type Hints**: Added type annotations to core functions
- **Error Handling**: Improved error messages and exception handling
- **Logging**: Structured logging with consistent format

---

### 🗑️ Removed

#### Deprecated Features
- **Shell Wrappers**: Removed `access-control.sh`, `network-guard.sh`, `safe-exec.sh`, `safe-read.sh`
- **Duplicate Scripts**: Removed `safe_read.py`, `safe_exec.py` (merged into `safe_tools.py`)
- **Internal Docs**: Moved 12 internal documents to `docs/internal/` or deleted

#### Security
- **ClawVault Server**: Removed from public repository (company private code)
- **Example Credentials**: Removed real AK/SK from config files, replaced with placeholders
- **Sensitive Examples**: Moved `ssh-connect.sh` to `examples/` with security warnings

---

### 🔒 Security

#### Enhancements
- **Credential Vault**: AES-256-GCM encryption, server-side key management
- **Access Control**: Strict whitelist/blacklist with pattern matching
- **Network Guard**: Domain whitelist + IP blacklist with CIDR support
- **Audit Trail**: Immutable append-only logs with timestamp and action tracking
- **Command Injection Protection**: Detect and block dangerous characters (;, &&, ||, |, `, $, >, <)

#### Compliance
- **No Plaintext Storage**: Credentials never stored in plaintext on disk
- **Git Safety**: Real config files excluded from git (.gitignore)
- **Least Privilege**: Default deny policy, explicit allow required
- **Audit Logging**: All security-relevant operations logged

---

### 🐛 Fixed

#### Security Fixes
- **Credential Leakage**: Fixed vault-config.json containing real credentials in repository
- **Network Bypass**: Fixed monitor mode allowing internal IP access
- **Path Traversal**: Enhanced path expansion and validation
- **Command Injection**: Added comprehensive command validation

#### Functionality Fixes
- **1Password Integration**: Fixed `import-from-1password` command
- **Config Loading**: Fixed YAML parsing errors with special characters
- **Log Rotation**: Fixed audit log size limits
- **Error Messages**: Improved clarity and actionability

---

### 📊 Statistics

- **Code**: 11 Python modules, ~3,000 lines
- **Documentation**: ~80,000 words across 6 languages
- **Test Coverage**: 40+ functional tests, 17 AI interaction tests
- **Languages**: 6 (English, Chinese, Japanese, Korean, French, German)
- **Population Coverage**: ~3.5 billion people

---

### 🚀 Upgrade Guide

#### From v1.x to v2.0

1. **Backup your configuration**:
   ```bash
   cp config/sandbox-config.json config/sandbox-config.json.backup
   cp config/rules.yaml config/rules.yaml.backup
   ```

2. **Pull latest code**:
   ```bash
   cd ~/.openclaw/workspace/skills/claw-sandbox
   git pull
   ```

3. **Run installation**:
   ```bash
   python3 install.py
   ```

4. **Review new defaults**:
   ```bash
   diff config/sandbox-config.json config/sandbox-config.json.default
   diff config/rules.yaml config/rules.yaml.default
   ```

5. **Update your config** (if needed):
   - Network mode: `monitor` → `enforce` (recommended)
   - Vault backend: `clawvault` → `1password` (if no server)
   - Access logging: `log_allowed: false` → `true` (for debugging)

6. **Test the installation**:
   ```bash
   python3 access_control.py check ~/.ssh/id_rsa  # Should deny
   python3 network_guard.py check curl http://192.168.1.1  # Should deny
   python3 vault.py list  # Should work
   ```

---

### 🙏 Acknowledgments

- **OpenClaw Team**: For the amazing AI assistant framework
- **1Password**: For the excellent CLI tool
- **Community**: For feedback and testing

---

### 📝 Notes

- **Breaking Changes**: Configuration file format changed, manual migration required
- **Python 3.8+**: Minimum Python version requirement
- **1Password CLI**: Required if using 1password backend
- **ClawVault Server**: Optional, only needed for clawvault backend

---

## [1.0.0] - 2026-03-08

### Initial Release

- Basic file access control
- Network security guard
- ClawVault integration
- Audit logging
- Chinese documentation

---

## Links

- **Repository**: https://github.com/yourusername/claw-sandbox
- **Documentation**: [README.md](README.md)
- **Issues**: https://github.com/yourusername/claw-sandbox/issues
- **Discussions**: https://github.com/yourusername/claw-sandbox/discussions

---

**Legend**:
- ✨ Added: New features
- 🔄 Changed: Changes in existing functionality
- 🗑️ Removed: Removed features
- 🔒 Security: Security improvements
- 🐛 Fixed: Bug fixes
- 📊 Statistics: Project metrics
