"""加密服务 — AES-256-GCM 加解密 + Argon2id 密钥派生 + 主密码验证."""

import os

from argon2.low_level import Type, hash_secret_raw
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from password_manager.utils.constants import (
    AES_NONCE_LENGTH,
    ARGON2_HASH_LENGTH,
    ARGON2_MEMORY_COST,
    ARGON2_PARALLELISM,
    ARGON2_SALT_LENGTH,
    ARGON2_TIME_COST,
)

# 用于主密码验证的已知明文字符串
_VERIFICATION_PLAINTEXT = b"PASSWORD_MANAGER_VERIFY"


class CryptoService:
    """提供 AES-256-GCM 加解密与 Argon2id 密钥派生."""

    @staticmethod
    def derive_key(master_password: str, salt: bytes) -> bytes:
        """从主密码 + 盐值派生 32 字节 AES 密钥.

        Args:
            master_password: 用户输入的主密码。
            salt: 16 字节随机盐值。

        Returns:
            32 字节派生密钥。
        """
        return hash_secret_raw(
            secret=master_password.encode("utf-8"),
            salt=salt,
            time_cost=ARGON2_TIME_COST,
            memory_cost=ARGON2_MEMORY_COST,
            parallelism=ARGON2_PARALLELISM,
            hash_len=ARGON2_HASH_LENGTH,
            type=Type.ID,  # Argon2id
        )

    @staticmethod
    def generate_salt() -> bytes:
        """生成随机盐值."""
        return os.urandom(ARGON2_SALT_LENGTH)

    @staticmethod
    def encrypt(key: bytes, plaintext: bytes) -> bytes:
        """AES-256-GCM 加密.

        Args:
            key: 32 字节 AES 密钥。
            plaintext: 明文字节。

        Returns:
            nonce(12字节) + 密文。
        """
        nonce = os.urandom(AES_NONCE_LENGTH)
        aesgcm = AESGCM(key)
        ciphertext = aesgcm.encrypt(nonce, plaintext, None)
        return nonce + ciphertext

    @staticmethod
    def decrypt(key: bytes, blob: bytes) -> bytes:
        """AES-256-GCM 解密.

        Args:
            key: 32 字节 AES 密钥。
            blob: nonce(12字节) + 密文。

        Returns:
            明文原始字节。

        Raises:
            InvalidTag: 密钥错误或数据被篡改。
        """
        nonce = blob[:AES_NONCE_LENGTH]
        ciphertext = blob[AES_NONCE_LENGTH:]
        aesgcm = AESGCM(key)
        return aesgcm.decrypt(nonce, ciphertext, None)

    @staticmethod
    def encrypt_password(key: bytes, password: str) -> bytes:
        """加密密码字符串，返回存储用 BLOB."""
        return CryptoService.encrypt(key, password.encode("utf-8"))

    @staticmethod
    def decrypt_password(key: bytes, blob: bytes) -> str:
        """解密 BLOB 为密码字符串."""
        return CryptoService.decrypt(key, blob).decode("utf-8")

    @staticmethod
    def create_verification_blob(key: bytes) -> bytes:
        """创建主密码验证用 BLOB（加密已知明文）."""
        return CryptoService.encrypt(key, _VERIFICATION_PLAINTEXT)

    @staticmethod
    def verify_key(key: bytes, verification_blob: bytes) -> bool:
        """验证派生密钥是否正确.

        Args:
            key: 待验证的派生密钥。
            verification_blob: 之前存储的验证 BLOB。

        Returns:
            True 表示密钥正确。
        """
        try:
            plaintext = CryptoService.decrypt(key, verification_blob)
            return plaintext == _VERIFICATION_PLAINTEXT
        except (InvalidTag, Exception):
            return False
