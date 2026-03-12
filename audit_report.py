#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
audit_report.py - Security audit report generation tool
Purpose: Analyze audit logs, generate security reports, detect anomalies
"""

import sys
import re
from pathlib import Path
from datetime import datetime, timedelta
from collections import Counter

# Path configuration
SCRIPT_DIR = Path(__file__).parent.resolve()
LOG_DIR = SCRIPT_DIR / "logs"
AUDIT_LOG = LOG_DIR / "security-audit.log"
REPORT_DIR = SCRIPT_DIR / "reports"

# Color output
class Colors:
    RED = '\033[0;31m'
    GREEN = '\033[0;32m'
    YELLOW = '\033[1;33m'
    BLUE = '\033[0;34m'
    CYAN = '\033[0;36m'
    MAGENTA = '\033[0;35m'
    NC = '\033[0m'

def log_info(msg: str):
    print(f"{Colors.GREEN}[INFO]{Colors.NC} {msg}")

def log_warn(msg: str):
    print(f"{Colors.YELLOW}[WARN]{Colors.NC} {msg}")

def log_error(msg: str):
    print(f"{Colors.RED}[ERROR]{Colors.NC} {msg}")

def init_report():
    """Initialize report directory"""
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.chmod(0o700)

def check_log() -> bool:
    """Check if log exists"""
    if not AUDIT_LOG.exists():
        log_error(f"Audit log does not exist: {AUDIT_LOG}")
        return False
    return True

def parse_log_line(line: str) -> dict:
    """Parse log line"""
    match = re.match(r'\[([^\]]+)\] ([^|]+) \| ([^|]+) \| ([^|]+)', line)
    if match:
        return {
            'timestamp': match.group(1).strip(),
            'action': match.group(2).strip(),
            'target': match.group(3).strip(),
            'result': match.group(4).strip()
        }
    return None

def generate_text_report(output: str = None):
    """Generate text report"""
    if not check_log():
        return 1
    
    if not output:
        output = REPORT_DIR / f"security-report-{datetime.now().strftime('%Y%m%d-%H%M%S')}.txt"
    
    init_report()
    log_info(f"Generating security report: {output}")
    
    with open(AUDIT_LOG, 'r') as f:
        lines = f.readlines()
    
    total = len(lines)
    denied = sum(1 for line in lines if 'DENIED' in line)
    allowed = sum(1 for line in lines if 'ALLOWED' in line)
    warned = sum(1 for line in lines if 'WARN' in line)
    failed = sum(1 for line in lines if 'FAILED' in line)
    
    # Count operation types
    actions = Counter()
    denied_targets = Counter()
    
    for line in lines:
        parsed = parse_log_line(line)
        if parsed:
            actions[parsed['action']] += 1
            if 'DENIED' in parsed['result']:
                denied_targets[parsed['target']] += 1
    
    # Generate report
    with open(output, 'w') as f:
        f.write("=" * 60 + "\n")
        f.write("       Security Audit Report\n")
        f.write("=" * 60 + "\n\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("Report Period: All History\n\n")
        
        f.write("=" * 60 + "\n")
        f.write("1. Basic Statistics\n")
        f.write("=" * 60 + "\n\n")
        f.write(f"Total Records: {total}\n")
        f.write(f"Denied Operations: {denied}\n")
        f.write(f"Allowed Operations: {allowed}\n")
        f.write(f"Warning Operations: {warned}\n")
        f.write(f"Failed Operations: {failed}\n\n")
        
        f.write("=" * 60 + "\n")
        f.write("2. Operation Type Statistics (Top 10)\n")
        f.write("=" * 60 + "\n\n")
        for action, count in actions.most_common(10):
            f.write(f"{count:6d}  {action}\n")
        f.write("\n")
        
        f.write("=" * 60 + "\n")
        f.write("3. Denied Resources (Top 20)\n")
        f.write("=" * 60 + "\n\n")
        for target, count in denied_targets.most_common(20):
            f.write(f"{count:6d}  {target}\n")
        f.write("\n")
    
    log_info(f"Report generated: {output}")
    return 0

def generate_daily_report():
    """Generate daily report"""
    if not check_log():
        return 1
    
    today = datetime.now().date()
    output = REPORT_DIR / f"daily-report-{today.strftime('%Y%m%d')}.txt"
    
    init_report()
    log_info(f"Generating daily report: {output}")
    
    with open(AUDIT_LOG, 'r') as f:
        lines = f.readlines()
    
    # Filter today's logs
    today_lines = []
    for line in lines:
        parsed = parse_log_line(line)
        if parsed:
            try:
                log_date = datetime.strptime(parsed['timestamp'], '%Y-%m-%d %H:%M:%S').date()
                if log_date == today:
                    today_lines.append(line)
            except:
                pass
    
    if not today_lines:
        log_warn("No audit records today")
        return 0
    
    total = len(today_lines)
    denied = sum(1 for line in today_lines if 'DENIED' in line)
    allowed = sum(1 for line in today_lines if 'ALLOWED' in line)
    
    with open(output, 'w') as f:
        f.write("=" * 60 + "\n")
        f.write(f"       Daily Security Report - {today}\n")
        f.write("=" * 60 + "\n\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        f.write("=" * 60 + "\n")
        f.write("Today's Statistics\n")
        f.write("=" * 60 + "\n\n")
        f.write(f"Total Records: {total}\n")
        f.write(f"Denied Operations: {denied}\n")
        f.write(f"Allowed Operations: {allowed}\n\n")
        
        f.write("=" * 60 + "\n")
        f.write("Today's Detailed Records\n")
        f.write("=" * 60 + "\n\n")
        for line in today_lines:
            f.write(line)
    
    log_info(f"Daily report generated: {output}")
    return 0

def detect_anomalies():
    """Detect anomalies"""
    if not check_log():
        return 1
    
    print(f"{Colors.BLUE}=== Anomaly Detection ==={Colors.NC}\n")
    
    with open(AUDIT_LOG, 'r') as f:
        lines = f.readlines()
    
    # Detect frequently denied resources
    denied_targets = Counter()
    for line in lines:
        if 'DENIED' in line:
            parsed = parse_log_line(line)
            if parsed:
                denied_targets[parsed['target']] += 1
    
    print(f"{Colors.YELLOW}1. Frequently Denied Resources (>5 times):{Colors.NC}")
    found = False
    for target, count in denied_targets.most_common():
        if count > 5:
            print(f"  {Colors.RED}⚠️  {target}: {count} times{Colors.NC}")
            found = True
    if not found:
        print(f"  {Colors.GREEN}✅ No anomalies{Colors.NC}")
    print()
    
    # Detect recent failures
    recent_failures = []
    for line in reversed(lines[-100:]):
        if any(kw in line for kw in ['DENIED', 'FAILED', 'ERROR']):
            recent_failures.append(line.strip())
    
    print(f"{Colors.YELLOW}2. Recent Failed Operations (max 10 entries):{Colors.NC}")
    if recent_failures:
        for failure in recent_failures[:10]:
            print(f"  {Colors.RED}{failure}{Colors.NC}")
    else:
        print(f"  {Colors.GREEN}✅ No failed operations{Colors.NC}")
    print()
    
    return 0

def show_help():
    """Show help information"""
    print("""audit_report.py - Security audit report tool

Usage:
  audit_report.py <command> [options]

Commands:
  text [output]             Generate text report
  daily                     Generate daily report
  anomalies                 Detect anomalies
  help                      Show this help

Examples:
  # Generate text report
  audit_report.py text

  # Generate daily report
  audit_report.py daily

  # Detect anomalies
  audit_report.py anomalies

Report directory:
  ~/.openclaw/workspace/skills/claw-sandbox/reports/
""")

def main():
    if len(sys.argv) < 2:
        show_help()
        return 1
    
    command = sys.argv[1]
    
    if command == 'text':
        output = sys.argv[2] if len(sys.argv) > 2 else None
        return generate_text_report(output)
    
    elif command == 'daily':
        return generate_daily_report()
    
    elif command == 'anomalies':
        return detect_anomalies()
    
    elif command in ['help', '--help', '-h']:
        show_help()
        return 0
    
    else:
        log_error(f"Unknown command: {command}")
        show_help()
        return 1

if __name__ == '__main__':
    sys.exit(main())
