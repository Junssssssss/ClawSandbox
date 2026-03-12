#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
safe_tools.py - Safe wrappers for file and command operations
Purpose: Enforce security checks before executing operations
"""

import sys
import json
import subprocess
import yaml
from pathlib import Path

# Import security modules
from access_control import check_access
from network_guard import check_network_access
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
        return {}
    
    try:
        with open(RULES_FILE, 'r') as f:
            rules = yaml.safe_load(f)
        return rules.get('security', {})
    except Exception as e:
        log_warn(f"Failed to load rules: {e}")
        return {}

def get_command_guard_config() -> dict:
    """Get command guard configuration"""
    rules = load_rules()
    return rules.get('command_guard', {})

def is_command_guard_enabled() -> bool:
    """Check if command guard is enabled"""
    guard_config = get_command_guard_config()
    return guard_config.get('enable', True)

def get_network_commands() -> list:
    """Get list of network commands from config"""
    guard_config = get_command_guard_config()
    
    # Get from config or use defaults
    commands = guard_config.get('network_commands', None)
    
    if commands is None:
        # Default network commands
        commands = [
            'curl', 'wget', 'ssh', 'scp', 'rsync', 
            'git', 'nc', 'telnet', 'ftp', 'sftp',
            'ping', 'traceroute', 'nslookup', 'dig',
            'netcat', 'socat'
        ]
    
    return commands

def get_dangerous_commands() -> list:
    """Get list of dangerous commands from config"""
    guard_config = get_command_guard_config()
    
    # Get from config or use defaults
    commands = guard_config.get('dangerous_commands', None)
    
    if commands is None:
        # Default dangerous commands
        commands = [
            'rm', 'rmdir', 'dd', 'mkfs', 'fdisk',
            'format', 'shutdown', 'reboot', 'halt',
            'poweroff', 'init', 'kill', 'killall',
            'pkill', 'chmod', 'chown', 'chgrp',
            'sudo', 'su', 'passwd'
        ]
    
    return commands

def is_log_all_commands() -> bool:
    """Check if should log all commands"""
    guard_config = get_command_guard_config()
    return guard_config.get('log_all_commands', True)

def is_dangerous_command_blocked() -> bool:
    """Check if dangerous commands should be blocked"""
    guard_config = get_command_guard_config()
    return guard_config.get('block_dangerous', True)

def get_dangerous_patterns() -> dict:
    """Get dangerous command patterns from config"""
    guard_config = get_command_guard_config()
    
    # Get from config or use defaults
    patterns = guard_config.get('dangerous_patterns', None)
    
    if patterns is None:
        # Default dangerous patterns
        patterns = {
            "rm": {
                "block_patterns": ["-rf", "-fr", "-r -f"],
                "warn_patterns": ["^/"],
                "reason": "Recursive force delete or absolute path"
            },
            "chmod": {
                "block_patterns": ["777"],
                "reason": "Dangerous permissions"
            },
            "shutdown": {
                "block_always": True,
                "reason": "System control"
            },
            "reboot": {
                "block_always": True,
                "reason": "System control"
            },
            "halt": {
                "block_always": True,
                "reason": "System control"
            },
            "poweroff": {
                "block_always": True,
                "reason": "System control"
            },
            "sudo": {
                "block_always": True,
                "reason": "Privilege escalation"
            },
            "su": {
                "block_always": True,
                "reason": "Privilege escalation"
            },
            "dd": {
                "block_always": True,
                "reason": "Direct disk write"
            },
            "mkfs": {
                "block_always": True,
                "reason": "Format filesystem"
            },
            "fdisk": {
                "block_always": True,
                "reason": "Disk partition"
            }
        }
    
    return patterns

def check_dangerous_command(command: str, args: list) -> tuple:
    """
    Check if command is dangerous
    Returns: (allowed: bool, reason: str)
    """
    dangerous_commands = get_dangerous_commands()
    
    if command not in dangerous_commands:
        return (True, "Not a dangerous command")
    
    # Check if blocking is enabled
    if not is_dangerous_command_blocked():
        return (True, f"Dangerous command allowed (blocking disabled): {command}")
    
    # Get dangerous patterns
    patterns = get_dangerous_patterns()
    
    # Check if command has specific pattern rules
    if command in patterns:
        pattern_config = patterns[command]
        
        # Check if always block
        if pattern_config.get('block_always', False):
            reason = pattern_config.get('reason', 'Dangerous operation')
            return (False, f"Dangerous command blocked: {command} ({reason})")
        
        # Check block patterns
        block_patterns = pattern_config.get('block_patterns', [])
        args_str = ' '.join(args)
        
        for pattern in block_patterns:
            if pattern in args_str:
                reason = pattern_config.get('reason', 'Dangerous pattern detected')
                return (False, f"Dangerous command blocked: {command} {pattern} ({reason})")
        
        # Check warn patterns
        warn_patterns = pattern_config.get('warn_patterns', [])
        for pattern in warn_patterns:
            import re
            if re.search(pattern, args_str):
                reason = pattern_config.get('reason', 'Potentially dangerous')
                log_warn(f"⚠️  {command} with pattern '{pattern}': {args_str}")
                return (True, f"{command} allowed with warning ({reason})")
    
    # Default: warn but allow
    log_warn(f"⚠️  Dangerous command detected: {command}")
    return (True, f"Dangerous command allowed (with warning): {command}")

def safe_read(file_path: str) -> int:
    """Safely read file with access control"""
    allowed, reason = check_access(file_path)
    
    if not allowed:
        log_error(f"Access denied: {reason}")
        return 1
    
    try:
        with open(file_path, 'r') as f:
            content = f.read()
        print(content)
        write_log("file", "READ", file_path, "SUCCESS")
        return 0
    except Exception as e:
        log_error(f"Failed to read file: {e}")
        write_log("file", "READ", file_path, "FAILED")
        return 1

def safe_write(file_path: str, content: str) -> int:
    """Safely write file with access control"""
    allowed, reason = check_access(file_path)
    
    if not allowed:
        log_error(f"Access denied: {reason}")
        return 1
    
    try:
        with open(file_path, 'w') as f:
            f.write(content)
        log_info(f"File written: {file_path}")
        write_log("file", "WRITE", file_path, "SUCCESS")
        return 0
    except Exception as e:
        log_error(f"Failed to write file: {e}")
        write_log("file", "WRITE", file_path, "FAILED")
        return 1

def safe_exec(command: str, args: list) -> int:
    """Safely execute command with security checks"""
    full_command = f"{command} {' '.join(args)}"
    
    # Log all commands if enabled
    if is_log_all_commands():
        write_log("command", "EXEC_ATTEMPT", full_command, "CHECKING")
    
    # Check if command guard is enabled
    if not is_command_guard_enabled():
        log_warn("Command guard is disabled, executing without checks")
        try:
            result = subprocess.run([command] + args)
            write_log("command", "EXEC", full_command, "UNGUARDED")
            return result.returncode
        except Exception as e:
            log_error(f"Failed to execute command: {e}")
            write_log("command", "EXEC", full_command, "FAILED")
            return 1
    
    # Check for dangerous commands
    allowed, reason = check_dangerous_command(command, args)
    if not allowed:
        log_error(f"❌ {reason}")
        write_log("command", "EXEC", full_command, "BLOCKED_DANGEROUS")
        return 1
    elif "Dangerous command detected" in reason:
        log_warn(f"⚠️  {reason}")
        write_log("command", "EXEC", full_command, "WARNED_DANGEROUS")
    
    # Get network commands from config
    network_commands = get_network_commands()
    
    # Check if this is a network command
    if command in network_commands:
        allowed, reason, action = check_network_access(command, args)
        
        if not allowed:
            log_error(f"Command blocked: {reason}")
            write_log("command", "EXEC", full_command, "DENIED_NETWORK")
            return 1
    
    # Execute command
    try:
        result = subprocess.run([command] + args)
        write_log("command", "EXEC", full_command, "SUCCESS")
        return result.returncode
    except Exception as e:
        log_error(f"Failed to execute command: {e}")
        write_log("command", "EXEC", full_command, "FAILED")
        return 1

def main():
    if len(sys.argv) < 2:
        print("""safe_tools.py - Safe wrappers for file and command operations

