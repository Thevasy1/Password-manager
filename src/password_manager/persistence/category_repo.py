"""分类持久层 — 分类表 CRUD 操作."""

import sqlite3

from password_manager.models.category import Category


class CategoryRepo:
    """categories 表的数据访问对象."""

    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def get_all(self) -> list[Category]:
        """获取所有分类，按 sort_order 排序."""
        rows = self._conn.execute(
            "SELECT id, name, is_system, sort_order, created_at FROM categories ORDER BY sort_order"
        ).fetchall()
        return [self._row_to_category(r) for r in rows]

    def get_by_id(self, category_id: int) -> Category | None:
        """按 ID 获取分类."""
        row = self._conn.execute(
            "SELECT id, name, is_system, sort_order, created_at FROM categories WHERE id = ?",
            (category_id,),
        ).fetchone()
        if row is None:
            return None
        return self._row_to_category(row)

    def insert(self, category: Category) -> int:
        """插入新分类，返回新 ID."""
        cursor = self._conn.execute(
            "INSERT INTO categories (name, is_system, sort_order) VALUES (?, ?, ?)",
            (category.name, int(category.is_system), category.sort_order),
        )
        result = int(cursor.lastrowid or 0)
        self._conn.commit()
        return result

    def delete(self, category_id: int) -> None:
        """删除分类（须先确保无关联账号，否则外键约束限制）."""
        self._conn.execute("DELETE FROM categories WHERE id = ?", (category_id,))
        self._conn.commit()

    def exists_by_name(self, name: str) -> bool:
        """检查分类名是否已存在."""
        row = self._conn.execute(
            "SELECT 1 FROM categories WHERE name = ?", (name,)
        ).fetchone()
        return row is not None

    def count_accounts(self, category_id: int) -> int:
        """统计某分类下的账号数."""
        row = self._conn.execute(
            "SELECT COUNT(*) FROM accounts WHERE category_id = ?", (category_id,)
        ).fetchone()
        return int(row[0]) if row else 0

    @staticmethod
    def _row_to_category(row: sqlite3.Row) -> Category:
        return Category(
            id=row["id"],
            name=row["name"],
            is_system=bool(row["is_system"]),
            sort_order=row["sort_order"],
            created_at=row["created_at"],
        )
