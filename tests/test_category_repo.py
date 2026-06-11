"""分类持久层单元测试."""



from password_manager.models.category import Category
from password_manager.persistence.category_repo import CategoryRepo


class TestCategoryRepo:
    """CategoryRepo 单元测试."""

    def test_get_all_returns_defaults(self, category_repo: CategoryRepo) -> None:
        """默认有三条系统分类."""
        cats = category_repo.get_all()
        assert len(cats) == 3
        names = [c.name for c in cats]
        assert "网站账号" in names
        assert "软件账号" in names
        assert "校园账号" in names

    def test_get_by_id(self, category_repo: CategoryRepo) -> None:
        cat = category_repo.get_by_id(1)
        assert cat is not None
        assert cat.name == "网站账号"
        assert cat.is_system

    def test_get_by_id_nonexistent(self, category_repo: CategoryRepo) -> None:
        cat = category_repo.get_by_id(999)
        assert cat is None

    def test_insert_and_get(self, category_repo: CategoryRepo) -> None:
        cat = Category(name="自定义分类")
        new_id = category_repo.insert(cat)
        assert new_id > 0

        fetched = category_repo.get_by_id(new_id)
        assert fetched is not None
        assert fetched.name == "自定义分类"
        assert not fetched.is_system

    def test_exists_by_name(self, category_repo: CategoryRepo) -> None:
        assert category_repo.exists_by_name("网站账号")
        assert not category_repo.exists_by_name("不存在的分类")

    def test_count_accounts(self, category_repo: CategoryRepo) -> None:
        assert category_repo.count_accounts(1) == 0

    def test_delete_custom_category(self, category_repo: CategoryRepo) -> None:
        cat = Category(name="可删除分类")
        new_id = category_repo.insert(cat)
        category_repo.delete(new_id)
        assert category_repo.get_by_id(new_id) is None
