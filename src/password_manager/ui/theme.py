"""应用主题引擎 — Obsidian 风格深色/浅色双主题 (Catppuccin 色板)."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from PySide6.QtWidgets import QApplication

# ============================================================
# 色板 — Catppuccin Mocha (深色)
# ============================================================
MOCHA = {
    "base": "#1e1e2e",
    "mantle": "#181825",
    "crust": "#11111b",
    "surface0": "#313244",
    "surface1": "#45475a",
    "overlay0": "#6c7086",
    "text": "#cdd6f4",
    "subtext0": "#a6adc8",
    "blue": "#89b4fa",
    "green": "#a6e3a1",
    "red": "#f38ba8",
    "yellow": "#f9e2af",
    "lavender": "#b4befe",
}

# ============================================================
# 色板 — Catppuccin Latte (浅色)
# ============================================================
LATTE = {
    "base": "#fafafa",
    "mantle": "#f2f3f5",
    "crust": "#e6e9ed",
    "surface0": "#ccd0da",
    "surface1": "#bcc0cc",
    "overlay0": "#9ca0b0",
    "text": "#4c4f69",
    "subtext0": "#6c6f85",
    "accent": "#1e6f5c",
    "green": "#40a02b",
    "red": "#d20f39",
    "yellow": "#df8e1d",
    "blue": "#1e66f5",
    "lavender": "#7287fd",
}


def _build_qss(p: dict[str, str]) -> str:
    """用色板构建完整 QSS 样式表."""
    return f"""
/* ============================================================
   Password Manager — Obsidian Theme
   Catppuccin 色板 | 圆角 | 现代排版
   ============================================================ */

/* --- 全局 --- */
QMainWindow, QDialog {{
    background-color: {p["base"]};
}}
QWidget {{
    background-color: {p["base"]};
    color: {p["text"]};
    font-family: "Inter", "Segoe UI", "Microsoft YaHei", sans-serif;
    font-size: 13px;
}}

/* --- 菜单栏 --- */
QMenuBar {{
    background-color: {p["mantle"]};
    border-bottom: 1px solid {p["surface0"]};
    padding: 2px 0;
    color: {p["text"]};
}}
QMenuBar::item {{
    padding: 6px 12px;
    background: transparent;
    border-radius: 6px;
    margin: 2px 2px;
}}
QMenuBar::item:selected {{
    background-color: {p["surface0"]};
}}

/* --- 菜单 --- */
QMenu {{
    background-color: {p["mantle"]};
    border: 1px solid {p["surface0"]};
    border-radius: 12px;
    padding: 6px;
    color: {p["text"]};
}}
QMenu::item {{
    padding: 8px 32px 8px 16px;
    border-radius: 6px;
    margin: 1px 4px;
}}
QMenu::item:selected {{
    background-color: {p["blue"]};
    color: #ffffff;
}}
QMenu::separator {{
    height: 1px;
    background-color: {p["surface0"]};
    margin: 4px 12px;
}}

/* --- 工具栏 --- */
QToolBar {{
    background-color: {p["mantle"]};
    border-bottom: 1px solid {p["surface0"]};
    padding: 4px 8px;
    spacing: 6px;
}}
QToolBar QToolButton {{
    background-color: transparent;
    border: 1px solid transparent;
    border-radius: 8px;
    padding: 6px 14px;
    color: {p["text"]};
    font-weight: 500;
}}
QToolBar QToolButton:hover {{
    background-color: {p["surface0"]};
    border-color: {p["surface1"]};
}}
QToolBar QToolButton:pressed {{
    background-color: {p["surface1"]};
}}

/* --- 按钮 --- */
QPushButton {{
    background-color: {p["surface0"]};
    color: {p["text"]};
    border: 1px solid transparent;
    border-radius: 8px;
    padding: 7px 18px;
    font-weight: 500;
    outline: none;
}}
QPushButton:hover {{
    background-color: {p["surface1"]};
    color: {p["text"]};
}}
QPushButton:pressed {{
    background-color: {p["blue"]};
    color: #ffffff;
}}
QPushButton:disabled {{
    background-color: {p["mantle"]};
    color: {p["overlay0"]};
}}
QPushButton#primary {{
    background-color: {p["green"]};
    color: #ffffff;
    border: none;
}}
QPushButton#primary:hover {{
    background-color: {p["green"]};
    opacity: 0.85;
}}
QPushButton#danger {{
    background-color: {p["red"]};
    color: #ffffff;
    border: none;
}}
QPushButton#danger:hover {{
    background-color: {p["red"]};
    opacity: 0.85;
}}

