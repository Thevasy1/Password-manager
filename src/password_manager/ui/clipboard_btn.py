"""剪贴板按钮 — 点击复制 + 定时清空 + 视觉反馈."""

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QPushButton


class ClipboardButton(QPushButton):
    """一键复制按钮，带"已复制"视觉反馈和自动清空.

    Args:
        text: 按钮显示文字。
        copy_text: 要复制的文本内容。
        parent: 父组件。
    """

    def __init__(
        self,
        text: str,
        copy_text: str,
        parent: QPushButton | None = None,
    ) -> None:
        super().__init__(text, parent)
        self._copy_text = copy_text
        self._original_text = text
        self._feedback_timer = QTimer()
        self._feedback_timer.setSingleShot(True)
        self._feedback_timer.timeout.connect(self._reset_text)
        self.clicked.connect(self._on_click)

    def _on_click(self) -> None:
        clipboard = QApplication.clipboard()
        if clipboard is not None:
            clipboard.setText(self._copy_text)
        self.setText("✓ 已复制")
        self.setProperty("copied", True)
        self.style().unpolish(self)
        self.style().polish(self)
        self._feedback_timer.start(2000)  # 2秒后恢复

    def _reset_text(self) -> None:
        self.setText(self._original_text)
        self.setProperty("copied", False)
        self.style().unpolish(self)
        self.style().polish(self)
