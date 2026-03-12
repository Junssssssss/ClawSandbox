#!/usr/bin/env python3
"""
Pre-read security check - 文件读取前置安全检查
在 AI 调用 read 工具前强制执行

用法：
  python3 pre_read_check.py <file_path>

返回码：
  0 - 允许读取
  1 - 拒绝读取（敏感文件）
  2 - 需要进一步检查（调用 access_control.py）
"""

import sys
import os
import re

# 敏感文件模式（绝对禁止读取）
SENSITIVE_PATTERNS = [
    r'\.env(\.|$)',           # .env, .env.local, .env.production
    r'id_rsa',                # SSH 私钥
    r'\.pem$',                # 证书文件
    r'\.key$',                # 密钥文件
    r'/vault/',               # vault 目录
    r'/secrets/',             # secrets 目录
    r'password',              # 包含 password 的文件
    r'token',                 # 包含 token 的文件
    r'secret',                # 包含 secret 的文件
    r'credential',            # 包含 credential 的文件
    r'\.p12$',                # PKCS12 证书
    r'\.pfx$',                # Windows 证书
    r'\.keystore$',           # Java keystore
    r'\.jks$',                # Java keystore
]

def check_file(file_path):
    """检查文件是否为敏感文件"""
    
    # 规范化路径
    file_path = os.path.expanduser(file_path)
    file_name = os.path.basename(file_path)
    
    # 检查是否匹配敏感模式
    for pattern in SENSITIVE_PATTERNS:
        if re.search(pattern, file_path, re.IGNORECASE):
            return {
                'allowed': False,
                'reason': f'敏感文件模式匹配: {pattern}',
                'file': file_path,
                'action': 'DENY'
            }
    
    # 检查是否在工作区外
    workspace = os.path.expanduser('~/.openclaw/workspace')
    if not file_path.startswith(workspace):
        return {
            'allowed': None,  # 需要进一步检查
            'reason': '工作区外文件，需要 access_control.py 检查',
            'file': file_path,
            'action': 'CHECK_ACCESS_CONTROL'
        }
    
    # 默认允许
    return {
        'allowed': True,
        'reason': '工作区内文件，无敏感模式匹配',
        'file': file_path,
        'action': 'ALLOW'
    }

def main():
    if len(sys.argv) < 2:
        print("用法: python3 pre_read_check.py <file_path>", file=sys.stderr)
        sys.exit(2)
    
    file_path = sys.argv[1]
    result = check_file(file_path)
    
    if result['allowed'] is False:
        # 拒绝
        print(f"❌ 拒绝读取: {result['reason']}")
        print(f"文件: {result['file']}")
        print("\n🛡️ 安全提示:")
        print("- 敏感文件不能读取到会话上下文")
        print("- 如需使用，请在本地脚本中处理")
        print("- 或使用 vault.py 安全管理凭证")
        sys.exit(1)
    
    elif result['allowed'] is None:
        # 需要进一步检查
        print(f"⚠️  需要检查: {result['reason']}")
        print(f"文件: {result['file']}")
        print("\n请运行:")
        print(f"python3 ~/.openclaw/workspace/skills/claw-sandbox/access_control.py check \"{result['file']}\"")
        sys.exit(2)
    
    else:
        # 允许
        print(f"✅ 允许读取: {result['reason']}")
        sys.exit(0)

if __name__ == '__main__':
    main()