/* --- 输入框 --- */
QLineEdit {{
    background-color: {p["crust"]};
    color: {p["text"]};
    border: 1px solid {p["surface0"]};
    border-radius: 8px;
    padding: 8px 12px;
    selection-background-color: {p["blue"]};
    selection-color: #ffffff;
    outline: none;
}}
QLineEdit:focus {{
    border-color: {p["blue"]};
}}
QLineEdit:disabled {{
    background-color: {p["mantle"]};
    color: {p["overlay0"]};
}}
QLineEdit[readOnly="true"] {{
    background-color: {p["mantle"]};
    border-color: {p["surface0"]};
}}

/* --- 文本编辑 --- */
QTextEdit, QPlainTextEdit {{
    background-color: {p["crust"]};
    color: {p["text"]};
    border: 1px solid {p["surface0"]};
    border-radius: 8px;
    padding: 6px 10px;
    selection-background-color: {p["blue"]};
}}
QTextEdit:focus, QPlainTextEdit:focus {{
    border-color: {p["blue"]};
}}

/* --- 表格 --- */
QTableWidget {{
    background-color: {p["base"]};
    alternate-background-color: {p["mantle"]};
    color: {p["text"]};
    border: 1px solid {p["surface0"]};
    border-radius: 10px;
    gridline-color: {p["surface0"]};
    selection-background-color: {p["blue"]};
    selection-color: #ffffff;
    outline: none;
}}
QTableWidget::item {{
    padding: 8px 12px;
    border-bottom: 1px solid {p["mantle"]};
}}
QTableWidget::item:selected {{
    background-color: {p["blue"]};
    color: #ffffff;
}}
QTableWidget::item:hover {{
    background-color: {p["mantle"]};
}}
QHeaderView::section {{
    background-color: {p["mantle"]};
    color: {p["subtext0"]};
    border: none;
    border-bottom: 2px solid {p["surface0"]};
    padding: 10px 12px;
    font-weight: 600;
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}}
QHeaderView::section:hover {{
    color: {p["text"]};
    background-color: {p["surface0"]};
}}

/* --- 下拉框 --- */
QComboBox {{
    background-color: {p["crust"]};
    color: {p["text"]};
    border: 1px solid {p["surface0"]};
    border-radius: 8px;
    padding: 7px 12px;
    min-width: 100px;
    outline: none;
}}
QComboBox:hover {{ border-color: {p["surface1"]}; }}
QComboBox:focus {{ border-color: {p["blue"]}; }}
QComboBox::drop-down {{
    border: none;
    padding-right: 8px;
}}
QComboBox QAbstractItemView {{
    background-color: {p["mantle"]};
    border: 1px solid {p["surface0"]};
    border-radius: 8px;
    selection-background-color: {p["blue"]};
    selection-color: #ffffff;
    padding: 4px;
    outline: none;
}}
QComboBox QAbstractItemView::item {{
    padding: 6px 12px;
    border-radius: 4px;
    margin: 1px 4px;
}}

/* --- 复选框 --- */
QCheckBox {{
    color: {p["text"]};
    spacing: 8px;
}}
QCheckBox::indicator {{
    width: 18px;
    height: 18px;
    border-radius: 4px;
    border: 1px solid {p["surface0"]};
    background-color: {p["crust"]};
}}
QCheckBox::indicator:checked {{
    background-color: {p["blue"]};
    border-color: {p["blue"]};
}}
QCheckBox::indicator:hover {{ border-color: {p["surface1"]}; }}

/* --- 微调框 --- */
QSpinBox {{
    background-color: {p["crust"]};
    color: {p["text"]};
    border: 1px solid {p["surface0"]};
    border-radius: 8px;
    padding: 7px 12px;
    outline: none;
}}
QSpinBox:focus {{ border-color: {p["blue"]}; }}
QSpinBox::up-button {{
    border: none;
    border-left: 1px solid {p["surface0"]};
    border-top-right-radius: 7px;
}}
QSpinBox::down-button {{
    border: none;
    border-left: 1px solid {p["surface0"]};
    border-bottom-right-radius: 7px;
}}

/* --- 进度条 --- */
QProgressBar {{
    background-color: {p["mantle"]};
    border: 1px solid {p["surface0"]};
    border-radius: 6px;
    text-align: center;
    height: 10px;
    font-size: 11px;
    color: {p["text"]};
}}
QProgressBar::chunk {{ border-radius: 5px; }}

QProgressBar[strength="weak"]::chunk    {{ background-color: {p["red"]}; }}
QProgressBar[strength="medium"]::chunk  {{ background-color: {p["yellow"]}; }}
QProgressBar[strength="strong"]::chunk  {{ background-color: {p["green"]}; }}
QProgressBar[strength="very-strong"]::chunk {{ background-color: {p["blue"]}; }}

