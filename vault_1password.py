#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
vault_1password.py - 1Password backend for credential management
Purpose: Use 1Password CLI as credential storage backend
"""

import sys
import json
import subprocess
from pathlib import Path
from datetime import datetime

# Import audit logger
from audit_logger import write_log

# Path configuration
SCRIPT_DIR = Path(__file__).parent.resolve()
VAULT_DIR = SCRIPT_DIR / "vault"
VAULT_FILE = VAULT_DIR / "1password-vault.json"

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

def check_1password_cli() -> bool:
    """Check if 1Password CLI is installed"""
    try:
        result = subprocess.run(['op', '--version'], capture_output=True, text=True)
        return result.returncode == 0
    except FileNotFoundError:
        return False

def load_vault() -> dict:
    """Load vault data"""
    if not VAULT_FILE.exists():
        return {}
    
    try:
        with open(VAULT_FILE, 'r') as f:
            return json.load(f)
    except Exception as e:
        log_warn(f"Failed to load vault: {e}")
        return {}

def save_vault(data: dict):
    """Save vault data"""
    VAULT_DIR.mkdir(parents=True, exist_ok=True)
    
    try:
        with open(VAULT_FILE, 'w') as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        log_error(f"Failed to save vault: {e}")

def op_get_item(item_name: str, field: str = None) -> str:
    """Get item from 1Password"""
    try:
        if field:
            cmd = ['op', 'item', 'get', item_name, '--fields', field]
        else:
            cmd = ['op', 'item', 'get', item_name, '--format', 'json']
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            return result.stdout.strip()
        else:
            return None
    except Exception as e:
        log_error(f"Failed to get item from 1Password: {e}")
        return None

# ========== Commands ==========

def cmd_link(key: str, item_name: str, field: str = 'password'):
    """Link key to 1Password item"""
    if not key or not item_name:
        log_error("Usage: vault.py link <key> <item_name> [field]")
        return 1
    
    if not check_1password_cli():
        log_error("1Password CLI not found. Please install: https://1password.com/downloads/command-line/")
        return 1
    
    # Test if item exists
    value = op_get_item(item_name, field)
    if value is None:
        log_error(f"Failed to get item from 1Password: {item_name}")
        return 1
    
    # Save link
    vault = load_vault()
    vault[key] = {
        'item': item_name,
        'field': field,
        'created_at': datetime.now().isoformat()
    }
    save_vault(vault)
    
    log_info(f"✅ Linked {key} to 1Password item: {item_name}")
    write_log("vault", "LINK_1PASSWORD", key, "SUCCESS")
    return 0

def cmd_get(key: str):
    """Get credential value"""
    if not key:
        log_error("Usage: vault.py get <key>")
        return 1
    
    if not check_1password_cli():
        log_error("1Password CLI not found")
        return 1
    
    vault = load_vault()
    
    if key not in vault:
        log_error(f"Key not found: {key}")
        write_log("vault", "GET_1PASSWORD", key, "FAILED")
        return 1
    
    item_info = vault[key]
    value = op_get_item(item_info['item'], item_info['field'])
    
    if value is None:
        log_error(f"Failed to get value from 1Password")
        write_log("vault", "GET_1PASSWORD", key, "FAILED")
        return 1
    
    print(value)
    write_log("vault", "GET_1PASSWORD", key, "SUCCESS")
    return 0

def cmd_list():
    """List all linked credentials"""
    vault = load_vault()
    
    if not vault:
        log_info("No credentials linked")
        return 0
    
    print(f"\n{Colors.BLUE}Linked Credentials:{Colors.NC}\n")
    for key, info in vault.items():
        print(f"  {Colors.GREEN}{key}{Colors.NC}")
        print(f"    Item: {info['item']}")
        print(f"    Field: {info['field']}")
        print(f"    Created: {info['created_at']}")
        print()
    
    return 0

def cmd_unlink(key: str):
    """Unlink credential"""
    if not key:
        log_error("Usage: vault.py unlink <key>")
        return 1
    
    vault = load_vault()
    
    if key not in vault:
        log_error(f"Key not found: {key}")
        return 1
    
    del vault[key]
    save_vault(vault)
    
    log_info(f"✅ Unlinked: {key}")
    write_log("vault", "UNLINK_1PASSWORD", key, "SUCCESS")
    return 0

def cmd_import_from_1password(item_name: str, key: str = None):
    """Import credential from 1Password"""
    if not item_name:
        log_error("Usage: vault.py import-from-1password <item_name> [key]")
        return 1
    
    if not check_1password_cli():
        log_error("1Password CLI not found")
        return 1
    
    # Use item name as key if not provided
    if not key:
        key = item_name.replace(' ', '_').upper()
    
    return cmd_link(key, item_name)

def show_help():
    """Show help information"""
    print("""vault.py - 1Password Backend

Usage:
  vault.py <command> [options]

Commands:
  link <key> <item_name> [field]    Link key to 1Password item
  get <key>                         Get credential value
  list                              List all linked credentials
  unlink <key>                      Unlink credential
  import-from-1password <item> [key] Import from 1Password
  help                              Show this help

Examples:
  # Link API key
  vault.py link API_KEY "OpenAI API Key"
  
  # Get credential
  vault.py get API_KEY
  
  # List all
  vault.py list
  
  # Import from 1Password
  vault.py import-from-1password "GitHub Token" GITHUB_TOKEN

Requirements:
  - 1Password CLI: https://1password.com/downloads/command-line/
  - Signed in: op signin

Configuration:
  Vault file: ~/.openclaw/workspace/skills/claw-sandbox/vault/1password-vault.json
""")

def main():
    if len(sys.argv) < 2:
        show_help()
        return 0
    
    command = sys.argv[1]
    
    if command == 'link':
        key = sys.argv[2] if len(sys.argv) > 2 else None
        item = sys.argv[3] if len(sys.argv) > 3 else None
        field = sys.argv[4] if len(sys.argv) > 4 else 'password'
        return cmd_link(key, item, field)
    
    elif command == 'get':
        key = sys.argv[2] if len(sys.argv) > 2 else None
        return cmd_get(key)
    
    elif command == 'list':
        return cmd_list()
    
    elif command == 'unlink':
        key = sys.argv[2] if len(sys.argv) > 2 else None
        return cmd_unlink(key)
    
    elif command == 'import-from-1password':
        item = sys.argv[2] if len(sys.argv) > 2 else None
        key = sys.argv[3] if len(sys.argv) > 3 else None
        return cmd_import_from_1password(item, key)
    
    elif command in ['help', '--help', '-h']:
        show_help()
        return 0
    
    else:
        log_error(f"Unknown command: {command}")
        show_help()
        return 1

if __name__ == '__main__':
    sys.exit(main())
