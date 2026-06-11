"""账号列表视图 — 搜索栏 + QTableWidget + 右键菜单 + 快捷键."""

from PySide6.QtCore import QModelIndex, QPoint, Qt, Signal
from PySide6.QtGui import QAction, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QAbstractItemView,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMenu,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from password_manager.models.account import Account
from password_manager.models.category import Category


class AccountListView(QWidget):
    """账号主列表视图.

    Signals:
        account_selected: 选中某条账号时发出。
        add_requested: 用户请求新增账号。
        edit_requested: 用户请求编辑账号。
        delete_requested: 用户请求删除账号。
        copy_account: 请求复制账号名。
        copy_password: 请求复制密码。
        refresh_requested: 请求刷新列表。
    """

    account_selected = Signal(object)  # Account | None
    add_requested = Signal()
    edit_requested = Signal(Account)
    delete_requested = Signal(Account)
    copy_account = Signal(Account)
    copy_password = Signal(Account)
    refresh_requested = Signal()

    def __init__(
        self,
        categories: list[Category],
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._categories = categories
        self._accounts: list[Account] = []
        self._filtered: list[Account] = []

        self._setup_ui()
        self._setup_shortcuts()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        # 搜索栏
        search_layout = QHBoxLayout()
        self._search_input = QLineEdit()
        self._search_input.setPlaceholderText("🔍 搜索账号名称、用户名或备注…")
        self._search_input.textChanged.connect(self._on_search)
        search_layout.addWidget(self._search_input)
        layout.addLayout(search_layout)

        # 表格
        self._table = QTableWidget()
        self._table.setColumnCount(4)
        self._table.setHorizontalHeaderLabels(["名称", "账号", "分类", "修改时间"])
        self._table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self._table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._table.setAlternatingRowColors(True)
        self._table.verticalHeader().setVisible(False)
        self._table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._table.customContextMenuRequested.connect(self._on_context_menu)
        self._table.doubleClicked.connect(self._on_double_click)

        # 列宽比例
        header = self._table.horizontalHeader()
        header.setStretchLastSection(True)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)

        layout.addWidget(self._table)

        # 状态栏
        self._status_label = QLabel("")
        layout.addWidget(self._status_label)

        self.setLayout(layout)

    def _setup_shortcuts(self) -> None:
        """设置键盘快捷键."""
        # Ctrl+F: 聚焦搜索框
        QShortcut(QKeySequence("Ctrl+F"), self).activated.connect(
            lambda: self._search_input.setFocus()
        )
        # Ctrl+N: 新增
        QShortcut(QKeySequence("Ctrl+N"), self).activated.connect(
            self.add_requested.emit
        )
        # Delete: 删除选中
        QShortcut(QKeySequence("Delete"), self).activated.connect(self._on_delete_current)

    # ---- 公共方法 ----

    def set_accounts(self, accounts: list[Account], categories: list[Category]) -> None:
        """替换全部账号数据."""
        self._accounts = accounts
        self._categories = categories
        self._apply_filter()

    def _apply_filter(self) -> None:
        keyword = self._search_input.text().strip().lower()
        if keyword:
            self._filtered = [
                a for a in self._accounts
                if keyword in a.name.lower()
                or keyword in a.account.lower()
                or keyword in a.notes.lower()
            ]
        else:
            self._filtered = list(self._accounts)
        self._render()

    def _render(self) -> None:
        """渲染表格."""
        self._table.setRowCount(0)
        self._table.setRowCount(len(self._filtered))

        cat_map = {c.id: c.name for c in self._categories}

        for row, acct in enumerate(self._filtered):
            self._table.setItem(row, 0, QTableWidgetItem(acct.name))
            self._table.setItem(row, 1, QTableWidgetItem(acct.account))
            self._table.setItem(
                row, 2,
                QTableWidgetItem(cat_map.get(acct.category_id, "未知")),
            )
            self._table.setItem(row, 3, QTableWidgetItem(acct.updated_at))

        self._status_label.setText(f"共 {len(self._filtered)} 条记录")

    # ---- 事件 ----

    def _on_search(self) -> None:
        self._apply_filter()

    def _on_double_click(self, index: QModelIndex) -> None:
        if index.isValid():
            acct = self._filtered[index.row()]
            self.edit_requested.emit(acct)

    def _on_context_menu(self, pos: QPoint) -> None:
        item = self._table.itemAt(pos)
        if item is None:
            return

        row = item.row()
        acct = self._filtered[row]

        menu = QMenu(self)

        copy_name_action = QAction("📋 复制账号名", self)
        copy_name_action.triggered.connect(lambda: self.copy_account.emit(acct))
        menu.addAction(copy_name_action)

        copy_pw_action = QAction("📋 复制密码", self)
        copy_pw_action.triggered.connect(lambda: self.copy_password.emit(acct))
        menu.addAction(copy_pw_action)

        menu.addSeparator()

        edit_action = QAction("✏️ 编辑", self)
        edit_action.triggered.connect(lambda: self.edit_requested.emit(acct))
        menu.addAction(edit_action)

        del_action = QAction("🗑 删除", self)
        del_action.triggered.connect(lambda: self.delete_requested.emit(acct))
        menu.addAction(del_action)

        menu.exec_(self._table.viewport().mapToGlobal(pos))

    def _on_delete_current(self) -> None:
        current = self._table.currentRow()
        if current >= 0:
            self.delete_requested.emit(self._filtered[current])
