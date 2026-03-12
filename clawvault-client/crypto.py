#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ClawVault Client - Cryptography Module
"""

import hmac
import hashlib
import time
from typing import Dict


class Crypto:
    """加密和签名工具类"""
    
    @staticmethod
    def sign_request(
        sk: str,
        method: str,
        path: str,
        timestamp: int,
        body: str = ""
    ) -> str:
        """
        Generate请求签名
        
        Signature = HMAC-SHA256(SK, StringToSign)
        StringToSign = HTTP_METHOD + "\n" + REQUEST_PATH + "\n" + TIMESTAMP + "\n" + BODY_MD5
        
        Args:
            sk: Secret Key
            method: HTTP 方法（GET/POST/DELETE）
            path: 请求路径（如 /api/v1/secrets/decrypt）
            timestamp: Unix Time戳
            body: 请求体（JSON 字符串）
        
        Returns:
            签名字符串（hex）
        """
        # 计算 body 的 MD5
        body_md5 = hashlib.md5(body.encode('utf-8')).hexdigest() if body else ""
        
        # 构造待签名字符串
        string_to_sign = f"{method}\n{path}\n{timestamp}\n{body_md5}"
        
        # HMAC-SHA256 签名
        signature = hmac.new(
            sk.encode('utf-8'),
            string_to_sign.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        return signature
    
    @staticmethod
    def get_timestamp() -> int:
        """获取当前 Unix Time戳"""
        return int(time.time())
    
    @staticmethod
    def build_auth_headers(ak: str, sk: str, method: str, path: str, body: str = "") -> Dict[str, str]:
        """
        构建认证请求头
        
        Args:
            ak: Access Key
            sk: Secret Key
            method: HTTP 方法
            path: 请求路径
            body: 请求体
        
        Returns:
            包含认证信息的请求头字典
        """
        timestamp = Crypto.get_timestamp()
        signature = Crypto.sign_request(sk, method, path, timestamp, body)
        
        return {
            'X-ClawVault-AK': ak,
            'X-ClawVault-Timestamp': str(timestamp),
            'X-ClawVault-Signature': signature,
            'Content-Type': 'application/json'
        }
    
    @staticmethod
    def verify_timestamp(timestamp: int, max_age: int = 300) -> bool:
        """
        验证Time戳是否在有效期内（防重放攻击）
        
        Args:
            timestamp: 请求Time戳
            max_age: 最大AllowedTime差（秒），默认 5 分钟
        
        Returns:
            是否有效
        """
        now = Crypto.get_timestamp()
        return abs(now - timestamp) <= max_age
