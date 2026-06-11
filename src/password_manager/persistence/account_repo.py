"""账号持久层 — 账号表 CRUD + 模糊搜索."""

import sqlite3

from password_manager.models.account import Account


class AccountRepo:
    """accounts 表的数据访问对象.

    注意：password 字段存储的是加密后的 BLOB，本层不做加解密。
    """

    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def get_all(self) -> list[Account]:
        """获取所有账号，按 updated_at 降序."""
        rows = self._conn.execute(
            """SELECT id, name, account, password, notes, category_id, created_at, updated_at
               FROM accounts ORDER BY updated_at DESC"""
        ).fetchall()
        return [self._row_to_account(r) for r in rows]

    def get_by_category(self, category_id: int) -> list[Account]:
        """按分类获取账号."""
        rows = self._conn.execute(
            """SELECT id, name, account, password, notes, category_id, created_at, updated_at
               FROM accounts WHERE category_id = ? ORDER BY updated_at DESC""",
            (category_id,),
        ).fetchall()
        return [self._row_to_account(r) for r in rows]

    def get_by_id(self, account_id: int) -> Account | None:
        """按 ID 获取单条账号."""
        row = self._conn.execute(
            """SELECT id, name, account, password, notes, category_id, created_at, updated_at
               FROM accounts WHERE id = ?""",
            (account_id,),
        ).fetchone()
        if row is None:
            return None
        return self._row_to_account(row)

    def search(self, keyword: str) -> list[Account]:
        """模糊搜索：匹配 name、account、notes 字段."""
        pattern = f"%{keyword}%"
        rows = self._conn.execute(
            """SELECT id, name, account, password, notes, category_id, created_at, updated_at
               FROM accounts
               WHERE name LIKE ? OR account LIKE ? OR notes LIKE ?
               ORDER BY updated_at DESC""",
            (pattern, pattern, pattern),
        ).fetchall()
        return [self._row_to_account(r) for r in rows]

    def insert(self, account: Account) -> int:
        """插入新账号，返回新 ID."""
        sql = """INSERT INTO accounts
                 (name, account, password, notes, category_id, created_at, updated_at)
                 VALUES (?, ?, ?, ?, ?, ?, ?)"""
        cursor = self._conn.execute(sql, (
                account.name,
                account.account,
                account.password,  # 期望已是加密后的 bytes
                account.notes,
                account.category_id,
                account.created_at,
                account.updated_at,
            ),
        )
        result = int(cursor.lastrowid or 0)
        self._conn.commit()
        return result

    def update(self, account: Account) -> None:
        """更新已有账号."""
        self._conn.execute(
            """UPDATE accounts SET name=?, account=?, password=?, notes=?,
               category_id=?, updated_at=?
               WHERE id=?""",
            (
                account.name,
                account.account,
                account.password,
                account.notes,
                account.category_id,
                account.updated_at,
                account.id,
            ),
        )
        self._conn.commit()

    def delete(self, account_id: int) -> None:
        """删除账号."""
        self._conn.execute("DELETE FROM accounts WHERE id = ?", (account_id,))
        self._conn.commit()

    def count(self) -> int:
        """返回账号总数."""
        row = self._conn.execute("SELECT COUNT(*) FROM accounts").fetchone()
        return int(row[0]) if row else 0

    @staticmethod
    def _row_to_account(row: sqlite3.Row) -> Account:
        return Account(
            id=row["id"],
            name=row["name"],
            account=row["account"],
            password=row["password"],  # BLOB，保持原样
            notes=row["notes"],
            category_id=row["category_id"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )
