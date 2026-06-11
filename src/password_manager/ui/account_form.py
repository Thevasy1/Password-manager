"""账号编辑弹窗 — 新增/修改表单 + 密码生成器触发."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from password_manager.models.account import Account
from password_manager.models.category import Category
from password_manager.ui.password_gen import PasswordGeneratorWidget


class AccountFormDialog(QDialog):
    """新增/编辑账号弹窗.

    Args:
        categories: 可选分类列表。
        account: 编辑时传入已有账号，新增时为 None。
        parent: 父窗口。
    """

    def __init__(
        self,
        categories: list[Category],
        account: Account | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._categories = categories
        self._account = account
        self._is_edit = account is not None

        self.setWindowTitle("编辑账号" if self._is_edit else "新增账号")
        self.setMinimumSize(450, 400)
        self.setWindowFlags(
            self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint
        )

        self._setup_ui()
        if self._account is not None:
            self._fill_form()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout()
        form = QFormLayout()
        form.setSpacing(8)

        # 名称
        self._name_input = QLineEdit()
        self._name_input.setPlaceholderText("如：GitHub、微信、校园网")
        form.addRow("名称 *:", self._name_input)

        # 账号
        self._account_input = QLineEdit()
        self._account_input.setPlaceholderText("用户名 / 邮箱 / 手机号")
        form.addRow("账号:", self._account_input)

        # 密码
        pw_layout = QHBoxLayout()
        self._pw_input = QLineEdit()
        self._pw_input.setEchoMode(QLineEdit.EchoMode.Password)
        self._pw_input.setPlaceholderText("输入或生成密码")
        pw_layout.addWidget(self._pw_input)

        show_pw_btn = QPushButton("👁")
        show_pw_btn.setFixedWidth(36)
        show_pw_btn.setCheckable(True)
        show_pw_btn.toggled.connect(self._toggle_password_visibility)
        pw_layout.addWidget(show_pw_btn)

        gen_btn = QPushButton("🎲 生成")
        gen_btn.clicked.connect(self._open_generator)
        pw_layout.addWidget(gen_btn)
        form.addRow("密码 *:", pw_layout)

        # 分类
        self._category_combo = QComboBox()
        for cat in self._categories:
            self._category_combo.addItem(cat.name, cat.id)
        form.addRow("分类:", self._category_combo)

        # 备注
        self._notes_input = QTextEdit()
        self._notes_input.setPlaceholderText("备注信息…")
        self._notes_input.setMaximumHeight(80)
        form.addRow("备注:", self._notes_input)

        layout.addLayout(form)

        # 按钮
        btn_layout = QHBoxLayout()
        save_btn = QPushButton("💾 保存")
        save_btn.setObjectName("primary")
        save_btn.clicked.connect(self._on_save)
        btn_layout.addStretch()
        btn_layout.addWidget(save_btn)

        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def _fill_form(self) -> None:
        assert self._account is not None
        self._name_input.setText(self._account.name)
        self._account_input.setText(self._account.account)
        self._pw_input.setText(str(self._account.password))
        self._notes_input.setPlainText(self._account.notes)
        idx = self._category_combo.findData(self._account.category_id)
        if idx >= 0:
            self._category_combo.setCurrentIndex(idx)

    def _toggle_password_visibility(self, checked: bool) -> None:
        mode = QLineEdit.EchoMode.Normal if checked else QLineEdit.EchoMode.Password
        self._pw_input.setEchoMode(mode)

    def _open_generator(self) -> None:
        dlg = PasswordGeneratorWidget(self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self._pw_input.setText(dlg.get_password())

    def _on_save(self) -> None:
        name = self._name_input.text().strip()
        password = self._pw_input.text()

        if not name:
            QMessageBox.warning(self, "错误", "名称不能为空")
            return
        if not password:
            QMessageBox.warning(self, "错误", "密码不能为空")
            return

        self.accept()

    def get_account(self) -> Account:
        """返回表单中填写/修改后的 Account 对象."""
        if self._account is not None:
            self._account.name = self._name_input.text().strip()
            self._account.account = self._account_input.text().strip()
            self._account.password = self._pw_input.text()
            self._account.notes = self._notes_input.toPlainText().strip()
            self._account.category_id = self._category_combo.currentData()
            return self._account

        return Account(
            name=self._name_input.text().strip(),
            account=self._account_input.text().strip(),
            password=self._pw_input.text(),
            notes=self._notes_input.toPlainText().strip(),
            category_id=self._category_combo.currentData(),
        )
