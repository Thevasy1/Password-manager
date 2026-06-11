"""备份恢复服务 — 加密备份导出与导入."""

import json
from pathlib import Path
from typing import Any

from password_manager.models.account import Account
from password_manager.persistence.account_repo import AccountRepo
from password_manager.persistence.database import Database
from password_manager.services.crypto_service import CryptoService
from password_manager.services.session_service import SessionService
from password_manager.utils.constants import BACKUP_MAGIC, BACKUP_VERSION


class BackupService:
    """加密备份的导出与恢复.

    备份格式: [4字节魔数 PMBK][2字节版本][密文 BLOB]
    密文 BLOB 解密后是 JSON，包含所有账号记录（密码字段保持加密）。
    """

    def __init__(self, db: Database, session: SessionService) -> None:
        self._db = db
        self._session = session

    def export_all(self, output_path: Path) -> None:
        """导出所有账号到加密备份文件.

        Args:
            output_path: 备份文件路径（建议 .pmbak 后缀）。
        """
        repo = AccountRepo(self._db.get_connection())
        accounts = repo.get_all()

        data: list[dict[str, Any]] = []
        for acct in accounts:
            raw_pw = acct.password
            assert isinstance(raw_pw, bytes), "DB password must be bytes"
            data.append({
                "name": acct.name,
                "account": acct.account,
                "password": raw_pw.hex(),  # BLOB → 十六进制字符串
                "notes": acct.notes,
                "category_id": acct.category_id,
                "created_at": acct.created_at,
                "updated_at": acct.updated_at,
            })

        json_bytes = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
        encrypted = CryptoService.encrypt(self._session.derived_key, json_bytes)

        output_path.write_bytes(BACKUP_MAGIC + BACKUP_VERSION + encrypted)

    def restore(self, input_path: Path) -> int:
        """从加密备份文件恢复账号.

        Args:
            input_path: 备份文件路径。

        Returns:
            成功恢复的账号数。

        Raises:
            ValueError: 文件格式无效或解密失败。
        """
        raw = input_path.read_bytes()

        # 校验文件头
        if len(raw) < 6 or raw[:4] != BACKUP_MAGIC:
            raise ValueError("无效的备份文件格式")

        version = raw[4:6]
        if version != BACKUP_VERSION:
            raise ValueError(f"不支持的备份版本: {version!r}")

        encrypted = raw[6:]
        if not encrypted:
            raise ValueError("备份文件为空")

        # 解密
        try:
            json_bytes = CryptoService.decrypt(self._session.derived_key, encrypted)
        except Exception as e:
            raise ValueError(f"备份解密失败（主密码是否正确？）: {e}")

        records: list[dict[str, Any]] = json.loads(json_bytes.decode("utf-8"))

        repo = AccountRepo(self._db.get_connection())
        restored_count = 0

        for rec in records:
            password_bytes = bytes.fromhex(rec["password"])
            account = Account(
                name=rec["name"],
                account=rec.get("account", ""),
                password=password_bytes,
                notes=rec.get("notes", ""),
                category_id=rec.get("category_id", 1),
                created_at=rec.get("created_at", ""),
                updated_at=rec.get("updated_at", ""),
            )

            # 检查是否已存在（按 name + account）
            existing = repo.get_all()
            is_duplicate = any(
                e.name == account.name and e.account == account.account
                for e in existing
            )
            if not is_duplicate:
                repo.insert(account)
                restored_count += 1

        self._db.commit()
        return restored_count
