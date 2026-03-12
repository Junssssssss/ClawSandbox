#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ClawVault Client - Main Program
密钥托管服务客户端
"""

import sys
import json
import argparse
from datetime import datetime
from typing import Optional

from config import Config
from api_client import APIClient, MockAPIClient
from crypto import Crypto


class ClawVault:
    """ClawVault 客户端主类"""
    
    def __init__(self, use_mock: bool = False):
        """
        Initialize客户端
        
        Args:
            use_mock: 是否使用 Mock API（用于测试）
        """
        self.config = Config()
        self.use_mock = use_mock
        self.client: Optional[APIClient] = None
        
        if self.config.is_configured():
            if use_mock:
                self.client = MockAPIClient()
            else:
                self.client = APIClient(
                    endpoint=self.config.endpoint,
                    ak=self.config.ak,
                    sk=self.config.sk
                )
    
    def _log_audit(self, action: str, key: str, status: str, details: str = "") -> None:
        """Write audit log"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_entry = f"[{timestamp}] {action} | {key} | {status}"
        if details:
            log_entry += f" | {details}"
        
        with open(self.config.AUDIT_LOG, 'a') as f:
            f.write(log_entry + '\n')
    
    def init(self, endpoint: str, ak: str, sk: str) -> None:
        """
        Initialize配置
        
        Args:
            endpoint: API 端点
            ak: Access Key
            sk: Secret Key
        """
        self.config.endpoint = endpoint
        self.config.ak = ak
        self.config.sk = sk
        self.config.save()
        
        print(f"✅ 配置已保存")
        print(f"   端点: {endpoint}")
        print(f"   AK: {ak}")
        self._log_audit("INIT", "config", "SUCCESS", f"endpoint={endpoint}")
    
    def set(self, key: str, secret_id: str, label: Optional[str] = None, metadata: Optional[dict] = None) -> None:
        """
        保存密钥 ID
        
        Args:
            key: 密钥名称（如 API_KEY）
            secret_id: 密钥 ID（如 cv_abc123xyz）
            label: 标签
            metadata: 元数据
        """
        secrets = self.config.get_secrets()
        
        secrets[key] = {
            'secret_id': secret_id,
            'label': label or key,
            'created_at': Crypto.get_timestamp(),
            'metadata': metadata or {}
        }
        
        self.config.save_secrets(secrets)
        print(f"✅ 密钥已保存: {key}")
        print(f"   Secret ID: {secret_id}")
        self._log_audit("SET", key, "SUCCESS", f"secret_id={secret_id}")
    
    def get(self, key: str, silent: bool = False) -> Optional[str]:
        """
        获取密钥明文（调用 API 解密）
        
        Args:
            key: 密钥名称
            silent: 静默模式（不输出到终端，仅返回）
        
        Returns:
            明文密码，Failed返回 None
        """
        if not self.client:
            print("❌ 未配置 AK/SK，请先运行: clawvault init")
            return None
        
        secrets = self.config.get_secrets()
        if key not in secrets:
            print(f"❌ 密钥does not exist: {key}")
            return None
        
        secret_id = secrets[key]['secret_id']
        
        try:
            plaintext = self.client.decrypt(secret_id)
            
            if not silent:
                print(plaintext)
            
            self._log_audit("GET", key, "SUCCESS", f"secret_id={secret_id}")
            return plaintext
        
        except Exception as e:
            print(f"❌ 解密Failed: {e}")
            self._log_audit("GET", key, "FAILED", f"error={e}")
            return None
    
    def list(self) -> None:
        """列出本地存储的所有密钥"""
        secrets = self.config.get_secrets()
        
        if not secrets:
            print("📭 No保存的密钥")
            return
        
        print(f"📋 本地密钥列表（共 {len(secrets)} 个）：\n")
        
        for key, info in secrets.items():
            print(f"  🔑 {key}")
            print(f"     Secret ID: {info['secret_id']}")
            print(f"     标签: {info.get('label', '-')}")
            created = datetime.fromtimestamp(info['created_at']).strftime('%Y-%m-%d %H:%M:%S')
            print(f"     创建Time: {created}")
            print()
    
    def delete(self, key: str) -> None:
        """
        删除本地密钥Records（不撤销服务端）
        
        Args:
            key: 密钥名称
        """
        secrets = self.config.get_secrets()
        
        if key not in secrets:
            print(f"❌ 密钥does not exist: {key}")
            return
        
        secret_id = secrets[key]['secret_id']
        del secrets[key]
        self.config.save_secrets(secrets)
        
        print(f"✅ 已删除本地Records: {key}")
        print(f"⚠️  服务端密钥未撤销，如需撤销请运行: clawvault revoke {key}")
        self._log_audit("DELETE", key, "SUCCESS", f"secret_id={secret_id}")
    
    def revoke(self, key: str) -> None:
        """
        撤销密钥（调用 API）
        
        Args:
            key: 密钥名称
        """
        if not self.client:
            print("❌ 未配置 AK/SK，请先运行: clawvault init")
            return
        
        secrets = self.config.get_secrets()
        if key not in secrets:
            print(f"❌ 密钥does not exist: {key}")
            return
        
        secret_id = secrets[key]['secret_id']
        
        try:
            success = self.client.revoke(secret_id)
            
            if success:
                # 撤销成功，删除本地Records
                del secrets[key]
                self.config.save_secrets(secrets)
                
                print(f"✅ 密钥已撤销: {key}")
                self._log_audit("REVOKE", key, "SUCCESS", f"secret_id={secret_id}")
            else:
                print(f"❌ 撤销Failed")
                self._log_audit("REVOKE", key, "FAILED", f"secret_id={secret_id}")
        
        except Exception as e:
            print(f"❌ 撤销Failed: {e}")
            self._log_audit("REVOKE", key, "FAILED", f"error={e}")
    
    def status(self) -> None:
        """显示配置状态"""
        print("📊 ClawVault 客户端状态\n")
        
        if self.config.is_configured():
            print(f"✅ 已配置")
            print(f"   端点: {self.config.endpoint}")
            print(f"   AK: {self.config.ak}")
            print(f"   Configuration files: {self.config.CONFIG_FILE}")
        else:
            print(f"❌ 未配置")
            print(f"   请运行: clawvault init <endpoint> <ak> <sk>")
        
        print()
        secrets = self.config.get_secrets()
        print(f"🔑 本地密钥数量: {len(secrets)}")
        print(f"📁 密钥存储: {self.config.SECRETS_FILE}")
        print(f"📝 Audit log: {self.config.AUDIT_LOG}")
    
    def search(self, host: Optional[str] = None, username: Optional[str] = None) -> None:
        """
        按 host 和 username 搜索密钥
        
        Args:
            host: 主机名
            username: 用户名
        """
        if not self.client:
            print("❌ 未配置 AK/SK，请先运行: clawvault init")
            return
        
        if not host and not username:
            print("❌ 至少需要提供 host 或 username")
            return
        
        try:
            result = self.client.search_secrets(host=host, username=username)
            secrets = result.get('secrets', [])
            total = result.get('total', 0)
            
            if total == 0:
                print("📭 未找到匹配的密钥")
                return
            
            print(f"🔍 搜索结果（共 {total} 个）：\n")
            
            for secret in secrets:
                print(f"  🔑 {secret['host']}:{secret.get('port', 22)}")
                print(f"     Secret ID: {secret['secret_id']}")
                print(f"     用户名: {secret['username']}")
                print(f"     标签: {secret.get('label', '-')}")
                created = datetime.fromtimestamp(secret['created_at']).strftime('%Y-%m-%d %H:%M:%S')
                print(f"     创建Time: {created}")
                
                if secret.get('expires_at'):
                    expires = datetime.fromtimestamp(secret['expires_at']).strftime('%Y-%m-%d %H:%M:%S')
                    print(f"     过期Time: {expires}")
                
                if secret.get('remaining_uses') is not None:
                    print(f"     剩余times数: {secret['remaining_uses']}")
                
                print()
            
            self._log_audit("SEARCH", f"host={host},username={username}", "SUCCESS", f"found={total}")
        
        except Exception as e:
            print(f"❌ 搜索Failed: {e}")
            self._log_audit("SEARCH", f"host={host},username={username}", "FAILED", f"error={e}")


