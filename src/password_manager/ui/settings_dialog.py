"""设置弹窗 — 自动锁定超时、修改主密码."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from password_manager.persistence.config_repo import ConfigRepo
from password_manager.persistence.database import Database
from password_manager.services.account_service import AccountService
from password_manager.services.crypto_service import CryptoService
from password_manager.services.session_service import SessionService
from password_manager.ui.theme import ThemeManager


class SettingsDialog(QDialog):
    """应用设置弹窗."""

    def __init__(
        self,
        db: Database,
        session: SessionService,
        account_service: AccountService,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._db = db
        self._session = session
        self._account_service = account_service

        self.setWindowTitle("设置")
        self.setMinimumSize(400, 320)
        self.setWindowFlags(
            self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint
        )

        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout()

        # 自动锁定超时
        form = QFormLayout()
        self._timeout_spin = QSpinBox()
        self._timeout_spin.setRange(1, 60)
        self._timeout_spin.setSuffix(" 分钟")
        self._timeout_spin.setValue(self._session.auto_lock_minutes)
        self._timeout_spin.valueChanged.connect(
            lambda v: setattr(self._session, "auto_lock_minutes", v)
        )
        form.addRow("自动锁定超时:", self._timeout_spin)

        # 主题切换
        self._theme_checkbox = QCheckBox("使用浅色主题")
        theme = ThemeManager.instance()
        self._theme_checkbox.setChecked(not theme.is_dark)
        self._theme_checkbox.stateChanged.connect(self._on_theme_toggle)
        form.addRow("主题:", self._theme_checkbox)

        layout.addLayout(form)

        # 修改主密码按钮
        change_btn = QPushButton("🔑 修改主密码")
        change_btn.clicked.connect(self._change_master_password)
        layout.addWidget(change_btn)

        # 提示
        hint = QLabel(
            "修改主密码将用新密码重新加密所有存储的密码数据。\n此操作不可撤销，请妥善保管新密码。"
        )
        hint.setWordWrap(True)
        hint.setObjectName("hint")
        layout.addWidget(hint)

        layout.addStretch()

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)

        self.setLayout(layout)

    def _on_theme_toggle(self, _state: int) -> None:
        """切换深色/浅色主题."""
        ThemeManager.instance().toggle()

    def _change_master_password(self) -> None:
        from PySide6.QtWidgets import QInputDialog

        old_pw, ok1 = QInputDialog.getText(
            self, "修改主密码", "请输入当前主密码:",
            echo=QLineEdit.EchoMode.Password,
        )
        if not ok1 or not old_pw:
            return

        # 验证旧密码
        cfg = ConfigRepo(self._db.get_connection())
        salt = bytes.fromhex(cfg.get("crypto_salt") or "")
        verify_blob = bytes.fromhex(cfg.get("crypto_verify") or "")
        old_key = CryptoService.derive_key(old_pw, salt)

        if not CryptoService.verify_key(old_key, verify_blob):
            QMessageBox.warning(self, "错误", "当前密码错误")
            return

        # 输入新密码
        new_pw, ok2 = QInputDialog.getText(
            self, "修改主密码", "请输入新主密码（至少 6 位）:",
            echo=QLineEdit.EchoMode.Password,
        )
        if not ok2 or not new_pw:
            return

        if len(new_pw) < 6:
            QMessageBox.warning(self, "错误", "新密码至少需要 6 位")
            return

        confirm, ok3 = QInputDialog.getText(
            self, "修改主密码", "再次输入新密码确认:",
            echo=QLineEdit.EchoMode.Password,
        )
        if not ok3 or new_pw != confirm:
            QMessageBox.warning(self, "错误", "两次输入不一致")
            return

        # 用旧密钥解密所有密码，用新密钥重新加密
        try:
            accounts = self._account_service.get_all()
            new_salt = CryptoService.generate_salt()
            new_key = CryptoService.derive_key(new_pw, new_salt)
            new_verify = CryptoService.create_verification_blob(new_key)

            for acct in accounts:
                # 密码已由 account_service 解密为明文，直接用新密钥加密
                assert isinstance(acct.password, str), "Decrypted password must be str"
                acct.password = CryptoService.encrypt_password(new_key, acct.password)
                self._account_service.update(acct)

            cfg.set("crypto_salt", new_salt.hex())
            cfg.set("crypto_verify", new_verify.hex())

            # 更新会话密钥
            self._session.unlock(new_key)

            QMessageBox.information(self, "成功", "主密码已修改")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"修改失败: {e}")
