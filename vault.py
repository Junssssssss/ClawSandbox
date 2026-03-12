#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
vault.py - Credential vault management (unified entry point)
Purpose: Securely store and retrieve sensitive credentials
Supports: ClawVault (server) and 1Password (local) backends
"""

import sys
import os
import json
import subprocess
from pathlib import Path
from datetime import datetime

# Path configuration
SCRIPT_DIR = Path(__file__).parent.resolve()
CLAWVAULT_CLIENT = SCRIPT_DIR / "clawvault-client" / "clawvault.py"
VENV_PYTHON = SCRIPT_DIR / "clawvault-client" / "venv" / "bin" / "python3"
AUDIT_LOG = SCRIPT_DIR / "logs" / "vault-audit.log"
SANDBOX_CONFIG = SCRIPT_DIR / "config" / "sandbox-config.json"

# Color output
class Colors:
    RED = '\033[0;31m'
    GREEN = '\033[0;32m'
    YELLOW = '\033[1;33m'
    BLUE = '\033[0;34m'
    NC = '\033[0m'

def get_vault_backend() -> str:
    """Load vault backend configuration"""
    if not SANDBOX_CONFIG.exists():
        return "clawvault"
    
    try:
        with open(SANDBOX_CONFIG) as f:
            config = json.load(f)
        return config.get('vault', {}).get('backend', 'clawvault')
    except Exception as e:
        log_warn(f"Failed to read configuration, using default: {e}")
        return "clawvault"

def is_vault_enabled() -> bool:
    """Check if vault feature is enabled"""
    if not SANDBOX_CONFIG.exists():
        return True
    
    try:
        with open(SANDBOX_CONFIG) as f:
            config = json.load(f)
        return config.get('vault', {}).get('enable', True)
    except Exception as e:
        log_warn(f"Failed to read configuration: {e}")
        return True

def log_audit(action: str, target: str, result: str):
    """Write audit log"""
    AUDIT_LOG.parent.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    with open(AUDIT_LOG, 'a') as f:
        f.write(f"[{timestamp}] VAULT_{action} | {target} | {result}\n")

def log_info(msg: str):
    print(f"{Colors.GREEN}[INFO]{Colors.NC} {msg}")

def log_warn(msg: str):
    print(f"{Colors.YELLOW}[WARN]{Colors.NC} {msg}")

def log_error(msg: str):
    print(f"{Colors.RED}[ERROR]{Colors.NC} {msg}")

def check_clawvault() -> bool:
    """Check if ClawVault client exists"""
    if not CLAWVAULT_CLIENT.exists():
        log_error(f"ClawVault client does not exist: {CLAWVAULT_CLIENT}")
        return False
    return True

def run_clawvault(args: list, mock: bool = False) -> int:
    """Run ClawVault client"""
    python_cmd = str(VENV_PYTHON) if VENV_PYTHON.exists() else sys.executable
    cmd = [python_cmd, str(CLAWVAULT_CLIENT)]
    
    if mock:
        cmd.append('--mock')
    
    cmd.extend(args)
    result = subprocess.run(cmd)
    return result.returncode

# ========== ClawVault Operations ==========

def vault_init(endpoint: str, ak: str, sk: str, mock: bool = False):
    """Initialize ClawVault configuration"""
    if not endpoint or not ak or not sk:
        log_error("Usage: vault.py init <endpoint> <ak> <sk>")
        print("\nExamples:")
        print("  vault.py init https://vault.openclaw.ai cv_ak_xxx cv_sk_xxx")
        return 1
    
    if not check_clawvault():
        return 1
    
    result = run_clawvault(['init', endpoint, ak, sk], mock)
    if result == 0:
        log_audit("INIT", "config", "SUCCESS")
    return result

def vault_set(key: str, secret_id: str, label: str = None, mock: bool = False):
    """Save credential (using secret_id)"""
    if not key or not secret_id:
        log_error("Usage: vault.py set <key> <secret_id> [label]")
        print("\nNote:")
        print("  1. First register on ClawVault and get secret_id")
        print("  2. This command saves the secret_id reference")
        print("\nExamples:")
        print('  vault.py set API_KEY cv_abc123xyz "OpenAI API Key"')
        return 1
    
    if not check_clawvault():
        return 1
    
    args = ['set', key, secret_id]
    if label:
        args.extend(['--label', label])
    
    result = run_clawvault(args, mock)
    if result == 0:
        log_audit("SET", key, "SUCCESS")
    return result

def vault_get(key: str, mock: bool = False):
    """Get credential value"""
    if not key:
        log_error("Usage: vault.py get <key>")
        return 1
    
    if not check_clawvault():
        return 1
    
    result = run_clawvault(['get', key], mock)
    if result == 0:
        log_audit("GET", key, "SUCCESS")
    else:
        log_audit("GET", key, "FAILED")
    return result

def vault_list(mock: bool = False):
    """List all credentials"""
    if not check_clawvault():
        return 1
    
    return run_clawvault(['list'], mock)

def vault_delete(key: str, mock: bool = False):
    """Delete credential record"""
    if not key:
        log_error("Usage: vault.py delete <key>")
        return 1
    
    if not check_clawvault():
        return 1
    
    result = run_clawvault(['delete', key], mock)
    if result == 0:
        log_audit("DELETE", key, "SUCCESS")
    return result

def vault_revoke(key: str, mock: bool = False):
    """Revoke credential (delete from server)"""
    if not key:
        log_error("Usage: vault.py revoke <key>")
        return 1
    
    if not check_clawvault():
        return 1
    
    result = run_clawvault(['revoke', key], mock)
    if result == 0:
        log_audit("REVOKE", key, "SUCCESS")
    return result

def vault_search(host: str = None, username: str = None, mock: bool = False):
    """Search credentials by host/username"""
    if not host and not username:
        log_error("Usage: vault.py search --host <host> [--username <username>]")
        return 1
    
    if not check_clawvault():
        return 1
    
    args = ['search']
    if host:
        args.extend(['--host', host])
    if username:
        args.extend(['--username', username])
    
    return run_clawvault(args, mock)

def vault_status(mock: bool = False):
    """View vault status"""
    if not check_clawvault():
        return 1
    
    return run_clawvault(['status'], mock)

def vault_import_from_1password(item_name: str, key: str = None, mock: bool = False):
    """Import credential from 1Password"""
    if not item_name:
        log_error("Usage: vault.py import-from-1password <item_name> [key]")
        print("\nExamples:")
        print("  vault.py import-from-1password 'OpenAI API Key'")
        print("  vault.py import-from-1password 'OpenAI API Key' API_KEY")
        return 1
    
    # Use 1Password CLI to get the credential
    try:
        result = subprocess.run(
            ['op', 'item', 'get', item_name, '--format', 'json'],
            capture_output=True,
            text=True,
            check=True
        )
        
        item_data = json.loads(result.stdout)
        
        # Extract password/credential
        password = None
        for field in item_data.get('fields', []):
            if field.get('type') == 'CONCEALED' or field.get('id') == 'password':
                password = field.get('value')
                break
        
        if not password:
            log_error("No password found in 1Password item")
            return 1
        
        # Determine key name
        if not key:
            key = item_name.upper().replace(' ', '_')
        
        # Save to ClawVault
        log_info(f"Importing '{item_name}' as '{key}'...")
        result = vault_set(key, password, item_name, mock)
        
        if result == 0:
            log_info(f"✅ Successfully imported from 1Password")
            log_info(f"   Use: python3 vault.py get {key}")
        else:
            log_error("Failed to save credential")
        
        log_audit("IMPORT_1PASSWORD", item_name, "SUCCESS" if result == 0 else "FAILED")
        return result
        
    except subprocess.CalledProcessError as e:
        log_error(f"Failed to access 1Password: {e}")
        log_error("Make sure 1Password CLI is installed and you're signed in")
        log_audit("IMPORT_1PASSWORD", item_name, "FAILED")
        return 1
    except Exception as e:
        log_error(f"Error: {e}")
        log_audit("IMPORT_1PASSWORD", item_name, "FAILED")
        return 1

# ========== Deprecated Commands ==========

def vault_get_from_1password():
    """Deprecated: use import-from-1password instead"""
    log_warn("This command is deprecated, use new command:")
    log_warn("  vault.py import-from-1password <item_name> [key]")
    return 1

def vault_set_expire():
    """Deprecated: expiration time feature"""
    log_warn("This feature is not yet implemented")
    log_warn("  ClawVault supports TTL configuration")
    return 1

def vault_set_permanent():
    """Deprecated: permanent save feature"""
    log_warn("This feature is not yet implemented")
    log_warn("  ClawVault supports TTL configuration (set to 0 for permanent)")
    return 1

# ========== Help ==========

def show_help():
    """Show help information"""
    print("""vault.py - Credential Vault Management Tool

