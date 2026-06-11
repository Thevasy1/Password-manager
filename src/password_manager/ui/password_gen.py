"""随机密码生成器组件."""

import secrets
import string

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QProgressBar,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from password_manager.models.password_policy import PasswordPolicy


class PasswordGeneratorWidget(QDialog):
    """内嵌密码生成器弹窗."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("随机密码生成器")
        self.setMinimumSize(440, 380)
        self.setWindowFlags(
            self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint
        )
        self._setup_ui()
        self._generate()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout()
        layout.setSpacing(10)

        # 生成结果展示
        self._result_input = QLineEdit()
        self._result_input.setReadOnly(True)
        self._result_input.setObjectName("password-result")
        layout.addWidget(self._result_input)

        # 密码强度指示条
        self._strength_bar = QProgressBar()
        self._strength_bar.setRange(0, 100)
        self._strength_bar.setTextVisible(True)
        layout.addWidget(self._strength_bar)

        # 长度
        len_layout = QHBoxLayout()
        len_layout.addWidget(QLabel("密码长度:"))
        self._len_spin = QSpinBox()
        self._len_spin.setRange(4, 128)
        self._len_spin.setValue(16)
        self._len_spin.valueChanged.connect(self._generate)
        len_layout.addWidget(self._len_spin)
        len_layout.addStretch()
        layout.addLayout(len_layout)

        # 字符集选项
        self._chk_upper = QCheckBox("大写字母 A-Z")
        self._chk_upper.setChecked(True)
        self._chk_upper.stateChanged.connect(self._generate)
        layout.addWidget(self._chk_upper)

        self._chk_lower = QCheckBox("小写字母 a-z")
        self._chk_lower.setChecked(True)
        self._chk_lower.stateChanged.connect(self._generate)
        layout.addWidget(self._chk_lower)

        self._chk_digits = QCheckBox("数字 0-9")
        self._chk_digits.setChecked(True)
        self._chk_digits.stateChanged.connect(self._generate)
        layout.addWidget(self._chk_digits)

        self._chk_symbols = QCheckBox("特殊符号 !@#$...")
        self._chk_symbols.setChecked(True)
        self._chk_symbols.stateChanged.connect(self._generate)
        layout.addWidget(self._chk_symbols)

        # 操作按钮
        btn_layout = QHBoxLayout()
        regen_btn = QPushButton("🔄 重新生成")
        regen_btn.clicked.connect(self._generate)
        btn_layout.addWidget(regen_btn)

        copy_btn = QPushButton("📋 复制密码")
        copy_btn.clicked.connect(self._copy)
        btn_layout.addWidget(copy_btn)

        use_btn = QPushButton("✅ 使用此密码")
        use_btn.clicked.connect(self._use)
        btn_layout.addWidget(use_btn)
        layout.addLayout(btn_layout)

        self.setLayout(layout)

    def _get_policy(self) -> PasswordPolicy:
        return PasswordPolicy(
            length=self._len_spin.value(),
            use_upper=self._chk_upper.isChecked(),
            use_lower=self._chk_lower.isChecked(),
            use_digits=self._chk_digits.isChecked(),
            use_symbols=self._chk_symbols.isChecked(),
        )

    def _generate(self) -> None:
        """根据当前策略生成密码."""
        policy = self._get_policy()

        charset = ""
        required: list[str] = []
        if policy.use_upper:
            charset += string.ascii_uppercase
            required.append(secrets.choice(string.ascii_uppercase))
        if policy.use_lower:
            charset += string.ascii_lowercase
            required.append(secrets.choice(string.ascii_lowercase))
        if policy.use_digits:
            charset += string.digits
            required.append(secrets.choice(string.digits))
        if policy.use_symbols:
            charset += "!@#$%^&*()-_=+[]{}|;:,.<>?/`~"
            required.append(secrets.choice("!@#$%^&*()-_=+[]{}|;:,.<>?/`~"))

        if not charset:
            self._result_input.setText("请至少选择一种字符集")
            return

        remaining = policy.length - len(required)
        if remaining < 0:
            remaining = 0
        rest = [secrets.choice(charset) for _ in range(remaining)]

        chars = required + rest
        # 打乱顺序（secrets 没有 shuffle，用 sorted + random key）
        chars.sort(key=lambda _: secrets.randbits(16))
        password = "".join(chars)

        self._result_input.setText(password)
        self._update_strength(password, policy)

    def _update_strength(self, password: str, policy: PasswordPolicy) -> None:
        """更新密码强度指示条."""
        length = len(password)

        # 估算熵
        charset_size = 0
        if policy.use_upper:
            charset_size += 26
        if policy.use_lower:
            charset_size += 26
        if policy.use_digits:
            charset_size += 10
        if policy.use_symbols:
            charset_size += 32

        if charset_size == 0:
            self._strength_bar.setValue(0)
            self._strength_bar.setFormat("无字符集")
            return

        import math
        entropy = length * math.log2(charset_size)

        if entropy < 40:
            self._strength_bar.setValue(25)
            self._strength_bar.setFormat("弱")
            self._strength_bar.setProperty("strength", "weak")
        elif entropy < 60:
            self._strength_bar.setValue(50)
            self._strength_bar.setFormat("一般")
            self._strength_bar.setProperty("strength", "medium")
        elif entropy < 80:
            self._strength_bar.setValue(75)
            self._strength_bar.setFormat("强")
            self._strength_bar.setProperty("strength", "strong")
        else:
            self._strength_bar.setValue(100)
            self._strength_bar.setFormat("非常强")
            self._strength_bar.setProperty("strength", "very-strong")
        self._strength_bar.style().unpolish(self._strength_bar)
        self._strength_bar.style().polish(self._strength_bar)

    def _copy(self) -> None:
        clipboard = QApplication.clipboard()
        if clipboard is not None:
            clipboard.setText(self._result_input.text())

    def _use(self) -> None:
        """选中当前密码并关闭弹窗."""
        self.accept()

    def get_password(self) -> str:
        """返回当前生成的密码."""
        return self._result_input.text()
