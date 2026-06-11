"""主窗口 — 菜单栏、工具栏、状态栏、中央布局."""

from PySide6.QtCore import QTimer, Signal
from PySide6.QtGui import QAction, QCloseEvent, QKeySequence
from PySide6.QtWidgets import (
    QMainWindow,
    QMessageBox,
    QStatusBar,
    QToolBar,
)

from password_manager.models.account import Account
from password_manager.persistence.database import Database
from password_manager.services.account_service import AccountService
from password_manager.services.backup_service import BackupService
from password_manager.services.category_service import CategoryService
from password_manager.services.clipboard_service import ClipboardService
from password_manager.services.session_service import SessionService
from password_manager.ui.account_form import AccountFormDialog
from password_manager.ui.account_list import AccountListView
from password_manager.ui.backup_dialog import BackupRestoreDialog
from password_manager.ui.category_mgr import CategoryManagerDialog
from password_manager.ui.settings_dialog import SettingsDialog
from password_manager.utils.constants import APP_NAME, SESSION_IDLE_CHECK_MS


class MainWindow(QMainWindow):
    """密码管理器主窗口."""

    lock_requested = Signal()

    def __init__(
        self,
        db: Database,
        session: SessionService,
        account_service: AccountService,
        category_service: CategoryService,
        backup_service: BackupService,
        clipboard_service: ClipboardService,
    ) -> None:
        super().__init__()
        self._db = db
        self._session = session
        self._account_service = account_service
        self._category_service = category_service
        self._backup_service = backup_service
        self._clipboard_service = clipboard_service

        self.setWindowTitle(APP_NAME)
        self.resize(900, 600)
        self.setMinimumSize(600, 400)

        self._setup_central()
        self._setup_menu()
        self._setup_toolbar()
        self._setup_statusbar()
        self._setup_idle_timer()

        self._refresh()

    # ---- UI 搭建 ----

    def _setup_central(self) -> None:
        self._account_list = AccountListView(
            categories=self._category_service.get_all(),
        )
        self._account_list.add_requested.connect(self._on_add)
        self._account_list.edit_requested.connect(self._on_edit)
        self._account_list.delete_requested.connect(self._on_delete)
        self._account_list.copy_account.connect(self._on_copy_account)
        self._account_list.copy_password.connect(self._on_copy_password)
        self._account_list.refresh_requested.connect(self._refresh)
        self.setCentralWidget(self._account_list)

    def _setup_menu(self) -> None:
        menu_bar = self.menuBar()

        # 文件
        file_menu = menu_bar.addMenu("文件(&F)")
        file_menu.addAction(self._action("新增账号", "Ctrl+N", self._on_add))
        file_menu.addSeparator()
        file_menu.addAction(self._action("备份与恢复", "", self._on_backup))
        file_menu.addAction(self._action("分类管理", "", self._on_manage_categories))
        file_menu.addSeparator()
        file_menu.addAction(self._action("锁定", "Ctrl+L", self._on_lock))
        file_menu.addAction(self._action("退出", "Ctrl+Q", self.close))

        # 编辑
        edit_menu = menu_bar.addMenu("编辑(&E)")
        edit_menu.addAction(self._action("设置", "", self._on_settings))

        # 帮助
        help_menu = menu_bar.addMenu("帮助(&H)")
        help_menu.addAction(self._action("关于", "", self._on_about))

    def _setup_toolbar(self) -> None:
        toolbar = QToolBar("工具栏")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)

        add_action = QAction("➕ 新增", self)
        add_action.triggered.connect(self._on_add)
        toolbar.addAction(add_action)

        toolbar.addSeparator()

        lock_action = QAction("🔒 锁定", self)
        lock_action.triggered.connect(self._on_lock)
        toolbar.addAction(lock_action)

        backup_action = QAction("💾 备份", self)
        backup_action.triggered.connect(self._on_backup)
        toolbar.addAction(backup_action)

        toolbar.addSeparator()

        settings_action = QAction("⚙ 设置", self)
        settings_action.triggered.connect(self._on_settings)
        toolbar.addAction(settings_action)

    def _setup_statusbar(self) -> None:
        self._statusbar = QStatusBar()
        self.setStatusBar(self._statusbar)
        self._statusbar.showMessage("欢迎使用 Password Manager")

    def _setup_idle_timer(self) -> None:
        """空闲超时自动锁定定时器."""
        self._idle_timer = QTimer()
        self._idle_timer.setInterval(SESSION_IDLE_CHECK_MS)
        self._idle_timer.timeout.connect(self._check_idle)
        self._idle_timer.start()

    # ---- 辅助 ----

    def _action(self, text: str, shortcut: str, slot: object) -> QAction:
        action = QAction(text, self)
        if shortcut:
            action.setShortcut(QKeySequence(shortcut))
        action.triggered.connect(slot)
        return action

    def _get_selected_category_id(self) -> int:
        """当前无分类筛选，返回 0 代表全部。后续可扩展分类筛选。"""
        return 0

    # ---- 数据刷新 ----

    def _refresh(self) -> None:
        accounts = self._account_service.get_all()
        categories = self._category_service.get_all()
        self._account_list.set_accounts(accounts, categories)
        self._statusbar.showMessage(f"共 {len(accounts)} 条密码记录")

    # ---- 槽函数 ----

    def _on_add(self) -> None:
        self._session.touch_activity()
        categories = self._category_service.get_all()
        if not categories:
            QMessageBox.warning(self, "错误", "没有可用的分类")
            return

        dlg = AccountFormDialog(categories, parent=self)
        if dlg.exec() == AccountFormDialog.DialogCode.Accepted:
            try:
                account = dlg.get_account()
                self._account_service.create(account)
                self._refresh()
                self._statusbar.showMessage(f"「{account.name}」已保存")
            except Exception as e:
                QMessageBox.critical(self, "错误", str(e))

    def _on_edit(self, account: Account) -> None:
        self._session.touch_activity()
        categories = self._category_service.get_all()
        dlg = AccountFormDialog(categories, account=account, parent=self)
        if dlg.exec() == AccountFormDialog.DialogCode.Accepted:
            try:
                updated = dlg.get_account()
                self._account_service.update(updated)
                self._refresh()
                self._statusbar.showMessage(f"「{updated.name}」已更新")
            except Exception as e:
                QMessageBox.critical(self, "错误", str(e))

    def _on_delete(self, account: Account) -> None:
        self._session.touch_activity()
        reply = QMessageBox.question(
            self,
            "确认删除",
            f"确定要删除「{account.name}」吗？\n此操作不可恢复。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            if account.id is not None:
                self._account_service.delete(account.id)
            self._refresh()
            self._statusbar.showMessage(f"「{account.name}」已删除")

    def _on_copy_account(self, account: Account) -> None:
        self._session.touch_activity()
        self._clipboard_service.copy(account.account)
        self._statusbar.showMessage(f"「{account.name}」的账号已复制到剪贴板")

    def _on_copy_password(self, account: Account) -> None:
        self._session.touch_activity()
        self._clipboard_service.copy(str(account.password))
        self._statusbar.showMessage(f"「{account.name}」的密码已复制到剪贴板（15秒后自动清空）")

    def _on_backup(self) -> None:
        self._session.touch_activity()
        dlg = BackupRestoreDialog(self._backup_service, self)
        if dlg.exec() == BackupRestoreDialog.DialogCode.Accepted:
            self._refresh()

    def _on_manage_categories(self) -> None:
        self._session.touch_activity()
        dlg = CategoryManagerDialog(self._category_service, self)
        if dlg.exec() == CategoryManagerDialog.DialogCode.Accepted:
            self._refresh()

    def _on_settings(self) -> None:
        self._session.touch_activity()
        dlg = SettingsDialog(
            self._db, self._session, self._account_service, self
        )
        dlg.exec()

    def _on_lock(self) -> None:
        self._session.lock()
        self.hide()
        self.lock_requested.emit()

    def _on_about(self) -> None:
        from password_manager import __version__
        QMessageBox.about(
            self,
            "关于",
            f"<h2>{APP_NAME}</h2>"
            f"<p>版本: {__version__}</p>"
            f"<p>本地离线密码管理器</p>"
            f"<p>所有数据仅存储在本地，全程无网络请求。</p>"
            f"<p>加密标准: AES-256-GCM + Argon2id</p>",
        )

    def _check_idle(self) -> None:
        if self._session.is_idle_timeout():
            self._on_lock()

    def closeEvent(self, event: QCloseEvent) -> None:
        self._session.lock()
        super().closeEvent(event)
