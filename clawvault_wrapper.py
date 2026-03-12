#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
clawvault_wrapper.py - ClawVault client wrapper
Purpose: Simplified interface to ClawVault client
"""

import sys
import subprocess
from pathlib import Path

# Path configuration
SCRIPT_DIR = Path(__file__).parent.resolve()
CLAWVAULT_CLIENT = SCRIPT_DIR / "clawvault-client" / "clawvault.py"
VENV_PYTHON = SCRIPT_DIR / "clawvault-client" / "venv" / "bin" / "python3"

def run_clawvault(args: list) -> int:
    """Run ClawVault client with arguments"""
    if not CLAWVAULT_CLIENT.exists():
        print(f"[ERROR] ClawVault client not found: {CLAWVAULT_CLIENT}")
        return 1
    
    # Determine Python executable
    python_cmd = str(VENV_PYTHON) if VENV_PYTHON.exists() else sys.executable
    
    # Build command
    cmd = [python_cmd, str(CLAWVAULT_CLIENT)] + args
    
    # Execute
    result = subprocess.run(cmd)
    return result.returncode

def main():
    """Main function - pass all arguments to ClawVault client"""
    if len(sys.argv) < 2:
        print("""clawvault_wrapper.py - ClawVault client wrapper

Usage:
  clawvault_wrapper.py <command> [options]

This is a simple wrapper that forwards all commands to the ClawVault client.

For help:
  clawvault_wrapper.py help

Examples:
  clawvault_wrapper.py init https://vault.openclaw.ai cv_ak_xxx cv_sk_xxx
  clawvault_wrapper.py set API_KEY cv_abc123
  clawvault_wrapper.py get API_KEY
  clawvault_wrapper.py list
""")
        return 1
    
    # Forward all arguments to ClawVault client
    return run_clawvault(sys.argv[1:])

if __name__ == '__main__':
    sys.exit(main())
