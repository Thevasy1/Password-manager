"""配置持久层 — 键值对存储（加密参数、设置项等）."""

import sqlite3


class ConfigRepo:
    """config 表的键值存取."""

    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def get(self, key: str) -> str | None:
        """读取配置值."""
        row = self._conn.execute(
            "SELECT value FROM config WHERE key = ?", (key,)
        ).fetchone()
        if row is None:
            return None
        return str(row["value"])

    def set(self, key: str, value: str) -> None:
        """写入或更新配置值."""
        self._conn.execute(
            "INSERT OR REPLACE INTO config (key, value) VALUES (?, ?)",
            (key, value),
        )
        self._conn.commit()

    def delete(self, key: str) -> None:
        """删除配置项."""
        self._conn.execute("DELETE FROM config WHERE key = ?", (key,))
        self._conn.commit()
