"""账号业务服务 — CRUD 编排，自动加解密密码字段."""

from datetime import datetime

from password_manager.models.account import Account
from password_manager.persistence.account_repo import AccountRepo
from password_manager.persistence.database import Database
from password_manager.services.crypto_service import CryptoService
from password_manager.services.session_service import SessionService
from password_manager.utils.validators import (
    validate_max_length,
    validate_printable,
    validate_required,
)


class AccountService:
    """账号管理的业务逻辑层.

    负责：输入校验、加解密编排、调用持久层。
    """

    def __init__(
        self,
        db: Database,
        session: SessionService,
    ) -> None:
        self._db = db
        self._session = session

    def _get_repo(self) -> AccountRepo:
        return AccountRepo(self._db.get_connection())

    def get_all(self) -> list[Account]:
        """获取所有账号（解密密码）."""
        accounts = self._get_repo().get_all()
        return [self._decrypt_account(a) for a in accounts]

    def get_by_category(self, category_id: int) -> list[Account]:
        """按分类获取账号."""
        accounts = self._get_repo().get_by_category(category_id)
        return [self._decrypt_account(a) for a in accounts]

    def get_by_id(self, account_id: int) -> Account | None:
        """按 ID 获取单条账号."""
        account = self._get_repo().get_by_id(account_id)
        if account is None:
            return None
        return self._decrypt_account(account)

    def search(self, keyword: str) -> list[Account]:
        """模糊搜索."""
        accounts = self._get_repo().search(keyword)
        return [self._decrypt_account(a) for a in accounts]

    def create(self, account: Account) -> int:
        """创建新账号（加密密码后存储）."""
        self._validate(account)
        assert isinstance(account.password, str), "Password must be str at create time"
        account.password = CryptoService.encrypt_password(
            self._session.derived_key, account.password
        )
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        account.created_at = now
        account.updated_at = now
        new_id = self._get_repo().insert(account)
        self._db.commit()
        return new_id

    def update(self, account: Account) -> None:
        """更新已有账号."""
        self._validate(account)
        assert isinstance(account.password, str), "Password must be str at update time"
        account.password = CryptoService.encrypt_password(
            self._session.derived_key, account.password
        )
        account.updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._get_repo().update(account)
        self._db.commit()

    def delete(self, account_id: int) -> None:
        """删除账号."""
        self._get_repo().delete(account_id)
        self._db.commit()

    def _decrypt_account(self, account: Account) -> Account:
        """解密账号的密码字段（原地修改返回）."""
        encrypted = account.password
        assert isinstance(encrypted, bytes), "DB stored password must be bytes"
        account.password = CryptoService.decrypt_password(
            self._session.derived_key, encrypted
        )
        return account

    @staticmethod
    def _validate(account: Account) -> None:
        """校验账号字段."""
        validate_required(account.name, "名称")
        validate_max_length(account.name, 200, "名称")
        validate_max_length(account.account, 500, "账号")
        validate_max_length(account.notes, 2000, "备注")
        if isinstance(account.password, str) and account.password:
            validate_printable(account.password, "密码")