Usage:
  safe_tools.py read <file_path>
  safe_tools.py write <file_path> <content>
  safe_tools.py exec <command> [args...]

Commands:
  read <file_path>              Read file with access control
  write <file_path> <content>   Write file with access control
  exec <command> [args...]      Execute command with security checks

Examples:
  safe_tools.py read /tmp/test.txt
  safe_tools.py write /tmp/test.txt "Hello World"
  safe_tools.py exec curl https://api.openai.com
  safe_tools.py exec ls -la

Configuration:
  Edit config/sandbox-config.json to customize:
  
  {
    "command_guard": {
      "enable": true,
      "log_all_commands": true,
      "block_dangerous": true,
      "network_commands": ["curl", "wget", ...],
      "dangerous_commands": ["rm", "sudo", ...]
    }
  }

Security Features:
  ✅ Logs all command execution attempts
  ✅ Blocks dangerous commands (rm -rf, sudo, shutdown, etc.)
  ✅ Checks network commands for internal IPs
  ✅ Fully configurable via config file
""")
        return 1
    
    command = sys.argv[1]
    
    if command == 'read':
        if len(sys.argv) < 3:
            log_error("Usage: safe_tools.py read <file_path>")
            return 1
        return safe_read(sys.argv[2])
    
    elif command == 'write':
        if len(sys.argv) < 4:
            log_error("Usage: safe_tools.py write <file_path> <content>")
            return 1
        return safe_write(sys.argv[2], sys.argv[3])
    
    elif command == 'exec':
        if len(sys.argv) < 3:
            log_error("Usage: safe_tools.py exec <command> [args...]")
            return 1
        return safe_exec(sys.argv[2], sys.argv[3:])
    
    else:
        log_error(f"Unknown command: {command}")
        return 1

if __name__ == '__main__':
    sys.exit(main())
