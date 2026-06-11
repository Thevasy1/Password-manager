"""备份恢复弹窗 — 导出/导入双标签页."""

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from password_manager.services.backup_service import BackupService


class BackupRestoreDialog(QDialog):
    """加密备份与恢复弹窗."""

    def __init__(
        self,
        backup_service: BackupService,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._backup_service = backup_service

        self.setWindowTitle("备份与恢复")
        self.setMinimumSize(450, 250)
        self.setWindowFlags(
            self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint
        )

        tabs = QTabWidget()
        tabs.addTab(self._build_export_tab(), "📤 导出备份")
        tabs.addTab(self._build_restore_tab(), "📥 恢复备份")

        layout = QVBoxLayout()
        layout.addWidget(tabs)
        self.setLayout(layout)

    def _build_export_tab(self) -> QWidget:
        w = QWidget()
        layout = QVBoxLayout()

        layout.addWidget(QLabel("将当前所有密码数据导出为加密备份文件 (.pmbak)"))

        path_layout = QHBoxLayout()
        self._export_path = QLineEdit()
        self._export_path.setPlaceholderText("选择保存路径…")
        self._export_path.setReadOnly(True)
        path_layout.addWidget(self._export_path)

        browse_btn = QPushButton("浏览…")
        browse_btn.clicked.connect(self._browse_export)
        path_layout.addWidget(browse_btn)
        layout.addLayout(path_layout)

        export_btn = QPushButton("📤 导出备份")
        export_btn.setStyleSheet("padding: 8px;")
        export_btn.clicked.connect(self._do_export)
        layout.addWidget(export_btn)

        layout.addStretch()
        w.setLayout(layout)
        return w

    def _build_restore_tab(self) -> QWidget:
        w = QWidget()
        layout = QVBoxLayout()

        layout.addWidget(QLabel("从加密备份文件 (.pmbak) 恢复密码数据"))

        path_layout = QHBoxLayout()
        self._restore_path = QLineEdit()
        self._restore_path.setPlaceholderText("选择备份文件…")
        self._restore_path.setReadOnly(True)
        path_layout.addWidget(self._restore_path)

        browse_btn = QPushButton("浏览…")
        browse_btn.clicked.connect(self._browse_restore)
        path_layout.addWidget(browse_btn)
        layout.addLayout(path_layout)

        restore_btn = QPushButton("📥 恢复备份")
        restore_btn.setStyleSheet("padding: 8px;")
        restore_btn.clicked.connect(self._do_restore)
        layout.addWidget(restore_btn)

        layout.addStretch()
        w.setLayout(layout)
        return w

    def _browse_export(self) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self,
            "保存备份文件",
            "password_backup.pmbak",
            "密码备份 (*.pmbak)",
        )
        if path:
            self._export_path.setText(path)

    def _browse_restore(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "选择备份文件",
            "",
            "密码备份 (*.pmbak)",
        )
        if path:
            self._restore_path.setText(path)

    def _do_export(self) -> None:
        path = self._export_path.text().strip()
        if not path:
            QMessageBox.warning(self, "错误", "请先选择保存路径")
            return

        try:
            self._backup_service.export_all(Path(path))
            QMessageBox.information(self, "成功", f"备份已导出到:\n{path}")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "导出失败", str(e))

    def _do_restore(self) -> None:
        path = self._restore_path.text().strip()
        if not path:
            QMessageBox.warning(self, "错误", "请先选择备份文件")
            return

        reply = QMessageBox.question(
            self,
            "确认恢复",
            "恢复备份不会覆盖已有账号，只会导入不重复的条目。\n确定要继续吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            count = self._backup_service.restore(Path(path))
            QMessageBox.information(self, "成功", f"已恢复 {count} 条账号记录")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "恢复失败", str(e))
