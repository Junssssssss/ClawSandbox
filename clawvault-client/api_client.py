#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ClawVault Client - API Client Module
"""

import json
import requests
from typing import Optional, Dict, Any
from urllib.parse import urljoin

from crypto import Crypto


class APIClient:
    """ClawVault API 客户端"""
    
    def __init__(self, endpoint: str, ak: str, sk: str, timeout: int = 10):
        """
        Initialize API 客户端
        
        Args:
            endpoint: API 端点（如 https://vault.openclaw.ai）
            ak: Access Key
            sk: Secret Key
            timeout: 请求超时Time（秒）
        """
        self.endpoint = endpoint.rstrip('/')
        self.ak = ak
        self.sk = sk
        self.timeout = timeout
        self.session = requests.Session()
    
    def _request(
        self,
        method: str,
        path: str,
        data: Optional[Dict[str, Any]] = None,
        use_auth: bool = True
    ) -> Dict[str, Any]:
        """
        发送 HTTP 请求
        
        Args:
            method: HTTP 方法（GET/POST/DELETE）
            path: 请求路径（如 /api/v1/secrets/decrypt）
            data: 请求数据（字典）
            use_auth: 是否使用 AK/SK 认证
        
        Returns:
            响应数据（字典）
        
        Raises:
            Exception: 请求Failed
        """
        url = urljoin(self.endpoint, path)
        body = json.dumps(data) if data else ""
        
        headers = {}
        if use_auth:
            headers = Crypto.build_auth_headers(self.ak, self.sk, method, path, body)
        else:
            headers = {'Content-Type': 'application/json'}
        
        try:
            response = self.session.request(
                method=method,
                url=url,
                headers=headers,
                data=body if body else None,
                timeout=self.timeout
            )
            
            # Parse响应
            result = response.json()
            
            # Check业务错误码
            if result.get('code') != 0:
                raise Exception(f"API 错误: {result.get('message', 'Unknown error')}")
            
            return result.get('data', {})
        
        except requests.exceptions.RequestException as e:
            raise Exception(f"网络请求Failed: {e}")
        except json.JSONDecodeError as e:
            raise Exception(f"响应ParseFailed: {e}")
    
    def decrypt(self, secret_id: str) -> str:
        """
        解密密钥
        
        Args:
            secret_id: 密钥 ID（如 cv_abc123xyz）
        
        Returns:
            明文密码
        
        Raises:
            Exception: 解密Failed
        """
        data = self._request(
            method='POST',
            path='/api/v1/secrets/decrypt',
            data={'secret_id': secret_id}
        )
        
        # API 返回完整的凭证信息（host, port, username, password, remaining_uses）
        password = data.get('password')
        if not password:
            raise Exception("解密响应中未找到密码")
        
        return password
    
    def encrypt(
        self,
        plaintext: str,
        label: Optional[str] = None,
        ttl: Optional[int] = None,
        max_uses: Optional[int] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        加密密钥（通常由网站调用，这里提供给测试使用）
        
        Args:
            plaintext: 明文密码
            label: 标签
            ttl: 过期Time（秒）
            max_uses: 最大使用times数
            metadata: 元数据
        
        Returns:
            包含 secret_id 等信息的字典
        """
        payload = {'plaintext': plaintext}
        if label:
            payload['label'] = label
        if ttl:
            payload['ttl'] = ttl
        if max_uses:
            payload['max_uses'] = max_uses
        if metadata:
            payload['metadata'] = metadata
        
        return self._request(
            method='POST',
            path='/api/v1/secrets/encrypt',
            data=payload
        )
    
    def revoke(self, secret_id: str) -> bool:
        """
        撤销密钥
        
        Args:
            secret_id: 密钥 ID
        
        Returns:
            是否成功
        """
        data = self._request(
            method='DELETE',
            path=f'/api/v1/secrets/{secret_id}'
        )
        
        return data.get('revoked', False)
    
    def list_secrets(self, page: int = 1, limit: int = 20, status: str = 'active') -> Dict[str, Any]:
        """
        列出密钥
        
        Args:
            page: 页码
            limit: 每页数量
            status: 状态过滤（active/expired/revoked）
        
        Returns:
            密钥列表
        """
        return self._request(
            method='GET',
            path=f'/api/v1/secrets?page={page}&limit={limit}&status={status}'
        )
    
    def get_audit_logs(self, secret_id: str) -> list:
        """
        获取Audit log
        
        Args:
            secret_id: 密钥 ID
        
        Returns:
            Audit log列表
        """
        data = self._request(
            method='GET',
            path=f'/api/v1/secrets/{secret_id}/audit'
        )
        
        return data.get('logs', [])
    
    def search_secrets(self, host: Optional[str] = None, username: Optional[str] = None) -> Dict[str, Any]:
        """
        按 host 和 username 搜索密钥
        
        Args:
            host: 主机名
            username: 用户名
        
        Returns:
            搜索结果
        """
        params = []
        if host:
            params.append(f'host={host}')
        if username:
            params.append(f'username={username}')
        
        query = '&'.join(params)
        path = '/api/v1/secrets/search'
        
        # 构建完整 URL（包含查询参数）
        url = urljoin(self.endpoint, f'{path}?{query}')
        
        # 签名时只用路径（不包含查询参数）
        headers = Crypto.build_auth_headers(self.ak, self.sk, 'GET', path, '')
        
        try:
            response = self.session.get(url, headers=headers, timeout=self.timeout)
            result = response.json()
            
            if result.get('code') != 0:
                raise Exception(f"API 错误: {result.get('message', 'Unknown error')}")
            
            return result.get('data', {})
        
        except requests.exceptions.RequestException as e:
            raise Exception(f"网络请求Failed: {e}")
        except json.JSONDecodeError as e:
            raise Exception(f"响应ParseFailed: {e}")



class MockAPIClient(APIClient):
    """Mock API 客户端（用于测试）"""
    
    def __init__(self, endpoint: str = "http://localhost:8080", ak: str = "mock_ak", sk: str = "mock_sk"):
        super().__init__(endpoint, ak, sk)
        self.mock_storage: Dict[str, str] = {}
    
    def decrypt(self, secret_id: str) -> str:
        """Mock 解密"""
        if secret_id in self.mock_storage:
            return self.mock_storage[secret_id]
        
        # 模拟解密：返回固定值
        return f"mock_plaintext_for_{secret_id}"
    
    def encrypt(
        self,
        plaintext: str,
        label: Optional[str] = None,
        ttl: Optional[int] = None,
        max_uses: Optional[int] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Mock 加密"""
        import uuid
        secret_id = f"cv_{uuid.uuid4().hex[:12]}"
        self.mock_storage[secret_id] = plaintext
        
        return {
            'secret_id': secret_id,
            'label': label,
            'expires_at': None,
            'created_at': Crypto.get_timestamp(),
            'max_uses': max_uses,
            'remaining_uses': max_uses
        }
    
    def revoke(self, secret_id: str) -> bool:
        """Mock 撤销"""
        if secret_id in self.mock_storage:
            del self.mock_storage[secret_id]
            return True
        return False
