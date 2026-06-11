"""应用入口：QApplication 启动、DB 初始化、LockScreen → MainWindow 流程."""

import sys
from pathlib import Path
from typing import TYPE_CHECKING

from PySide6.QtWidgets import QApplication

from password_manager import __version__
from password_manager.persistence.database import get_db
from password_manager.services.session_service import SessionService
from password_manager.ui.lock_screen import LockScreen
from password_manager.ui.main_window import MainWindow
from password_manager.utils.constants import APP_NAME, APP_ORG, DB_FILENAME

if TYPE_CHECKING:
    from password_manager.persistence.database import Database
    from password_manager.services.account_service import AccountService
    from password_manager.services.backup_service import BackupService
    from password_manager.services.category_service import CategoryService
    from password_manager.services.clipboard_service import ClipboardService


def _create_services(
    db: "Database",
    session: SessionService,
) -> tuple["AccountService", "CategoryService", "BackupService", "ClipboardService"]:
    """创建所有业务服务实例."""
    from password_manager.services.account_service import AccountService
    from password_manager.services.backup_service import BackupService
    from password_manager.services.category_service import CategoryService
    from password_manager.services.clipboard_service import ClipboardService

    account_service = AccountService(db, session)
    category_service = CategoryService(db)
    backup_service = BackupService(db, session)
    clipboard_service = ClipboardService()

    return account_service, category_service, backup_service, clipboard_service


def main() -> None:
    """启动密码管理器应用."""
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(__version__)
    app.setOrganizationName(APP_ORG)

    # 加载 Obsidian 风格主题（默认深色）
    from password_manager.ui.theme import ThemeManager
    theme = ThemeManager.instance()
    theme.init(app)

    # 数据库初始化（默认在当前目录下）
    db_path = Path.cwd() / DB_FILENAME
    print(f"数据文件: {db_path}")
    db = get_db(db_path)

    # 会话管理
    session = SessionService()

    # 主窗口（初始隐藏，解锁后才显示）
    main_window: MainWindow | None = None

    def show_lock_screen() -> None:
        """显示锁定界面."""
        lock = LockScreen(db, session)

        def on_unlocked(_key: bytes) -> None:
            """解锁成功 → 显示主窗口."""
            nonlocal main_window

            svc = _create_services(db, session)
            account_svc, cat_svc, backup_svc, clipboard_svc = svc

            if main_window is None:
                main_window = MainWindow(
                    db, session,
                    account_svc, cat_svc, backup_svc, clipboard_svc,
                )
                main_window.lock_requested.connect(show_lock_screen)

            main_window.show()
            main_window.raise_()
            main_window.activateWindow()

        lock.unlocked.connect(on_unlocked)
        lock.exec()

        # 如果用户关闭了锁屏且未解锁，退出应用
        if session.is_locked and main_window is None:
            app.quit()

    # 启动 → 显示锁屏
    show_lock_screen()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
