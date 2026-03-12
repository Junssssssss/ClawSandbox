#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
init.py - ClawSandbox initialization
Purpose: Initialize configuration and setup
"""

import sys
import json
from pathlib import Path
from datetime import datetime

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

def init_vault_config(endpoint: str, ak: str, sk: str) -> int:
    """Initialize vault configuration"""
    SCRIPT_DIR = Path(__file__).parent.resolve()
    CONFIG_DIR = SCRIPT_DIR / "config"
    VAULT_CONFIG = CONFIG_DIR / "vault-config.json"
    
    if not endpoint or not ak or not sk:
        log_error("Usage: init.py vault <endpoint> <ak> <sk>")
        print("\nExamples:")
        print("  init.py vault https://vault.openclaw.ai cv_ak_xxx cv_sk_xxx")
        return 1
    
    # Create config directory
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    
    # Create vault config
    config = {
        "version": "1.0",
        "endpoint": endpoint,
        "ak": ak,
        "sk": sk,
        "device_id": None,
        "created_at": datetime.now().isoformat(),
        "comment": "ClawVault configuration"
    }
    
    try:
        with open(VAULT_CONFIG, 'w') as f:
            json.dump(config, f, indent=2)
        
        VAULT_CONFIG.chmod(0o600)
        log_info(f"✅ Vault configuration saved: {VAULT_CONFIG}")
        return 0
    
    except Exception as e:
        log_error(f"Failed to save configuration: {e}")
        return 1

def init_sandbox_config() -> int:
    """Initialize sandbox configuration"""
    SCRIPT_DIR = Path(__file__).parent.resolve()
    CONFIG_DIR = SCRIPT_DIR / "config"
    SANDBOX_CONFIG = CONFIG_DIR / "sandbox-config.json"
    
    # Create config directory
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    
    # Default configuration
    config = {
        "vault": {
            "enable": True,
            "backend": "1password",
            "comment": "Backend options: clawvault | 1password"
        },
        "access_control": {
            "enable": True,
            "comment": "File access control (enabled by default)"
        },
        "network_guard": {
            "enable": True,
            "comment": "Network access control (enabled by default)"
        },
        "audit": {
            "enable": True,
            "comment": "Audit logging (enabled by default)"
        }
    }
    
    try:
        with open(SANDBOX_CONFIG, 'w') as f:
            json.dump(config, f, indent=2)
        
        log_info(f"✅ Sandbox configuration saved: {SANDBOX_CONFIG}")
        return 0
    
    except Exception as e:
        log_error(f"Failed to save configuration: {e}")
        return 1

def show_help():
    """Show help information"""
    print("""init.py - ClawSandbox initialization

Usage:
  init.py <command> [options]

Commands:
  vault <endpoint> <ak> <sk>    Initialize vault configuration
  sandbox                       Initialize sandbox configuration
  help                          Show this help

Examples:
  # Initialize vault
  init.py vault https://vault.openclaw.ai cv_ak_xxx cv_sk_xxx
  
  # Initialize sandbox
  init.py sandbox

Note:
  For most users, use install.py instead of init.py
  install.py will automatically set up everything
""")

def main():
    if len(sys.argv) < 2:
        show_help()
        return 1
    
    command = sys.argv[1]
    
    if command == 'vault':
        if len(sys.argv) < 5:
            log_error("Usage: init.py vault <endpoint> <ak> <sk>")
            return 1
        return init_vault_config(sys.argv[2], sys.argv[3], sys.argv[4])
    
    elif command == 'sandbox':
        return init_sandbox_config()
    
    elif command in ['help', '--help', '-h']:
        show_help()
        return 0
    
    else:
        log_error(f"Unknown command: {command}")
        show_help()
        return 1

if __name__ == '__main__':
    sys.exit(main())
