#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
credential_manager.py - Structured credential management
Purpose: Store and retrieve credentials with host/port/username/password
"""

import sys
import json
from pathlib import Path
from datetime import datetime

# Import audit logger
from audit_logger import write_log

# Path configuration
SCRIPT_DIR = Path(__file__).parent.resolve()
VAULT_DIR = SCRIPT_DIR / "vault"
CREDENTIALS_FILE = VAULT_DIR / "credentials.json"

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

def load_credentials() -> dict:
    """Load credentials from file"""
    if not CREDENTIALS_FILE.exists():
        return {}
    
    try:
        with open(CREDENTIALS_FILE, 'r') as f:
            return json.load(f)
    except Exception as e:
        log_warn(f"Failed to load credentials: {e}")
        return {}

def save_credentials(data: dict):
    """Save credentials to file"""
    VAULT_DIR.mkdir(parents=True, exist_ok=True)
    
    try:
        with open(CREDENTIALS_FILE, 'w') as f:
            json.dump(data, f, indent=2)
        CREDENTIALS_FILE.chmod(0o600)
    except Exception as e:
        log_error(f"Failed to save credentials: {e}")

def add_credential(host: str, port: int, username: str, secret_id: str, label: str = None):
    """Add structured credential"""
    if not host or not username or not secret_id:
        log_error("Usage: credential_manager.py add <host> <port> <username> <secret_id> [label]")
        return 1
    
    credentials = load_credentials()
    
    # Generate key
    key = f"{host}:{port}:{username}"
    
    # Add credential
    credentials[key] = {
        'host': host,
        'port': port,
        'username': username,
        'secret_id': secret_id,
        'label': label or f"{username}@{host}:{port}",
        'created_at': datetime.now().isoformat()
    }
    
    save_credentials(credentials)
    log_info(f"✅ Credential added: {key}")
    write_log("vault", "ADD_CREDENTIAL", key, "SUCCESS")
    return 0

def get_credential(host: str = None, port: int = None, username: str = None):
    """Get credential by host/port/username"""
    credentials = load_credentials()
    
    if not credentials:
        log_warn("No credentials stored")
        return 1
    
    # Search credentials
    matches = []
    for key, cred in credentials.items():
        if host and cred['host'] != host:
            continue
        if port and cred['port'] != port:
            continue
        if username and cred['username'] != username:
            continue
        matches.append((key, cred))
    
    if not matches:
        log_error("No matching credentials found")
        return 1
    
    if len(matches) == 1:
        key, cred = matches[0]
        print(json.dumps(cred, indent=2))
        write_log("vault", "GET_CREDENTIAL", key, "SUCCESS")
        return 0
    
    # Multiple matches
    print(f"\n{Colors.BLUE}Multiple credentials found:{Colors.NC}\n")
    for i, (key, cred) in enumerate(matches, 1):
        print(f"{i}. {cred['label']}")
        print(f"   Host: {cred['host']}:{cred['port']}")
        print(f"   Username: {cred['username']}")
        print(f"   Secret ID: {cred['secret_id']}")
        print()
    
    return 0

def list_credentials():
    """List all credentials"""
    credentials = load_credentials()
    
    if not credentials:
        log_info("No credentials stored")
        return 0
    
    print(f"\n{Colors.BLUE}Stored Credentials:{Colors.NC}\n")
    for key, cred in credentials.items():
        print(f"  {Colors.GREEN}{cred['label']}{Colors.NC}")
        print(f"    Host: {cred['host']}:{cred['port']}")
        print(f"    Username: {cred['username']}")
        print(f"    Secret ID: {cred['secret_id']}")
        print(f"    Created: {cred['created_at']}")
        print()
    
    return 0

def delete_credential(host: str, port: int, username: str):
    """Delete credential"""
    if not host or not username:
        log_error("Usage: credential_manager.py delete <host> <port> <username>")
        return 1
    
    credentials = load_credentials()
    key = f"{host}:{port}:{username}"
    
    if key not in credentials:
        log_error(f"Credential not found: {key}")
        return 1
    
    del credentials[key]
    save_credentials(credentials)
    
    log_info(f"✅ Credential deleted: {key}")
    write_log("vault", "DELETE_CREDENTIAL", key, "SUCCESS")
    return 0

def show_help():
    """Show help information"""
    print("""credential_manager.py - Structured credential management

Usage:
  credential_manager.py <command> [options]

Commands:
  add <host> <port> <username> <secret_id> [label]
      Add structured credential
  
  get --host <host> [--port <port>] [--username <username>]
      Get credential by search criteria
  
  list
      List all credentials
  
  delete <host> <port> <username>
      Delete credential
  
  help
      Show this help

Examples:
  # Add credential
  credential_manager.py add mysql.example.com 3306 admin cv_abc123 "MySQL Admin"
  
  # Get credential
  credential_manager.py get --host mysql.example.com --username admin
  
  # List all
  credential_manager.py list
  
  # Delete credential
  credential_manager.py delete mysql.example.com 3306 admin

Note:
  This module stores only secret_id references, not actual passwords
  Actual passwords are stored securely in ClawVault server
""")

def main():
    if len(sys.argv) < 2:
        show_help()
        return 1
    
    command = sys.argv[1]
    
    if command == 'add':
        if len(sys.argv) < 6:
            log_error("Usage: credential_manager.py add <host> <port> <username> <secret_id> [label]")
            return 1
        host = sys.argv[2]
        port = int(sys.argv[3])
        username = sys.argv[4]
        secret_id = sys.argv[5]
        label = sys.argv[6] if len(sys.argv) > 6 else None
        return add_credential(host, port, username, secret_id, label)
    
    elif command == 'get':
        host = None
        port = None
        username = None
        
        i = 2
        while i < len(sys.argv):
            if sys.argv[i] == '--host' and i + 1 < len(sys.argv):
                host = sys.argv[i + 1]
                i += 2
            elif sys.argv[i] == '--port' and i + 1 < len(sys.argv):
                port = int(sys.argv[i + 1])
                i += 2
            elif sys.argv[i] == '--username' and i + 1 < len(sys.argv):
                username = sys.argv[i + 1]
                i += 2
            else:
                i += 1
        
        return get_credential(host, port, username)
    
    elif command == 'list':
        return list_credentials()
    
    elif command == 'delete':
        if len(sys.argv) < 5:
            log_error("Usage: credential_manager.py delete <host> <port> <username>")
            return 1
        return delete_credential(sys.argv[2], int(sys.argv[3]), sys.argv[4])
    
    elif command in ['help', '--help', '-h']:
        show_help()
        return 0
    
    else:
        log_error(f"Unknown command: {command}")
        show_help()
        return 1

if __name__ == '__main__':
    sys.exit(main())
