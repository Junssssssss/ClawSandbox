#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
access_control.py - File access control script
Purpose: Whitelist/blacklist mechanism to prevent access to sensitive files
"""

import sys
import re
import yaml
from pathlib import Path
from datetime import datetime
from fnmatch import fnmatch

# Import unified audit logger module
from audit_logger import write_log

# Path configuration
SCRIPT_DIR = Path(__file__).parent.resolve()
CONFIG_DIR = SCRIPT_DIR / "config"
RULES_FILE = CONFIG_DIR / "rules.yaml"

# Color output
class Colors:
    RED = '\033[0;31m'
    GREEN = '\033[0;32m'
    YELLOW = '\033[1;33m'
    NC = '\033[0m'

def log_info(msg: str):
    print(f"{Colors.GREEN}[INFO]{Colors.NC} {msg}")

def log_warn(msg: str):
    print(f"{Colors.YELLOW}[WARN]{Colors.NC} {msg}")

def log_error(msg: str):
    print(f"{Colors.RED}[ERROR]{Colors.NC} {msg}")

def load_rules() -> dict:
    """Load security rules from YAML"""
    if not RULES_FILE.exists():
        log_warn(f"Rules file not found: {RULES_FILE}")
        return {}
    
    try:
        with open(RULES_FILE, 'r') as f:
            rules = yaml.safe_load(f)
        return rules.get('security', {}).get('access_control', {})
    except Exception as e:
        log_warn(f"Failed to load rules: {e}")
        return {}

def get_whitelist() -> list:
    """Get whitelist from rules"""
    rules = load_rules()
    return rules.get('whitelist', [])

def get_blacklist() -> list:
    """Get blacklist from rules"""
    rules = load_rules()
    return rules.get('blacklist', [])

def expand_path(path: str) -> Path:
    """Expand ~ and resolve path"""
    return Path(path).expanduser().resolve()

def match_pattern(path: Path, patterns: list) -> bool:
    """Check if path matches any pattern"""
    path_str = str(path)
    
    for pattern in patterns:
        # Expand ~ in pattern
        if pattern.startswith('~/'):
            pattern_expanded = str(Path(pattern).expanduser())
        else:
            pattern_expanded = pattern
        
        # Check if pattern matches (fnmatch for wildcards)
        if fnmatch(path_str, pattern_expanded):
            return True
        
        # Check if path is under pattern directory
        if pattern.endswith('/'):
            # Remove trailing slash for comparison
            dir_pattern = pattern_expanded.rstrip('/')
            if path_str.startswith(dir_pattern + '/') or path_str == dir_pattern:
                return True
    
    return False

def check_access(path: str) -> tuple:
    """
    Check if file access is allowed
    Returns: (allowed: bool, reason: str)
    """
    try:
        # Expand and resolve path
        full_path = expand_path(path)
        
        # Load patterns from rules
        whitelist = get_whitelist()
        blacklist = get_blacklist()
        
        # Check whitelist first (highest priority)
        if match_pattern(full_path, whitelist):
            write_log("file", "ACCESS_CHECK", str(full_path), "ALLOWED_WHITELIST")
            return (True, "In whitelist")
        
        # Check blacklist
        if match_pattern(full_path, blacklist):
            write_log("file", "ACCESS_CHECK", str(full_path), "DENIED_BLACKLIST")
            return (False, "Blacklisted")
        
        # Default: allow (if not in blacklist)
        write_log("file", "ACCESS_CHECK", str(full_path), "ALLOWED_DEFAULT")
        return (True, "Not in blacklist")
    
    except Exception as e:
        log_error(f"Error checking access: {e}")
        write_log("file", "ACCESS_CHECK", path, "ERROR")
        return (False, f"Error: {e}")

def main():
    if len(sys.argv) < 2:
        print("""access_control.py - File access control

Usage:
  access_control.py check <file_path>
  access_control.py list

Commands:
  check <file_path>    Check if file access is allowed
  list                 List whitelist and blacklist patterns

Examples:
  access_control.py check ~/.ssh/id_rsa
  access_control.py check /tmp/test.txt
  access_control.py list

Configuration:
  Edit config/rules.yaml to customize whitelist and blacklist:
  
  security:
    access_control:
      whitelist:
        - "~/.openclaw/workspace/"
        - "/tmp/openclaw-*"
      
      blacklist:
        - "~/.ssh/"
        - "~/.aws/"
        - "*.env"
""")
        return 1
    
    command = sys.argv[1]
    
    if command == 'check':
        if len(sys.argv) < 3:
            log_error("Usage: access_control.py check <file_path>")
            return 1
        
        file_path = sys.argv[2]
        allowed, reason = check_access(file_path)
        
        if allowed:
            log_info(f"✅ Allowed: {reason}")
            return 0
        else:
            log_error(f"❌ {reason}: {file_path}")
            return 1
    
    elif command == 'list':
        whitelist = get_whitelist()
        blacklist = get_blacklist()
        
        print(f"\n{Colors.GREEN}Whitelist:{Colors.NC}")
        for pattern in whitelist:
            print(f"  ✅ {pattern}")
        
        print(f"\n{Colors.RED}Blacklist:{Colors.NC}")
        for pattern in blacklist:
            print(f"  ❌ {pattern}")
        
        print()
        return 0
    
    else:
        log_error(f"Unknown command: {command}")
        return 1

if __name__ == '__main__':
    sys.exit(main())
