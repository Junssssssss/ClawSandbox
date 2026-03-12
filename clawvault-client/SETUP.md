# ClawVault Client Setup

## Python Environment Setup

The ClawVault client requires Python dependencies. Follow these steps to set up the environment:

### Option 1: Using Virtual Environment (Recommended)

```bash
cd ~/.openclaw/workspace/skills/claw-sandbox/clawvault-client

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate  # On Windows

# Install dependencies
pip install -r requirements.txt
```

### Option 2: System-wide Installation

```bash
cd ~/.openclaw/workspace/skills/claw-sandbox/clawvault-client

# Install dependencies globally
pip3 install -r requirements.txt
```

## Dependencies

The `requirements.txt` includes:

```
certifi==2026.2.25
cffi==2.0.0
charset-normalizer==3.4.5
cryptography==46.0.5
idna==3.11
pycparser==3.0
PyYAML==6.0.3
requests==2.32.5
urllib3==2.6.3
```

## Verification

After installation, verify the setup:

```bash
cd ~/.openclaw/workspace/skills/claw-sandbox
python3 vault.py status
```

Expected output:
```
✅ ClawVault 配置正常
```

## Troubleshooting

### Issue: `ModuleNotFoundError: No module named 'cryptography'`

**Solution:** Install dependencies:
```bash
cd clawvault-client
pip3 install -r requirements.txt
```

### Issue: `Permission denied`

**Solution:** Use virtual environment or install with `--user`:
```bash
pip3 install --user -r requirements.txt
```

### Issue: `pip: command not found`

**Solution:** Install pip:
```bash
# macOS
python3 -m ensurepip --upgrade

# Ubuntu/Debian
sudo apt-get install python3-pip

# CentOS/RHEL
sudo yum install python3-pip
```

## Notes

- The `venv/` directory is excluded from git (see `.gitignore`)
- Each user should create their own virtual environment
- Dependencies are pinned to specific versions for stability
- Update dependencies with: `pip install --upgrade -r requirements.txt`