def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description='ClawVault 密钥托管服务客户端',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Initialize配置
  clawvault init https://vault.openclaw.ai cv_ak_xxx cv_sk_xxx
  
  # 保存密钥 ID（从网站获取）
  clawvault set API_KEY cv_abc123xyz --label "OpenAI API Key"
  
  # 获取明文密码
  clawvault get API_KEY
  
  # 列出所有密钥
  clawvault list
  
  # 撤销密钥
  clawvault revoke API_KEY
  
  # 查看状态
  clawvault status
        """
    )
    
    parser.add_argument('--mock', action='store_true', help='使用 Mock API（测试模式）')
    
    subparsers = parser.add_subparsers(dest='command', help='子Commands')
    
    # init Commands
    init_parser = subparsers.add_parser('init', help='Initialize配置')
    init_parser.add_argument('endpoint', help='API 端点')
    init_parser.add_argument('ak', help='Access Key')
    init_parser.add_argument('sk', help='Secret Key')
    
    # set Commands
    set_parser = subparsers.add_parser('set', help='保存密钥 ID')
    set_parser.add_argument('key', help='密钥名称')
    set_parser.add_argument('secret_id', help='密钥 ID（从网站获取）')
    set_parser.add_argument('--label', help='标签')
    set_parser.add_argument('--metadata', help='元数据（JSON 格式）')
    
    # get Commands
    get_parser = subparsers.add_parser('get', help='获取明文密码')
    get_parser.add_argument('key', help='密钥名称')
    get_parser.add_argument('--silent', action='store_true', help='静默模式')
    
    # list Commands
    subparsers.add_parser('list', help='列出所有密钥')
    
    # delete Commands
    delete_parser = subparsers.add_parser('delete', help='删除本地Records')
    delete_parser.add_argument('key', help='密钥名称')
    
    # revoke Commands
    revoke_parser = subparsers.add_parser('revoke', help='撤销密钥')
    revoke_parser.add_argument('key', help='密钥名称')
    
    # status Commands
    subparsers.add_parser('status', help='查看状态')
    
    # search Commands
    search_parser = subparsers.add_parser('search', help='搜索密钥')
    search_parser.add_argument('--host', help='主机名')
    search_parser.add_argument('--username', help='用户名')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # 创建客户端实例
    vault = ClawVault(use_mock=args.mock)
    
    # 执行Commands
    try:
        if args.command == 'init':
            vault.init(args.endpoint, args.ak, args.sk)
        
        elif args.command == 'set':
            metadata = json.loads(args.metadata) if args.metadata else None
            vault.set(args.key, args.secret_id, args.label, metadata)
        
        elif args.command == 'get':
            vault.get(args.key, args.silent)
        
        elif args.command == 'list':
            vault.list()
        
        elif args.command == 'delete':
            vault.delete(args.key)
        
        elif args.command == 'revoke':
            vault.revoke(args.key)
        
        elif args.command == 'status':
            vault.status()
        
        elif args.command == 'search':
            vault.search(host=args.host, username=args.username)
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Operations已取消")
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
