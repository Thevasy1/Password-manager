"""剪贴板服务 — 设置剪贴板 + QTimer 自动清空."""

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication

from password_manager.utils.constants import CLIPBOARD_CLEAR_DELAY_MS


class ClipboardService:
    """管理系统剪贴板，支持定时自动清空以保护隐私."""

    def __init__(self) -> None:
        self._clear_timer = QTimer()
        self._clear_timer.setSingleShot(True)
        self._clear_timer.timeout.connect(self._clear_clipboard)

    def copy(self, text: str) -> None:
        """复制文本到剪贴板，并设置定时清空."""
        clipboard = QApplication.clipboard()
        if clipboard is None:
            return
        clipboard.setText(text)
        self._clear_timer.start(CLIPBOARD_CLEAR_DELAY_MS)

    def cancel_clear(self) -> None:
        """取消定时清空（如用户立即粘贴后无需清空）."""
        self._clear_timer.stop()

    @staticmethod
    def _clear_clipboard() -> None:
        """清空剪贴板."""
        clipboard = QApplication.clipboard()
        if clipboard is not None:
            clipboard.clear()
