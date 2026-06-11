"""分类管理弹窗 — 增删分类（系统分类不可删）."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QInputDialog,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from password_manager.models.category import Category
from password_manager.services.category_service import CategoryService


class CategoryManagerDialog(QDialog):
    """分类管理弹窗."""

    def __init__(
        self,
        category_service: CategoryService,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._service = category_service

        self.setWindowTitle("分类管理")
        self.setFixedSize(350, 380)
        self.setWindowFlags(
            self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint
        )

        self._setup_ui()
        self._refresh()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout()

        # 分类列表
        self._list = QListWidget()
        layout.addWidget(self._list)

        # 按钮
        btn_layout = QHBoxLayout()
        add_btn = QPushButton("➕ 新增")
        add_btn.clicked.connect(self._add)
        btn_layout.addWidget(add_btn)

        del_btn = QPushButton("🗑 删除")
        del_btn.clicked.connect(self._delete)
        btn_layout.addWidget(del_btn)

        btn_layout.addStretch()
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)

        self.setLayout(layout)

    def _refresh(self) -> None:
        self._list.clear()
        for cat in self._service.get_all():
            label = f"🔒 {cat.name}" if cat.is_system else f"📁 {cat.name}"
            item = QListWidgetItem(label)
            item.setData(Qt.ItemDataRole.UserRole, cat)
            self._list.addItem(item)

    def _add(self) -> None:
        name, ok = QInputDialog.getText(self, "新增分类", "分类名称:")
        if ok and name.strip():
            try:
                self._service.create(name.strip())
                self._refresh()
            except ValueError as e:
                QMessageBox.warning(self, "错误", str(e))

    def _delete(self) -> None:
        current = self._list.currentItem()
        if current is None:
            QMessageBox.information(self, "提示", "请先选择要删除的分类")
            return

        cat: Category = current.data(Qt.ItemDataRole.UserRole)
        if cat.is_system:
            QMessageBox.warning(self, "错误", f"系统分类「{cat.name}」不能删除")
            return

        reply = QMessageBox.question(
            self,
            "确认删除",
            f"确定要删除分类「{cat.name}」吗？\n该分类下的账号需要先移走。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            try:
                if cat.id is not None:
                    self._service.delete(cat.id)
                self._refresh()
            except ValueError as e:
                QMessageBox.warning(self, "错误", str(e))
