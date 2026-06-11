"""账号持久层单元测试."""

from password_manager.models.account import Account
from password_manager.persistence.account_repo import AccountRepo


class TestAccountRepo:
    """AccountRepo 单元测试."""

    def test_insert_and_get_all(self, account_repo: AccountRepo) -> None:
        acct = Account(
            name="TestSite",
            account="user123",
            password=b"encrypted_blob_data",
            category_id=1,
        )
        new_id = account_repo.insert(acct)
        assert new_id > 0

        all_accounts = account_repo.get_all()
        assert len(all_accounts) == 1
        assert all_accounts[0].name == "TestSite"
        assert all_accounts[0].password == b"encrypted_blob_data"

    def test_get_by_id(self, account_repo: AccountRepo) -> None:
        acct = Account(name="FindMe", password=b"xxx", category_id=1)
        new_id = account_repo.insert(acct)
        found = account_repo.get_by_id(new_id)
        assert found is not None
        assert found.name == "FindMe"

    def test_get_by_id_nonexistent(self, account_repo: AccountRepo) -> None:
        assert account_repo.get_by_id(999) is None

    def test_get_by_category(self, account_repo: AccountRepo) -> None:
        account_repo.insert(Account(name="A1", password=b"x", category_id=1))
        account_repo.insert(Account(name="A2", password=b"x", category_id=2))
        cat1 = account_repo.get_by_category(1)
        assert len(cat1) == 1
        assert cat1[0].name == "A1"

    def test_search(self, account_repo: AccountRepo) -> None:
        account_repo.insert(
            Account(name="GitHub", account="dev@gh.com", notes="code",
                    password=b"x", category_id=1))
        account_repo.insert(
            Account(name="Gmail", account="me@gmail.com", notes="email",
                    password=b"x", category_id=1))
        account_repo.insert(
            Account(name="Baidu", account="other", notes="search",
                    password=b"x", category_id=1))

        # 搜索名称
        results = account_repo.search("Git")
        assert len(results) == 1
        assert results[0].name == "GitHub"

        # 搜索账号
        results = account_repo.search("gmail")
        assert len(results) == 1
        assert results[0].name == "Gmail"

        # 搜索备注
        results = account_repo.search("search")
        assert len(results) == 1
        assert results[0].name == "Baidu"

        # 不匹配
        results = account_repo.search("nonexistent")
        assert len(results) == 0

    def test_update(self, account_repo: AccountRepo) -> None:
        acct = Account(name="OldName", password=b"old", category_id=1)
        new_id = account_repo.insert(acct)

        acct.id = new_id
        acct.name = "NewName"
        acct.password = b"new"
        account_repo.update(acct)

        updated = account_repo.get_by_id(new_id)
        assert updated is not None
        assert updated.name == "NewName"
        assert updated.password == b"new"

    def test_delete(self, account_repo: AccountRepo) -> None:
        acct = Account(name="ToDelete", password=b"x", category_id=1)
        new_id = account_repo.insert(acct)
        account_repo.delete(new_id)
        assert account_repo.get_by_id(new_id) is None

    def test_count(self, account_repo: AccountRepo) -> None:
        assert account_repo.count() == 0
        account_repo.insert(Account(name="A", password=b"x", category_id=1))
        account_repo.insert(Account(name="B", password=b"x", category_id=1))
        assert account_repo.count() == 2
