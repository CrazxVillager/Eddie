from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import QFrame, QListWidget, QListWidgetItem, QPushButton, QVBoxLayout, QMenu

from widgets.rename_dialog import RenameDialog

THEMES = {
    "dark": {
        "bg": "#18181B", "border": "#27272A", "text": "#E4E4E7",
        "secondary": "#A1A1AA", "dot": "#22C55E", "hover": "#27272A",
        "menu_bg": "#27272A", "menu_text": "#E4E4E7", "menu_border": "#3F3F46",
        "menu_hover": "#3F3F46",
    },
    "light": {
        "bg": "#F3F4F6", "border": "#E5E7EB", "text": "#111827",
        "secondary": "#6B7280", "dot": "#22C55E", "hover": "#E5E7EB",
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


class ChatSidebar(QFrame):
    """Sidebar widget displaying chat list."""

    new_chat_requested = pyqtSignal()
    chat_selected = pyqtSignal(str)
    chat_delete_requested = pyqtSignal(str)
    chat_rename_requested = pyqtSignal(str, str)
    chat_save_requested = pyqtSignal(str)

    def __init__(self, parent=None, theme="default"):
        super().__init__(parent)
        self.theme = theme
        self.setup_ui()

    def setup_ui(self):
        """Build sidebar UI."""
        t = THEMES.get(self.theme, THEMES["default"])
        self.setFixedWidth(260)
        self.setStyleSheet(f"""
            ChatSidebar {{
                background-color: {t["bg"]};
                border-right: 1px solid {t["border"]};
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        self.new_btn = QPushButton("+ New Chat")
        self.new_btn.setFixedHeight(36)
        self.new_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.new_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {t["menu_bg"]};
                color: #3B82F6;
                border: 1px solid {t["menu_border"]};
                border-radius: 8px;
                font-size: 13px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background-color: {t["hover"]};
            }}
            QPushButton:pressed {{
                background-color: {t["menu_bg"]};
            }}
        """)
        self.new_btn.clicked.connect(self.new_chat_requested.emit)
        layout.addWidget(self.new_btn)

        self.chat_list = QListWidget()
        self.chat_list.setStyleSheet(f"""
            QListWidget {{
                background-color: transparent;
                border: none;
                color: {t["secondary"]};
                font-size: 13px;
                font-family: 'Segoe UI';
                outline: none;
            }}
            QListWidget::item {{
                padding: 8px;
                border-radius: 6px;
                margin: 2px 0;
            }}
            QListWidget::item:selected {{
                background-color: {t["menu_bg"]};
                color: {t["text"]};
            }}
            QListWidget::item:hover:!selected {{
                background-color: {t["hover"]};
            }}
        """)
        self.chat_list.itemClicked.connect(self.on_item_clicked)
        self.chat_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.chat_list.customContextMenuRequested.connect(self.on_context_menu)
        layout.addWidget(self.chat_list)

    def set_theme(self, theme):
        """Update the sidebar theme."""
        self.theme = theme
        t = THEMES.get(theme, THEMES["default"])
        self.setStyleSheet(f"""
            ChatSidebar {{
                background-color: {t["bg"]};
                border-right: 1px solid {t["border"]};
            }}
        """)
        self.new_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {t["menu_bg"]};
                color: #3B82F6;
                border: 1px solid {t["menu_border"]};
                border-radius: 8px;
                font-size: 13px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background-color: {t["hover"]};
            }}
            QPushButton:pressed {{
                background-color: {t["menu_bg"]};
            }}
        """)
        self.chat_list.setStyleSheet(f"""
            QListWidget {{
                background-color: transparent;
                border: none;
                color: {t["secondary"]};
                font-size: 13px;
                font-family: 'Segoe UI';
                outline: none;
            }}
            QListWidget::item {{
                padding: 8px;
                border-radius: 6px;
                margin: 2px 0;
            }}
            QListWidget::item:selected {{
                background-color: {t["menu_bg"]};
                color: {t["text"]};
            }}
            QListWidget::item:hover:!selected {{
                background-color: {t["hover"]};
            }}
        """)

    def load_chats(self, chats):
        """Populate chat list from data."""
        self.chat_list.clear()
        for chat in chats:
            item = QListWidgetItem(chat["title"])
            item.setData(Qt.ItemDataRole.UserRole, chat["id"])
            self.chat_list.addItem(item)

    def set_selected(self, chat_id):
        """Highlight the selected chat."""
        for i in range(self.chat_list.count()):
            item = self.chat_list.item(i)
            if item.data(Qt.ItemDataRole.UserRole) == chat_id:
                self.chat_list.setCurrentItem(item)
                return
        self.chat_list.clearSelection()

    def on_item_clicked(self, item):
        """Emit signal when chat item is clicked."""
        chat_id = item.data(Qt.ItemDataRole.UserRole)
        self.chat_selected.emit(chat_id)

    def _menu_stylesheet(self):
        t = THEMES.get(self.theme, THEMES["default"])
        return f"""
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
        """

    def on_context_menu(self, position):
        """Show context menu for chat item."""
        item = self.chat_list.itemAt(position)
        if not item:
            return

        chat_id = item.data(Qt.ItemDataRole.UserRole)

        menu = QMenu(self)
        menu.setStyleSheet(self._menu_stylesheet())

        rename_action = QAction("Rename", self)
        rename_action.triggered.connect(lambda: self.on_rename(item))

        save_action = QAction("Save Chat as .txt", self)
        save_action.triggered.connect(lambda: self.chat_save_requested.emit(chat_id))

        delete_action = QAction("Delete", self)
        delete_action.triggered.connect(lambda: self.chat_delete_requested.emit(chat_id))

        menu.addAction(rename_action)
        menu.addAction(save_action)
        menu.addAction(delete_action)

        menu.exec(self.chat_list.viewport().mapToGlobal(position))

    def on_rename(self, item):
        """Prompt user to rename the chat."""
        chat_id = item.data(Qt.ItemDataRole.UserRole)
        current_title = item.text()

        dialog = RenameDialog(self, current_name=current_title, theme=self.theme)
        if dialog.exec():
            new_title = dialog.new_name
            if new_title:
                self.chat_rename_requested.emit(chat_id, new_title)
