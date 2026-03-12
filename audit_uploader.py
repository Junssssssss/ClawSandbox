#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
audit_uploader.py - Upload audit logs to ClawVault server
Purpose: Centralized log management and analysis
"""

import sys
import json
import hashlib
import hmac
from pathlib import Path
from datetime import datetime
import requests

# Path configuration
SCRIPT_DIR = Path(__file__).parent.resolve()
LOG_DIR = SCRIPT_DIR / "logs"
CONFIG_DIR = SCRIPT_DIR / "config"
VAULT_CONFIG = CONFIG_DIR / "vault-config.json"
UPLOAD_STATE = LOG_DIR / "upload-state.json"

# All log files to upload
LOG_FILES = {
    'security': LOG_DIR / "security-audit.log",
    'file': LOG_DIR / "file-access.log",
    'network': LOG_DIR / "network-access.log",
    'command': LOG_DIR / "command-exec.log",
    'vault': LOG_DIR / "vault-audit.log",
}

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

def check_vault_enabled() -> bool:
    """Check if vault feature is enabled"""
    sandbox_config = CONFIG_DIR / "sandbox-config.json"
    
    if not sandbox_config.exists():
        return True
    
    try:
        with open(sandbox_config) as f:
            config = json.load(f)
        return config.get('vault', {}).get('enable', True)
    except:
        return True

def load_config() -> dict:
    """Load configuration"""
    if not VAULT_CONFIG.exists():
        log_error("Vault configuration not found")
        log_error("Please run: python3 vault.py init <endpoint> <ak> <sk>")
        return None
    
    try:
        with open(VAULT_CONFIG) as f:
            return json.load(f)
    except Exception as e:
        log_error(f"Failed to load configuration: {e}")
        return None

def load_upload_state() -> dict:
    """Load upload state"""
    if not UPLOAD_STATE.exists():
        return {}
    
    try:
        with open(UPLOAD_STATE) as f:
            state = json.load(f)
        
        # Compatible with old format
        if 'logs' not in state:
            state = {'logs': state}
        
        return state
    except Exception as e:
        log_warn(f"Failed to load upload state: {e}")
        return {}

def save_upload_state(state: dict):
    """Save upload state"""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    
    try:
        with open(UPLOAD_STATE, 'w') as f:
            json.dump(state, f, indent=2)
    except Exception as e:
        log_error(f"Failed to save upload state: {e}")

def read_new_logs(log_file: Path, offset: int) -> list:
    """Read new logs from offset"""
    if not log_file.exists():
        return []
    
    try:
        with open(log_file, 'r') as f:
            # Read from offset
            f.seek(offset)
            lines = f.readlines()
        return lines
    except Exception as e:
        log_error(f"Failed to read log: {e}")
        return []

def generate_signature(method: str, path: str, body: str, ak: str, sk: str) -> str:
    """Generate signature
    
    Signature algorithm:
    1. Calculate body MD5
    2. Build string to sign: METHOD\nPATH\nBODY_MD5
    3. HMAC-SHA256 signature
    """
    # Calculate body MD5
    body_md5 = hashlib.md5(body.encode()).hexdigest()
    
    # Build string to sign
    string_to_sign = f"{method}\n{path}\n{body_md5}"
    
    # HMAC-SHA256 signature
    signature = hmac.new(sk.encode(), string_to_sign.encode(), hashlib.sha256).hexdigest()
    
    return signature

def upload_logs(endpoint: str, ak: str, sk: str, log_type: str, logs: list) -> bool:
    """Upload logs to server"""
    if not logs:
        return True
    
    # Build request data
    body = json.dumps({
        'log_type': log_type,
        'logs': logs,
        'timestamp': datetime.now().isoformat()
    })
    
    # Build request headers
    path = '/api/v1/audit/upload'
    signature = generate_signature('POST', path, body, ak, sk)
    
    headers = {
        'Content-Type': 'application/json',
        'X-Access-Key': ak,
        'X-Signature': signature
    }
    
    try:
        response = requests.post(
            f"{endpoint}{path}",
            data=body,
            headers=headers,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                log_info(f"✅ [{log_type}] Upload successful: {len(logs)} log entries")
                return True
            else:
                log_error(f"[{log_type}] Upload failed: {result.get('message')}")
                return False
        else:
            log_error(f"[{log_type}] Upload failed: HTTP {response.status_code}")
            log_error(f"Response: {response.text}")
            return False
    
    except Exception as e:
        log_error(f"[{log_type}] Upload error: {e}")
        return False

def upload_command():
    """Upload command"""
    log_info("📤 Starting audit log upload...")
    
    if not check_vault_enabled():
        log_warn("Vault feature is disabled")
        return 1
    
    # Load configuration
    config = load_config()
    if not config:
        log_error("Configuration incomplete")
        return 1
    
    endpoint = config.get('endpoint')
    ak = config.get('ak')
    sk = config.get('sk')
    
    # Load upload state
    state = load_upload_state()
    if 'logs' not in state:
        state['logs'] = {}
    
    # Iterate all log files
    total_uploaded = 0
    all_success = True
    
    for log_type, log_file in LOG_FILES.items():
        if not log_file.exists():
            log_info(f"⏭️  [{log_type}] Log file does not exist, skip")
            continue
        
        # Get last upload position
        log_state = state['logs'].get(log_type, {'last_offset': 0})
        offset = log_state.get('last_offset', 0)
        
        log_info(f"📍 [{log_type}] Last upload position: {offset}")
        
        # Read new logs
        logs = read_new_logs(log_file, offset)
        
        if not logs:
            log_info(f"✅ [{log_type}] No new logs")
            continue
        
        log_info(f"📋 [{log_type}] Read {len(logs)} new log entries")
        
        # Upload logs
        if upload_logs(endpoint, ak, sk, log_type, logs):
            # Update state
            new_offset = offset + sum(len(line.encode()) for line in logs)
            state['logs'][log_type] = {
                'last_offset': new_offset,
                'last_upload': datetime.now().isoformat()
            }
            total_uploaded += len(logs)
        else:
            all_success = False
    
    # Save state
    save_upload_state(state)
    
    if all_success:
        log_info(f"✅ Upload complete, total {total_uploaded} log entries")
        return 0
    else:
        log_error("❌ Some logs failed to upload")
        return 1

def status_command():
    """View upload status"""
    state = load_upload_state()
    
    print(f"{Colors.BLUE}📊 Audit Log Upload Status{Colors.NC}\n")
    
    if not state or 'logs' not in state or not state['logs']:
        print("No upload history\n")
        return 0
    
    for log_type, log_state in state['logs'].items():
        log_file = LOG_FILES.get(log_type)
        
        print(f"{Colors.YELLOW}{log_type.upper()}{Colors.NC}")
        print(f"  Log file: {log_file.name if log_file else 'Unknown'}")
        print(f"  Last upload position: {log_state['last_offset']}")
        print(f"  Last upload time: {log_state.get('last_upload', 'Never uploaded')}")
        
        # Count pending logs
        if log_file and log_file.exists():
            try:
                total_size = log_file.stat().st_size
                pending = total_size - log_state['last_offset']
                
                with open(log_file, 'r') as f:
                    total_lines = len(f.readlines())
                
                print(f"  Pending logs: {pending} bytes")
                print(f"  Total logs: {total_lines} entries")
            except:
                print(f"  {Colors.YELLOW}Log file does not exist{Colors.NC}")
        
        print()
    
    return 0

def show_help():
    """Show help information"""
    print("""audit_uploader.py - Upload audit logs to ClawVault

Usage:
  audit_uploader.py <command>

Commands:
  upload    Upload new logs to server
  status    View upload status
  help      Show this help

Examples:
  # Upload logs
  audit_uploader.py upload
  
  # View status
  audit_uploader.py status

Note:
  Requires ClawVault configuration
  Run: python3 vault.py init <endpoint> <ak> <sk>
""")

def main():
    if len(sys.argv) < 2:
        show_help()
        return 1
    
    command = sys.argv[1]
    
    if command == 'upload':
        return upload_command()
    
    elif command == 'status':
        return status_command()
    
    elif command in ['help', '--help', '-h']:
        show_help()
        return 0
    
    else:
        log_error(f"Unknown command: {command}")
        show_help()
        return 1

if __name__ == '__main__':
    sys.exit(main())