Usage:
  vault.py [--mock] <command> [options]

Commands:
  init <endpoint> <ak> <sk>       Initialize ClawVault configuration
  set <key> <secret_id> [label]   Save credential (secret_id)
  get <key>                        Get credential value
  list                             List all credentials
  search --host <host>             Search credentials by host
  delete <key>                     Delete credential record
  revoke <key>                     Revoke credential (delete from server)
  import-from-1password <item> [key]  Import from 1Password
  status                           View vault status
  help                             Show this help

Options:
  --mock                           Mock mode (for testing)

Workflow:
  1. Initialize configuration (first time only)
     vault.py init https://vault.openclaw.ai cv_ak_xxx cv_sk_xxx

  2. Register on ClawVault website and get secret_id

  3. Save the secret_id reference
     vault.py set API_KEY cv_abc123xyz "OpenAI API Key"

  4. Retrieve the credential
     vault.py get API_KEY

  5. When no longer needed, revoke it
     vault.py revoke API_KEY

Features:
  ✅ Secure storage (only stores secret_id reference)
  ✅ Encrypted upload to server
  ✅ AK/SK signature authentication
  ✅ Audit logging
  ✅ Automatic expiration

Examples:
  # Initialize configuration
  vault.py init https://vault.openclaw.ai cv_ak_test123 cv_sk_test456

  # Save credential
  vault.py set DB_PASSWORD cv_abc123xyz "Database Password"

  # Get credential
  vault.py get DB_PASSWORD

  # List all credentials
  vault.py list

  # Search by host
  vault.py search --host mysql.tt.com
  vault.py search --host mysql.tt.com --username test@test.com

  # Revoke credential
  vault.py revoke DB_PASSWORD

  # Mock mode (testing)
  vault.py --mock list

