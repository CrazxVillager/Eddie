import os
import sys

from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QAction, QIcon, QPixmap, QPainter, QColor
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QMenu


THEMES = {
    "dark": {
        "bg": "#18181B", "border": "#27272A", "text": "#E4E4E7",
        "secondary": "#A1A1AA", "dot": "#22C55E", "hover": "#27272A",
        "menu_bg": "#27272A", "menu_text": "#E4E4E7", "menu_border": "#3F3F46",
        "menu_hover": "#3F3F46",
    },
    "light": {
        "bg": "#FFFFFF", "border": "#E5E7EB", "text": "#111827",
        "secondary": "#6B7280", "dot": "#22C55E", "hover": "#F3F4F6",
        "menu_bg": "#FFFFFF", "menu_text": "#111827", "menu_border": "#D1D5DB",
        "menu_hover": "#F3F4F6",
    },
    "default": {
        "bg": "#18181B", "border": "#27272A", "text": "#E4E4E7",
        "secondary": "#A1A1AA", "dot": "#22C55E", "hover": "#27272A",
        "menu_bg": "#27272A", "menu_text": "#E4E4E7", "menu_border": "#3F3F46",
        "menu_hover": "#3F3F46",
    },
}


def create_menu_icon(color="#A1A1AA"):
    """Create a hamburger menu icon pixmap."""
    pixmap = QPixmap(16, 16)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(color))
    bar_height = 2
    bar_width = 14
    spacing = 5
    y_positions = [2, 2 + spacing, 2 + spacing * 2]
    for y in y_positions:
        painter.drawRoundedRect((16 - bar_width) // 2, y, bar_width, bar_height, 1, 1)
    painter.end()
    return QIcon(pixmap)


def create_header(title_label, parent, on_new_chat, on_delete_chat, on_tutorial, on_settings, on_save_chat, theme="default"):
    """Create the top header bar with menu."""
    t = THEMES.get(theme, THEMES["default"])

    header = QFrame()
    header.setFixedHeight(48)
    header.setStyleSheet(f"""
        background-color: {t["bg"]};
        border-bottom: 1px solid {t["border"]};
    """)
    header_layout = QHBoxLayout(header)
    header_layout.setContentsMargins(12, 0, 12, 0)

    left_section = QHBoxLayout()
    left_section.setSpacing(8)

    icon_label = QLabel()
    icon_label.setFixedSize(28, 28)
    if hasattr(sys, '_MEIPASS'):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    icon_pixmap = QPixmap(os.path.join(base_path, "AppIcon.svg"))
    icon_label.setPixmap(icon_pixmap.scaled(28, 28, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))

    title_label.setStyleSheet(
        f"color: {t['text']}; font-size: 14px; font-weight: 600; font-family: 'Segoe UI';"
    )

    left_section.addWidget(icon_label)
    left_section.addWidget(title_label)
    left_section.addStretch()

    header_layout.addLayout(left_section)

    right_section = QHBoxLayout()
    right_section.setSpacing(4)

    model_label = QLabel("Eddie 1.5")
    model_label.setStyleSheet(f"""
        color: {t["secondary"]};
        font-size: 12px;
        font-family: 'Segoe UI';
    """)

    model_dot = QLabel("●")
    model_dot.setStyleSheet(f"""
        color: {t["dot"]};
        font-size: 8px;
    """)

    right_section.addWidget(model_dot)
    right_section.addWidget(model_label)
    right_section.addStretch()

    header_layout.addLayout(right_section)

    menu_btn = QPushButton()
    menu_btn.setFixedSize(36, 36)
    menu_btn.setCursor(Qt.CursorShape.PointingHandCursor)
    menu_btn.setIcon(create_menu_icon(t["secondary"]))
    menu_btn.setIconSize(QSize(16, 16))
    menu_btn.setStyleSheet(f"""
        QPushButton {{
            background-color: transparent;
            border-radius: 8px;
        }}
        QPushButton:hover {{
            background-color: {t["hover"]};
        }}
        QPushButton::menu-indicator {{
            image: none;
            width: 0;
        }}
    """)

    menu = QMenu(parent)
    menu.setStyleSheet(f"""
        QMenu {{
            background-color: {t["menu_bg"]};
            color: {t["menu_text"]};
            border: 1px solid {t["menu_border"]};
            border-radius: 8px;
            padding: 4px;
        }}
        QMenu::item {{
            padding: 6px 20px;
            border-radius: 4px;
        }}
        QMenu::item:selected {{
            background-color: {t["menu_hover"]};
        }}
        QMenu::separator {{
            height: 1px;
            background-color: {t["menu_border"]};
            margin: 4px 0;
        }}
    """)
    new_chat_action = QAction("New Chat", parent)
    new_chat_action.triggered.connect(on_new_chat)
    delete_chat_action = QAction("Delete Current Chat", parent)
    delete_chat_action.triggered.connect(on_delete_chat)
    save_chat_action = QAction("Save Chat as .txt", parent)
    save_chat_action.triggered.connect(on_save_chat)
    tutorial_action = QAction("Tutorial", parent)
    tutorial_action.triggered.connect(on_tutorial)
    settings_action = QAction("Settings", parent)
    settings_action.triggered.connect(on_settings)

    menu.addAction(new_chat_action)
    menu.addAction(delete_chat_action)
    menu.addAction(save_chat_action)
    menu.addSeparator()
    menu.addAction(tutorial_action)
    menu.addAction(settings_action)

    menu_btn.setMenu(menu)
    header_layout.addWidget(menu_btn)

    return header
