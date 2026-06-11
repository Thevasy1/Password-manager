"""数据模型单元测试."""

import pytest

from password_manager.models.account import Account
from password_manager.models.category import Category
from password_manager.models.password_policy import PasswordPolicy


class TestAccount:
    """Account 模型."""

    def test_defaults(self) -> None:
        a = Account(name="Test")
        assert a.name == "Test"
        assert a.account == ""
        assert a.password == ""
        assert a.notes == ""
        assert a.category_id == 1
        assert a.id is None
        assert a.created_at
        assert a.updated_at

    def test_full_fields(self) -> None:
        a = Account(
            name="GitHub",
            account="user@example.com",
            password="secret123",
            notes="code hosting",
            category_id=2,
            id=5,
        )
        assert a.name == "GitHub"
        assert a.account == "user@example.com"
        assert a.password == "secret123"
        assert a.notes == "code hosting"
        assert a.category_id == 2
        assert a.id == 5


class TestCategory:
    """Category 模型."""

    def test_defaults(self) -> None:
        c = Category(name="Test")
        assert c.name == "Test"
        assert not c.is_system
        assert c.sort_order == 0
        assert c.id is None

    def test_system_category(self) -> None:
        c = Category(name="System", is_system=True, sort_order=1)
        assert c.is_system
        assert c.sort_order == 1


class TestPasswordPolicy:
    """PasswordPolicy 模型."""

    def test_defaults(self) -> None:
        p = PasswordPolicy()
        assert p.length == 16
        assert p.use_upper
        assert p.use_lower
        assert p.use_digits
        assert p.use_symbols

    def test_validate_all_off_raises(self) -> None:
        p = PasswordPolicy(use_upper=False, use_lower=False, use_digits=False, use_symbols=False)
        with pytest.raises(ValueError, match="字符集"):
            p.validate()

    def test_validate_short_length_raises(self) -> None:
        p = PasswordPolicy(length=3)
        with pytest.raises(ValueError, match="长度"):
            p.validate()

    def test_validate_ok(self) -> None:
        p = PasswordPolicy(length=8, use_lower=True)
        p.validate()  # 不抛异常
