"""锁定界面 — 主密码输入、首次设置/解锁模式."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QDialog,
    QFormLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from password_manager.persistence.config_repo import ConfigRepo
from password_manager.persistence.database import Database
from password_manager.services.crypto_service import CryptoService
from password_manager.services.session_service import SessionService
from password_manager.utils.constants import APP_NAME

# config 表中的 key
CONFIG_KEY_SALT = "crypto_salt"
CONFIG_KEY_VERIFY = "crypto_verify"


class LockScreen(QDialog):
    """应用锁定/解锁对话框.

    首次运行时进入"首次设置"模式，之后为"解锁"模式。
    """

    unlocked = Signal(bytes)  # 发送派生密钥

    def __init__(
        self,
        db: Database,
        session: SessionService,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._db = db
        self._session = session

        self.setWindowTitle(f"{APP_NAME} — 解锁")
        self.setFixedSize(420, 280)
        self.setWindowFlags(
            self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint
        )

        self._is_first_run = self._check_first_run()
        self._setup_ui()

    # ---- UI ----

    def _setup_ui(self) -> None:
        layout = QVBoxLayout()
        layout.setSpacing(12)

        # 标题
        title = QLabel("🔒 设置主密码" if self._is_first_run else "🔒 请输入主密码")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setObjectName("title")
        layout.addWidget(title)

        hint = QLabel(
            "请设置一个强密码来保护你的数据（至少 6 位）"
            if self._is_first_run
            else "输入主密码以解锁你的密码库"
        )
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint.setWordWrap(True)
        hint.setObjectName("hint")
        layout.addWidget(hint)

        # 密码输入
        form = QFormLayout()
        self._pw_input = QLineEdit()
        self._pw_input.setEchoMode(QLineEdit.EchoMode.Password)
        self._pw_input.setPlaceholderText("主密码")
        form.addRow("主密码:", self._pw_input)

        if self._is_first_run:
            self._pw_confirm = QLineEdit()
            self._pw_confirm.setEchoMode(QLineEdit.EchoMode.Password)
            self._pw_confirm.setPlaceholderText("再次输入确认")
            form.addRow("确认密码:", self._pw_confirm)

        layout.addLayout(form)

        # 按钮
        self._btn = QPushButton("设置密码" if self._is_first_run else "解锁")
        self._btn.setObjectName("primary")
        self._btn.clicked.connect(self._on_click)
        layout.addWidget(self._btn)

        self.setLayout(layout)

        # 输入框焦点 + 回车触发
        self._pw_input.setFocus()
        self._pw_input.returnPressed.connect(self._btn.click)

    # ---- 逻辑 ----

    def _check_first_run(self) -> bool:
        """检查是否为首次运行（无 salt + verify 配置）."""
        cfg = ConfigRepo(self._db.get_connection())
        return cfg.get(CONFIG_KEY_SALT) is None

    def _on_click(self) -> None:
        password = self._pw_input.text()

        if len(password) < 6:
            QMessageBox.warning(self, "错误", "主密码至少需要 6 位字符")
            return

        if self._is_first_run:
            if password != self._pw_confirm.text():
                QMessageBox.warning(self, "错误", "两次输入的密码不一致")
                return
            self._do_first_setup(password)
        else:
            self._do_unlock(password)

    def _do_first_setup(self, password: str) -> None:
        """首次设置：派生密钥、保存盐值和验证 BLOB."""
        salt = CryptoService.generate_salt()
        key = CryptoService.derive_key(password, salt)
        verify_blob = CryptoService.create_verification_blob(key)

        cfg = ConfigRepo(self._db.get_connection())
        cfg.set(CONFIG_KEY_SALT, salt.hex())
        cfg.set(CONFIG_KEY_VERIFY, verify_blob.hex())

        self._finish(key)

    def _do_unlock(self, password: str) -> None:
        """解锁：读取盐值、派生密钥、验证."""
        cfg = ConfigRepo(self._db.get_connection())
        salt_hex = cfg.get(CONFIG_KEY_SALT)
        verify_hex = cfg.get(CONFIG_KEY_VERIFY)

        if salt_hex is None or verify_hex is None:
            QMessageBox.critical(self, "错误", "数据损坏：缺少加密配置")
            return

        salt = bytes.fromhex(salt_hex)
        verify_blob = bytes.fromhex(verify_hex)
        key = CryptoService.derive_key(password, salt)

        if not CryptoService.verify_key(key, verify_blob):
            QMessageBox.warning(self, "错误", "主密码错误，请重试")
            self._pw_input.clear()
            self._pw_input.setFocus()
            return

        self._finish(key)

    def _finish(self, key: bytes) -> None:
        """解锁成功."""
        self._session.unlock(key)
        self.unlocked.emit(key)
        self.accept()
