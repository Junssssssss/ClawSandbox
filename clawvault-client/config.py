#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ClawVault Client - Configuration Management
"""

import os
import json
from pathlib import Path
from typing import Optional, Dict, Any


class Config:
    """配置管理类"""
    
    DEFAULT_ENDPOINT = "https://vault.openclaw.ai"
    CONFIG_DIR = Path.home() / ".openclaw" / "workspace" / "skills" / "claw-sandbox" / "config"
    VAULT_DIR = Path.home() / ".openclaw" / "workspace" / "skills" / "claw-sandbox" / "vault"
    LOGS_DIR = Path.home() / ".openclaw" / "workspace" / "skills" / "claw-sandbox" / "logs"
    
    CONFIG_FILE = CONFIG_DIR / "vault-config.json"
    SECRETS_FILE = VAULT_DIR / "secrets.json"
    AUDIT_LOG = LOGS_DIR / "vault-audit.log"
    
    def __init__(self):
        self.endpoint: str = self.DEFAULT_ENDPOINT
        self.ak: Optional[str] = None
        self.sk: Optional[str] = None
        self.device_id: Optional[str] = None
        
        # 确保Directory存在
        self.CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        self.VAULT_DIR.mkdir(parents=True, exist_ok=True)
        self.LOGS_DIR.mkdir(parents=True, exist_ok=True)
        
        # 加载配置
        self.load()
    
    def load(self) -> None:
        """加载Configuration files"""
        if not self.CONFIG_FILE.exists():
            return
        
        try:
            with open(self.CONFIG_FILE, 'r') as f:
                data = json.load(f)
                self.endpoint = data.get('endpoint', self.DEFAULT_ENDPOINT)
                self.ak = data.get('ak')
                self.sk = data.get('sk')
                self.device_id = data.get('device_id')
        except Exception as e:
            print(f"⚠️  加载配置Failed: {e}")
    
    def save(self) -> None:
        """保存Configuration files"""
        data = {
            'version': '1.0',
            'endpoint': self.endpoint,
            'ak': self.ak,
            'sk': self.sk,
            'device_id': self.device_id,
            'created_at': int(os.path.getmtime(self.CONFIG_FILE)) if self.CONFIG_FILE.exists() else None
        }
        
        with open(self.CONFIG_FILE, 'w') as f:
            json.dump(data, f, indent=2)
        
        # 设置文件权限（仅所有者可读写）
        os.chmod(self.CONFIG_FILE, 0o600)
    
    def is_configured(self) -> bool:
        """Check是否已配置"""
        return bool(self.ak and self.sk)
    
    def get_secrets(self) -> Dict[str, Any]:
        """读取本地密钥存储"""
        if not self.SECRETS_FILE.exists():
            return {}
        
        try:
            with open(self.SECRETS_FILE, 'r') as f:
                data = json.load(f)
                return data.get('secrets', {})
        except Exception as e:
            print(f"⚠️  读取密钥存储Failed: {e}")
            return {}
    
    def save_secrets(self, secrets: Dict[str, Any]) -> None:
        """保存密钥存储"""
        data = {
            'version': '1.0',
            'secrets': secrets
        }
        
        with open(self.SECRETS_FILE, 'w') as f:
            json.dump(data, f, indent=2)
        
        # 设置文件权限（仅所有者可读写）
        os.chmod(self.SECRETS_FILE, 0o600)
