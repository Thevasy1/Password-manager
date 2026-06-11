"""加密服务单元测试."""

import pytest
from cryptography.exceptions import InvalidTag

from password_manager.services.crypto_service import CryptoService
from password_manager.utils.constants import AES_KEY_LENGTH, AES_NONCE_LENGTH, ARGON2_SALT_LENGTH


class TestCryptoService:
    """CryptoService 单元测试."""

    def test_generate_salt_length(self) -> None:
        """盐值长度正确."""
        salt = CryptoService.generate_salt()
        assert len(salt) == ARGON2_SALT_LENGTH

    def test_derive_key_length(self) -> None:
        """派生密钥长度为 32 字节."""
        salt = CryptoService.generate_salt()
        key = CryptoService.derive_key("password123", salt)
        assert len(key) == AES_KEY_LENGTH

    def test_derive_key_deterministic(self) -> None:
        """相同密码 + 相同盐值 = 相同密钥."""
        salt = CryptoService.generate_salt()
        key1 = CryptoService.derive_key("mypassword", salt)
        key2 = CryptoService.derive_key("mypassword", salt)
        assert key1 == key2

    def test_derive_key_different_password(self) -> None:
        """不同密码产生不同密钥."""
        salt = CryptoService.generate_salt()
        key1 = CryptoService.derive_key("password1", salt)
        key2 = CryptoService.derive_key("password2", salt)
        assert key1 != key2

    def test_encrypt_decrypt_roundtrip(self) -> None:
        """加密 → 解密 往返正确."""
        key = CryptoService.derive_key("test", CryptoService.generate_salt())
        original = b"Hello, World! This is a test."
        encrypted = CryptoService.encrypt(key, original)
        assert encrypted != original  # 加密后不同
        decrypted = CryptoService.decrypt(key, encrypted)
        assert decrypted == original

    def test_encrypt_includes_nonce(self) -> None:
        """加密结果 = nonce + 密文."""
        key = CryptoService.derive_key("test", CryptoService.generate_salt())
        encrypted = CryptoService.encrypt(key, b"data")
        assert len(encrypted) >= AES_NONCE_LENGTH + 4

    def test_wrong_key_raises(self) -> None:
        """错误密钥解密抛出 InvalidTag."""
        salt = CryptoService.generate_salt()
        key1 = CryptoService.derive_key("correct", salt)
        key2 = CryptoService.derive_key("wrong", salt)
        encrypted = CryptoService.encrypt(key1, b"secret")
        with pytest.raises(InvalidTag):
            CryptoService.decrypt(key2, encrypted)

    def test_tampered_data_raises(self) -> None:
        """篡改数据抛出 InvalidTag."""
        key = CryptoService.derive_key("test", CryptoService.generate_salt())
        encrypted = CryptoService.encrypt(key, b"secret")
        tampered = encrypted[:5] + b"\x00" + encrypted[6:]
        with pytest.raises(InvalidTag):
            CryptoService.decrypt(key, tampered)

    def test_password_encrypt_decrypt(self) -> None:
        """密码字符串加解密."""
        key = CryptoService.derive_key("master", CryptoService.generate_salt())
        pw = "MyP@ssw0rd!中文"
        blob = CryptoService.encrypt_password(key, pw)
        decrypted = CryptoService.decrypt_password(key, blob)
        assert decrypted == pw

    def test_verification_blob(self) -> None:
        """主密码验证 BLOB 正确工作."""
        key = CryptoService.derive_key("correct", CryptoService.generate_salt())
        blob = CryptoService.create_verification_blob(key)

        # 正确密钥验证通过
        assert CryptoService.verify_key(key, blob)

        # 错误密钥验证失败
        wrong_key = CryptoService.derive_key("wrong", CryptoService.generate_salt())
        assert not CryptoService.verify_key(wrong_key, blob)
