"""分类业务服务."""

from password_manager.models.category import Category
from password_manager.persistence.category_repo import CategoryRepo
from password_manager.persistence.database import Database
from password_manager.utils.validators import validate_max_length, validate_required


class CategoryService:
    """分类管理的业务逻辑层."""

    def __init__(self, db: Database) -> None:
        self._db = db

    def _get_repo(self) -> CategoryRepo:
        return CategoryRepo(self._db.get_connection())

    def get_all(self) -> list[Category]:
        """获取所有分类."""
        return self._get_repo().get_all()

    def get_by_id(self, category_id: int) -> Category | None:
        """按 ID 获取分类."""
        return self._get_repo().get_by_id(category_id)

    def create(self, name: str) -> Category:
        """创建自定义分类."""
        name = name.strip()
        validate_required(name, "分类名称")
        validate_max_length(name, 50, "分类名称")

        repo = self._get_repo()
        if repo.exists_by_name(name):
            raise ValueError(f"分类「{name}」已存在")

        category = Category(name=name)
        category.id = repo.insert(category)
        self._db.commit()
        return category

    def delete(self, category_id: int) -> None:
        """删除分类.

        Raises:
            ValueError: 如果是系统分类或分类下还有账号。
        """
        repo = self._get_repo()
        cat = repo.get_by_id(category_id)
        if cat is None:
            raise ValueError("分类不存在")
        if cat.is_system:
            raise ValueError(f"系统分类「{cat.name}」不能删除")

        count = repo.count_accounts(category_id)
        if count > 0:
            raise ValueError(f"分类「{cat.name}」下还有 {count} 个账号，请先移动或删除")

        repo.delete(category_id)
        self._db.commit()