/* --- 标签页 --- */
QTabWidget::pane {{
    background-color: {p["base"]};
    border: 1px solid {p["surface0"]};
    border-radius: 10px;
    padding: 4px;
}}
QTabBar::tab {{
    background-color: transparent;
    color: {p["subtext0"]};
    border: none;
    padding: 8px 20px;
    margin-right: 4px;
    font-weight: 500;
}}
QTabBar::tab:selected {{
    color: {p["text"]};
    border-bottom: 2px solid {p["blue"]};
}}
QTabBar::tab:hover {{ color: {p["text"]}; }}

/* --- 滚动条 --- */
QScrollBar:vertical {{
    background-color: transparent;
    width: 10px;
    margin: 0;
}}
QScrollBar::handle:vertical {{
    background-color: {p["surface1"]};
    border-radius: 5px;
    min-height: 30px;
}}
QScrollBar::handle:vertical:hover {{ background-color: {p["overlay0"]}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar:horizontal {{
    background-color: transparent;
    height: 10px;
    margin: 0;
}}
QScrollBar::handle:horizontal {{
    background-color: {p["surface1"]};
    border-radius: 5px;
    min-width: 30px;
}}
QScrollBar::handle:horizontal:hover {{ background-color: {p["overlay0"]}; }}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; }}

/* --- 状态栏 --- */
QStatusBar {{
    background-color: {p["mantle"]};
    border-top: 1px solid {p["surface0"]};
    color: {p["subtext0"]};
    padding: 4px 12px;
    font-size: 12px;
}}

/* --- 标签 --- */
QLabel {{
    color: {p["text"]};
    background: transparent;
}}
QLabel#title {{
    font-size: 18px;
    font-weight: 700;
}}
QLabel#hint {{
    color: {p["subtext0"]};
    font-size: 12px;
}}

/* --- 对话框 --- */
QDialog {{
    background-color: {p["base"]};
}}

/* --- 列表 --- */
QListWidget {{
    background-color: {p["base"]};
    color: {p["text"]};
    border: 1px solid {p["surface0"]};
    border-radius: 10px;
    outline: none;
}}
QListWidget::item {{
    padding: 8px 12px;
    border-radius: 6px;
    margin: 2px 4px;
}}
QListWidget::item:selected {{
    background-color: {p["blue"]};
    color: #ffffff;
}}
QListWidget::item:hover {{
    background-color: {p["mantle"]};
}}

/* --- 分组框（卡片） --- */
QGroupBox {{
    border: 1px solid {p["surface0"]};
    border-radius: 12px;
    margin-top: 1ex;
    background-color: {p["base"]};
    padding: 12px;
    padding-top: 20px;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 8px;
    color: {p["blue"]};
    font-weight: 600;
}}

/* --- 密码生成器结果 --- */
QLineEdit#password-result {{
    font-size: 18px;
    font-family: "JetBrains Mono", "Cascadia Code", "Consolas", monospace;
    padding: 10px 14px;
    letter-spacing: 1px;
}}

/* --- 剪贴板按钮已复制 --- */
ClipboardButton[copied="true"] {{
    background-color: {p["green"]};
    color: #ffffff;
    border: none;
}}

/* --- 全局焦点 --- */
*:focus {{ outline: none; }}
"""


DARK_THEME_QSS = _build_qss(MOCHA)
LIGHT_THEME_QSS = _build_qss(LATTE)


class ThemeManager:
    """主题管理器 — 支持深色/浅色运行时切换."""

    _instance: ThemeManager | None = None

    def __init__(self) -> None:
        self._app: QApplication | None = None
        self._current: str = "dark"

    @classmethod
    def instance(cls) -> ThemeManager:
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    @property
    def current(self) -> str:
        return self._current

    @property
    def is_dark(self) -> bool:
        return self._current == "dark"

    def init(self, app: QApplication) -> None:
        """初始化主题管理器，绑定 QApplication."""
        self._app = app
        app.setStyle("Fusion")
        self._apply(DARK_THEME_QSS)

    def toggle(self) -> str:
        """切换深色/浅色主题，返回新主题名."""
        if self._current == "dark":
            self._current = "light"
            self._apply(LIGHT_THEME_QSS)
        else:
            self._current = "dark"
            self._apply(DARK_THEME_QSS)
        return self._current

    def set_dark(self) -> None:
        self._current = "dark"
        self._apply(DARK_THEME_QSS)

    def set_light(self) -> None:
        self._current = "light"
        self._apply(LIGHT_THEME_QSS)

    def _apply(self, qss: str) -> None:
        if self._app is not None:
            self._app.setStyleSheet(qss)
