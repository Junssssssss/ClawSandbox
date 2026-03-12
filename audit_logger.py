#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
audit_logger.py - Unified audit logging module
Purpose: Centralized logging for all security events
"""

from pathlib import Path
from datetime import datetime

# Path configuration
SCRIPT_DIR = Path(__file__).parent.resolve()
LOG_DIR = SCRIPT_DIR / "logs"

# Log files
SECURITY_LOG = LOG_DIR / "security-audit.log"
FILE_LOG = LOG_DIR / "file-access.log"
NETWORK_LOG = LOG_DIR / "network-access.log"
COMMAND_LOG = LOG_DIR / "command-exec.log"
VAULT_LOG = LOG_DIR / "vault-audit.log"

# Log file mapping
LOG_FILES = {
    'security': SECURITY_LOG,
    'file': FILE_LOG,
    'network': NETWORK_LOG,
    'command': COMMAND_LOG,
    'vault': VAULT_LOG,
}

def write_log(log_type: str, action: str, target: str, result: str):
    """
    Write audit log entry
    
    Args:
        log_type: Type of log (security/file/network/command/vault)
        action: Action performed
        target: Target resource
        result: Result (SUCCESS/FAILED/DENIED/ALLOWED/WARNED)
    """
    # Ensure log directory exists
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    
    # Get log file
    log_file = LOG_FILES.get(log_type, SECURITY_LOG)
    
    # Format log entry
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    log_entry = f"[{timestamp}] {action} | {target} | {result}\n"
    
    # Write to log file
    try:
        with open(log_file, 'a') as f:
            f.write(log_entry)
        
        # Also write to main security log
        if log_type != 'security':
            with open(SECURITY_LOG, 'a') as f:
                f.write(log_entry)
    
    except Exception as e:
        print(f"[ERROR] Failed to write log: {e}")

def read_log(log_type: str = 'security', lines: int = 100) -> list:
    """
    Read log entries
    
    Args:
        log_type: Type of log to read
        lines: Number of lines to read (from end)
    
    Returns:
        List of log entries
    """
    log_file = LOG_FILES.get(log_type, SECURITY_LOG)
    
    if not log_file.exists():
        return []
    
    try:
        with open(log_file, 'r') as f:
            all_lines = f.readlines()
        return all_lines[-lines:]
    except Exception as e:
        print(f"[ERROR] Failed to read log: {e}")
        return []

def clear_log(log_type: str = 'security'):
    """Clear log file"""
    log_file = LOG_FILES.get(log_type, SECURITY_LOG)
    
    try:
        if log_file.exists():
            log_file.unlink()
        print(f"[INFO] Log cleared: {log_file}")
    except Exception as e:
        print(f"[ERROR] Failed to clear log: {e}")

if __name__ == '__main__':
    import sys
    
    if len(sys.argv) < 2:
        print("""audit_logger.py - Unified audit logging module

Usage:
  audit_logger.py write <log_type> <action> <target> <result>
  audit_logger.py read <log_type> [lines]
  audit_logger.py clear <log_type>

Log Types:
  security    Main security audit log
  file        File access log
  network     Network access log
  command     Command execution log
  vault       Vault operations log

Examples:
  audit_logger.py write file READ /tmp/test.txt SUCCESS
  audit_logger.py read security 50
  audit_logger.py clear file
""")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == 'write':
        if len(sys.argv) < 6:
            print("[ERROR] Usage: audit_logger.py write <log_type> <action> <target> <result>")
            sys.exit(1)
        write_log(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
    
    elif command == 'read':
        log_type = sys.argv[2] if len(sys.argv) > 2 else 'security'
        lines = int(sys.argv[3]) if len(sys.argv) > 3 else 100
        entries = read_log(log_type, lines)
        for entry in entries:
            print(entry, end='')
    
    elif command == 'clear':
        log_type = sys.argv[2] if len(sys.argv) > 2 else 'security'
        clear_log(log_type)
    
    else:
        print(f"[ERROR] Unknown command: {command}")
        sys.exit(1)
