"""pytest 共享 fixtures."""

import sqlite3
import tempfile
from pathlib import Path

import pytest

from password_manager.persistence.account_repo import AccountRepo
from password_manager.persistence.category_repo import CategoryRepo
from password_manager.persistence.config_repo import ConfigRepo
from password_manager.persistence.database import Database
from password_manager.services.crypto_service import CryptoService
from password_manager.services.session_service import SessionService


@pytest.fixture
def temp_db_path() -> Path:
    """临时数据库文件路径（cleanup 时确保关闭连接）."""
    tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
    path = Path(tmp.name)
    tmp.close()
    path.unlink(missing_ok=True)
    yield path
    # 确保删除前文件未被占用
    path.unlink(missing_ok=True)


@pytest.fixture
def db(temp_db_path: Path) -> Database:
    """已初始化的临时数据库."""
    db = Database(temp_db_path)
    db.initialize()
    yield db
    db.close()


@pytest.fixture
def conn(db: Database) -> sqlite3.Connection:
    """数据库连接（从持久连接获取）."""
    return db.get_connection()


@pytest.fixture
def category_repo(db: Database) -> CategoryRepo:
    """分类仓库."""
    return CategoryRepo(db.get_connection())


@pytest.fixture
def account_repo(db: Database) -> AccountRepo:
    """账号仓库."""
    return AccountRepo(db.get_connection())


@pytest.fixture
def config_repo(db: Database) -> ConfigRepo:
    """配置仓库."""
    return ConfigRepo(db.get_connection())


@pytest.fixture
def crypto() -> type[CryptoService]:
    """加密服务类引用."""
    return CryptoService


@pytest.fixture
def session() -> SessionService:
    """已解锁的会话."""
    s = SessionService()
    key = CryptoService.derive_key("test_master_password", CryptoService.generate_salt())
    s.unlock(key)
    return s
