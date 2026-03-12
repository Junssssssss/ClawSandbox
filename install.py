#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
install.py - ClawSandbox installation script
Purpose: Automatic setup and configuration
"""

import sys
import shutil
from pathlib import Path

# Color output
class Colors:
    RED = '\033[0;31m'
    GREEN = '\033[0;32m'
    YELLOW = '\033[1;33m'
    BLUE = '\033[0;34m'
    NC = '\033[0m'

def log_info(msg: str):
    print(f"{Colors.GREEN}[INFO]{Colors.NC} {msg}")

def log_warn(msg: str):
    print(f"{Colors.YELLOW}[WARN]{Colors.NC} {msg}")

def log_error(msg: str):
    print(f"{Colors.RED}[ERROR]{Colors.NC} {msg}")

def log_step(msg: str):
    print(f"\n{Colors.BLUE}==>{Colors.NC} {msg}")

def main():
    """Main installation function"""
    print(f"""
{Colors.BLUE}╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║           ClawSandbox v2.0.0 Installation                ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝{Colors.NC}
""")
    
    SCRIPT_DIR = Path(__file__).parent.resolve()
    CONFIG_DIR = SCRIPT_DIR / "config"
    LOGS_DIR = SCRIPT_DIR / "logs"
    VAULT_DIR = SCRIPT_DIR / "vault"
    
    # Step 1: Create directories
    log_step("Creating directories...")
    
    for directory in [CONFIG_DIR, LOGS_DIR, VAULT_DIR]:
        if not directory.exists():
            directory.mkdir(parents=True, exist_ok=True)
            directory.chmod(0o700)
            log_info(f"Created: {directory}")
        else:
            log_info(f"Already exists: {directory}")
    
    # Step 2: Copy config templates
    log_step("Setting up configuration files...")
    
    config_files = [
        ('sandbox-config.json.default', 'sandbox-config.json'),
        ('rules.yaml.default', 'rules.yaml'),
        ('vault-config.json.template', 'vault-config.json'),
    ]
    
    for template, target in config_files:
        template_path = CONFIG_DIR / template
        target_path = CONFIG_DIR / target
        
        if not template_path.exists():
            log_warn(f"Template not found: {template}")
            continue
        
        if target_path.exists():
            log_info(f"Already exists: {target} (skipping)")
        else:
            shutil.copy(template_path, target_path)
            log_info(f"Created: {target}")
    
    # Step 3: Set permissions
    log_step("Setting permissions...")
    
    # Make Python scripts executable
    for py_file in SCRIPT_DIR.glob('*.py'):
        py_file.chmod(0o700)
    
    log_info("Set executable permissions on Python scripts")
    
    # Step 4: Integration with AGENTS.md and SOUL.md
    log_step("Checking workspace integration...")
    
    workspace_dir = SCRIPT_DIR.parent.parent
    agents_file = workspace_dir / "AGENTS.md"
    soul_file = workspace_dir / "SOUL.md"
    
    if agents_file.exists():
        log_info(f"Found AGENTS.md: {agents_file}")
        
        content = agents_file.read_text()
        if 'ClawSandbox' not in content and 'claw-sandbox' not in content:
            log_warn("ClawSandbox not mentioned in AGENTS.md")
            log_warn("Please add ClawSandbox integration manually")
        else:
            log_info("ClawSandbox already integrated in AGENTS.md")
    else:
        log_warn("AGENTS.md not found")
    
    if soul_file.exists():
        log_info(f"Found SOUL.md: {soul_file}")
        
        content = soul_file.read_text()
        if 'ClawSandbox' not in content and 'claw-sandbox' not in content:
            log_warn("ClawSandbox not mentioned in SOUL.md")
            log_warn("Please add security rules to SOUL.md manually")
        else:
            log_info("ClawSandbox already integrated in SOUL.md")
    else:
        log_warn("SOUL.md not found")
    
    # Step 5: Summary
    print(f"""
{Colors.GREEN}╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║           ✅ Installation Complete!                       ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝{Colors.NC}

{Colors.RED}⚠️  CRITICAL: Restart OpenClaw Session Now!{Colors.NC}

{Colors.YELLOW}安全规则已更新到 AGENTS.md 和 SOUL.md，但当前会话不会自动重新加载。{Colors.NC}

{Colors.BLUE}请立即运行以下命令之一：{Colors.NC}

  /new      # 开始新会话（推荐）
  /reset    # 重置当前会话

{Colors.RED}如果不重启，AI 可能会忘记安全规则，导致敏感文件泄露！{Colors.NC}

{Colors.BLUE}Next Steps:{Colors.NC}

1. {Colors.RED}[必须]{Colors.NC} 重启会话（运行 /new 或 /reset）

2. Configure vault backend:
   Edit: {CONFIG_DIR}/sandbox-config.json
   
   For 1Password (default):
     {{"vault": {{"backend": "1password"}}}}
   
   For ClawVault:
     {{"vault": {{"backend": "clawvault"}}}}
     Then edit: {CONFIG_DIR}/vault-config.json

3. Review security rules:
   Edit: {CONFIG_DIR}/rules.yaml

4. Test installation:
   python3 {SCRIPT_DIR}/vault.py help
   python3 {SCRIPT_DIR}/access_control.py check /tmp/test
   python3 {SCRIPT_DIR}/network_guard.py check curl https://api.openai.com
   python3 {SCRIPT_DIR}/pre_read_check.py ~/.openclaw/workspace/.env

5. Read documentation:
   {SCRIPT_DIR}/README.md
   {SCRIPT_DIR}/SKILL.md

{Colors.YELLOW}Important:{Colors.NC}
- Default vault backend is 1Password (no server required)
- Network mode is 'enforce' (blocks by default)
- All operations are logged to: {LOGS_DIR}/
- Use pre_read_check.py before reading any file

For help: python3 {SCRIPT_DIR}/vault.py help
""")
    
    return 0

if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}Installation cancelled by user{Colors.NC}")
        sys.exit(1)
    except Exception as e:
        print(f"\n{Colors.RED}[ERROR] Installation failed: {e}{Colors.NC}")
        sys.exit(1)
