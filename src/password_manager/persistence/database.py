"""SQLite 数据库连接管理与建表."""

import sqlite3
from pathlib import Path

from password_manager.utils.constants import DB_FILENAME, SYSTEM_CATEGORIES


class Database:
    """SQLite 数据库管理器.

    维护一个持久连接，所有操作共享同一连接，避免锁冲突和高频连接开销。
    """

    def __init__(self, db_path: Path | None = None) -> None:
        """初始化数据库管理器.

        Args:
            db_path: 数据库文件路径，默认为当前目录下的 data.db。
        """
        self._db_path = db_path or Path.cwd() / DB_FILENAME
        self._conn: sqlite3.Connection | None = None

    @property
    def path(self) -> Path:
        """返回数据库文件路径."""
        return self._db_path

    def get_connection(self) -> sqlite3.Connection:
        """获取持久数据库连接（懒初始化，WAL 模式，外键开启，行工厂为 Row）."""
        if self._conn is None:
            self._conn = sqlite3.connect(str(self._db_path))
            self._conn.execute("PRAGMA journal_mode=WAL")
            self._conn.execute("PRAGMA foreign_keys=ON")
            self._conn.row_factory = sqlite3.Row
        return self._conn

    def commit(self) -> None:
        """手动提交事务."""
        if self._conn is not None:
            self._conn.commit()

    def close(self) -> None:
        """关闭数据库连接."""
        if self._conn is not None:
            self._conn.close()
            self._conn = None

    def initialize(self) -> None:
        """创建所有表并插入默认数据（幂等，已存在则跳过）."""
        conn = self.get_connection()
        self._create_tables(conn)
        self._seed_defaults(conn)
        conn.commit()

    def _create_tables(self, conn: sqlite3.Connection) -> None:
        """执行建表 SQL."""
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                is_system INTEGER NOT NULL DEFAULT 0,
                sort_order INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT (datetime('now','localtime'))
            );

            CREATE TABLE IF NOT EXISTS accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                account TEXT NOT NULL DEFAULT '',
                password BLOB NOT NULL,
                notes TEXT NOT NULL DEFAULT '',
                category_id INTEGER NOT NULL,
                created_at TEXT NOT NULL DEFAULT (datetime('now','localtime')),
                updated_at TEXT NOT NULL DEFAULT (datetime('now','localtime')),
                FOREIGN KEY (category_id) REFERENCES categories(id)
            );

            CREATE TABLE IF NOT EXISTS config (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
        """)

    def _seed_defaults(self, conn: sqlite3.Connection) -> None:
        """插入系统预设分类（如尚未插入）."""
        cursor = conn.execute("SELECT COUNT(*) FROM categories")
        count = cursor.fetchone()[0]
        if count == 0:
            for idx, cat_name in enumerate(SYSTEM_CATEGORIES):
                conn.execute(
                    "INSERT INTO categories (name, is_system, sort_order) VALUES (?, 1, ?)",
                    (cat_name, idx),
                )


def get_db(db_path: Path | None = None) -> Database:
    """工厂函数，创建并初始化数据库.

    Args:
        db_path: 数据库文件路径，留空则使用默认路径。

    Returns:
        已初始化的 Database 实例。
    """
    db = Database(db_path)
    db.initialize()
    return db