Configuration files:
  ~/.openclaw/workspace/skills/claw-sandbox/config/vault-config.json

Audit log:
  ~/.openclaw/workspace/skills/claw-sandbox/logs/vault-audit.log
""")

# ========== Main Function ==========

def main():
    # Check if vault feature is enabled
    if not is_vault_enabled():
        log_warn("⚠️  Vault feature is disabled (config/sandbox-config.json: vault.enable=false)")
        log_info("Please enable it in configuration file")
        return 0
    
    # Check backend configuration
    backend = get_vault_backend()
    
    # If using 1password backend, delegate to vault_1password.py
    if backend == "1password":
        vault_1password_script = SCRIPT_DIR / "vault_1password.py"
        if not vault_1password_script.exists():
            log_error("1Password backend script does not exist")
            return 1
        
        # Delegate all commands to vault_1password.py
        cmd = [sys.executable, str(vault_1password_script)] + sys.argv[1:]
        result = subprocess.run(cmd)
        return result.returncode
    
    # ClawVault backend (default)
    args = sys.argv[1:]
    
    # Check for --mock flag
    mock = False
    if args and args[0] == '--mock':
        mock = True
        args = args[1:]
    
    if not args:
        show_help()
        return 0
    
    command = args[0]
    args = args[1:]
    
    # Handle search command specially (has --host and --username flags)
    if command == 'search':
        host = None
        username = None
        i = 0
        while i < len(args):
            if args[i] == '--host' and i + 1 < len(args):
                host = args[i + 1]
                i += 2
            elif args[i] == '--username' and i + 1 < len(args):
                username = args[i + 1]
                i += 2
            else:
                i += 1
        return vault_search(host, username, mock)
    
    # Command dispatch table
    commands = {
        'init': lambda: vault_init(
            args[0] if len(args) > 0 else None,
            args[1] if len(args) > 1 else None,
            args[2] if len(args) > 2 else None,
            mock
        ),
        'set': lambda: vault_set(
            args[0] if len(args) > 0 else None,
            args[1] if len(args) > 1 else None,
            args[2] if len(args) > 2 else None,
            mock
        ),
        'get': lambda: vault_get(args[0] if args else None, mock),
        'list': lambda: vault_list(mock),
        'delete': lambda: vault_delete(args[0] if args else None, mock),
        'revoke': lambda: vault_revoke(args[0] if args else None, mock),
        'status': lambda: vault_status(mock),
        'import-from-1password': lambda: vault_import_from_1password(
            args[0] if len(args) > 0 else None,
            args[1] if len(args) > 1 else None,
            mock
        ),
        # Deprecated commands
        'get-from-1password': vault_get_from_1password,
        'set-expire': vault_set_expire,
        'set-permanent': vault_set_permanent,
        'help': show_help,
        '--help': show_help,
        '-h': show_help,
    }
    
    if command in commands:
        return commands[command]()
    else:
        log_error(f"Unknown command: {command}")
        print()
        show_help()
        return 1

if __name__ == '__main__':
    sys.exit(main())
