"""备份恢复服务单元测试."""

from pathlib import Path

from password_manager.models.account import Account
from password_manager.persistence.account_repo import AccountRepo
from password_manager.persistence.database import Database
from password_manager.services.backup_service import BackupService
from password_manager.services.crypto_service import CryptoService
from password_manager.services.session_service import SessionService
from password_manager.utils.constants import BACKUP_MAGIC


class TestBackupService:
    """BackupService 单元测试."""

    def test_export_import_roundtrip(
        self, db: Database, session: SessionService, tmp_path: Path,
    ) -> None:
        # 准备数据
        repo = AccountRepo(db.get_connection())
        repo.insert(Account(name="Site1", account="user1",
                     password=CryptoService.encrypt_password(session.derived_key, "pass1"),
                     category_id=1))
        repo.insert(Account(name="Site2", account="user2",
                     password=CryptoService.encrypt_password(session.derived_key, "pass2"),
                     category_id=2))

        backup_service = BackupService(db, session)
        backup_path = tmp_path / "test.pmbak"

        # 导出
        backup_service.export_all(backup_path)
        assert backup_path.exists()
        raw = backup_path.read_bytes()
        assert raw[:4] == BACKUP_MAGIC

        # 删除本地所有数据
        for acct in repo.get_all():
            repo.delete(acct.id)
        assert repo.count() == 0

        # 恢复
        count = backup_service.restore(backup_path)
        assert count == 2

        # 验证
        restored = repo.get_all()
        names = {a.name for a in restored}
        assert names == {"Site1", "Site2"}

    def test_export_encrypts_data(
        self, db: Database, session: SessionService, tmp_path: Path,
    ) -> None:
        repo = AccountRepo(db.get_connection())
        repo.insert(Account(name="X", password=b"secret_blob", category_id=1))

        backup_service = BackupService(db, session)
        backup_path = tmp_path / "encrypted.pmbak"
        backup_service.export_all(backup_path)

        raw = backup_path.read_bytes()
        # 除了魔数 + 版本头，剩余部分不应包含明文
        payload = raw[6:]
        assert b"secret_blob" not in payload

    def test_restore_duplicate_skip(
        self, db: Database, session: SessionService, tmp_path: Path,
    ) -> None:
        repo = AccountRepo(db.get_connection())
        repo.insert(Account(name="Site1", account="user1",
                     password=CryptoService.encrypt_password(session.derived_key, "pw1"),
                     category_id=1))

        backup_service = BackupService(db, session)
        backup_path = tmp_path / "test.pmbak"
        backup_service.export_all(backup_path)

        # 恢复 → 不会重复导入
        count = backup_service.restore(backup_path)
        assert count == 0  # 全部已存在
