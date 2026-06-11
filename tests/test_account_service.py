"""账号服务业务逻辑单元测试."""

from password_manager.models.account import Account
from password_manager.persistence.database import Database
from password_manager.services.account_service import AccountService
from password_manager.services.session_service import SessionService


class TestAccountService:
    """AccountService 单元测试."""

    def test_create_and_get_all(
        self, db: Database, session: SessionService,
    ) -> None:
        service = AccountService(db, session)
        acct = Account(
            name="TestApp", account="user@test.com",
            password="mypassword", category_id=1)
        new_id = service.create(acct)
        assert new_id > 0

        all_accts = service.get_all()
        assert len(all_accts) == 1
        assert all_accts[0].password == "mypassword"  # 已解密

    def test_search_filters(
        self, db: Database, session: SessionService,
    ) -> None:
        service = AccountService(db, session)
        service.create(
            Account(name="GitHub", account="dev", password="p1", category_id=1))
        service.create(
            Account(name="GitLab", account="ops", notes="code platform",
                    password="p2", category_id=1))
        service.create(
            Account(name="Twitter", account="social", password="p3", category_id=2))

        results = service.search("git")
        assert len(results) == 2
        names = {r.name for r in results}
        assert names == {"GitHub", "GitLab"}

        results = service.search("code")
        assert len(results) == 1
        assert results[0].name == "GitLab"

    def test_update(self, db: Database, session: SessionService) -> None:
        service = AccountService(db, session)
        new_id = service.create(Account(name="Old", password="oldpass", category_id=1))

        acct = service.get_by_id(new_id)
        assert acct is not None
        acct.name = "New"
        acct.password = "newpass"
        service.update(acct)

        updated = service.get_by_id(new_id)
        assert updated is not None
        assert updated.name == "New"
        assert updated.password == "newpass"

    def test_delete(self, db: Database, session: SessionService) -> None:
        service = AccountService(db, session)
        new_id = service.create(Account(name="Del", password="pw", category_id=1))
        assert service.get_by_id(new_id) is not None
        service.delete(new_id)
        assert service.get_by_id(new_id) is None

    def test_encrypt_stored_on_disk(
        self, db: Database, session: SessionService,
    ) -> None:
        """验证密码在数据库中为密文."""
        from password_manager.persistence.account_repo import AccountRepo

        service = AccountService(db, session)
        service.create(Account(name="SecureSite", password="PlainP@ss", category_id=1))

        # 直接从仓库读取（绕过 service 解密）
        repo = AccountRepo(db.get_connection())
        raw = repo.get_all()[0]
        assert isinstance(raw.password, bytes)  # 密文 BLOB
        assert raw.password != b"PlainP@ss"  # 不是明文
