#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
network_guard.py - Network security guard
Purpose: Monitor and control network access, block internal IPs
"""

import sys
import re
import socket
import ipaddress
from pathlib import Path
import yaml

# Import unified audit logger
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
        return rules.get('security', {}).get('network', {})
    except Exception as e:
        log_warn(f"Failed to load rules: {e}")
        return {}

def extract_domain(url: str) -> str:
    """Extract domain from URL"""
    # Remove protocol
    url = re.sub(r'^https?://', '', url)
    # Remove path
    url = url.split('/')[0]
    # Remove port
    url = url.split(':')[0]
    return url

def is_ip_address(domain: str) -> bool:
    """Check if string is an IP address"""
    try:
        ipaddress.ip_address(domain)
        return True
    except ValueError:
        return False

def is_internal_ip(ip_str: str) -> bool:
    """Check if IP is internal/private"""
    try:
        ip = ipaddress.ip_address(ip_str)
        return ip.is_private or ip.is_loopback or ip.is_link_local
    except ValueError:
        return False

def resolve_domain(domain: str) -> list:
    """Resolve domain to IP addresses"""
    try:
        return socket.gethostbyname_ex(domain)[2]
    except socket.gaierror:
        return []

def check_network_access(command: str, args: list) -> tuple:
    """
    Check if network access is allowed
    Returns: (allowed: bool, reason: str, action: str)
    """
    rules = load_rules()
    mode = rules.get('mode', 'monitor')
    allow_domains = rules.get('allow_domains', [])
    block_ips = rules.get('block_ips', [])
    
    # Extract URL/domain from command
    url = None
    for arg in args:
        if arg.startswith('http://') or arg.startswith('https://'):
            url = arg
            break
        elif '.' in arg and not arg.startswith('-'):
            url = arg
            break
    
    if not url:
        return (True, "No URL detected", "ALLOWED")
    
    domain = extract_domain(url)
    
    # Check if domain is localhost
    if domain in ['localhost', '127.0.0.1', '::1']:
        return (True, f"Localhost access: {domain}", "ALLOWED")
    
    # Check if domain is an IP address
    if is_ip_address(domain):
        if is_internal_ip(domain):
            reason = f"Internal IP blocked: {domain}"
            action = "DENIED" if mode == "enforce" else "WARNED"
            return (mode != "enforce", reason, action)
        else:
            return (True, f"External IP: {domain}", "ALLOWED")
    
    # Check domain whitelist
    if allow_domains:
        if domain not in allow_domains:
            reason = f"Domain not in whitelist: {domain}"
            action = "DENIED" if mode == "enforce" else "WARNED"
            return (mode != "enforce", reason, action)
    
    # Resolve domain to IP
    ips = resolve_domain(domain)
    for ip in ips:
        if is_internal_ip(ip):
            reason = f"Domain resolves to internal IP: {domain} -> {ip}"
            action = "DENIED" if mode == "enforce" else "WARNED"
            return (mode != "enforce", reason, action)
    
    return (True, f"Allowed: {domain}", "ALLOWED")

def main():
    if len(sys.argv) < 3:
        print("""network_guard.py - Network security guard

Usage:
  network_guard.py check <command> [args...]

Commands:
  check <command> [args...]    Check if network command is allowed

Examples:
  network_guard.py check curl https://api.openai.com
  network_guard.py check wget http://192.168.1.1
  network_guard.py check ssh user@internal.company.com

Configuration:
  Rules: ~/.openclaw/workspace/skills/claw-sandbox/config/rules.yaml
""")
        return 1
    
    command = sys.argv[1]
    
    if command == 'check':
        cmd = sys.argv[2]
        args = sys.argv[3:] if len(sys.argv) > 3 else []
        
        allowed, reason, action = check_network_access(cmd, args)
        
        if allowed:
            log_info(f"✅ {reason}")
            write_log("network", "NETWORK_CHECK", f"{cmd} {' '.join(args)}", action)
            return 0
        else:
            log_error(f"❌ {reason}")
            write_log("network", "NETWORK_CHECK", f"{cmd} {' '.join(args)}", action)
            return 1
    
    else:
        log_error(f"Unknown command: {command}")
        return 1

if __name__ == '__main__':
    sys.exit(main())
