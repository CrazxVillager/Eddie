import os
import sys

from PyQt6.QtCore import Qt, QTimer, QRect, QPropertyAnimation, QEasingCurve, pyqtProperty
from PyQt6.QtGui import QAction, QFontMetrics, QFont, QKeyEvent, QIcon
from PyQt6.QtWidgets import (
    QApplication,
    QVBoxLayout,
    QHBoxLayout,
    QWidget,
    QScrollArea,
    QFrame,
    QLabel,
    QPushButton,
    QFileDialog,
)

from utils.chat_manager import ChatManager
from utils.settings_manager import SettingsManager
from workers.ai_worker import AIWorker
from widgets.chat_bubble import ChatBubble
from widgets.chat_sidebar import ChatSidebar
from widgets.start_screen import create_start_screen_widget
from widgets.input_area import InputArea
from widgets.header import create_header
from widgets.loading_indicator import LoadingIndicator
from widgets.settings_dialog import SettingsDialog
from widgets.tutorial_dialog import TutorialDialog
from widgets.confirm_dialog import ConfirmDialog
from widgets.api_key_dialog import ApiKeyDialog

# API Key in /workers/ai_worker.py

class ModernChatUI(QWidget):
    """Main chat application window."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Eddie AI Chat")
        self.setMinimumSize(900, 600)
        self.first_message_sent = False
        self.current_chat_id = None
        self.chat_manager = ChatManager()
        self.settings_manager = SettingsManager()
        self.is_waiting = False
        self.ai_worker = None
        self.current_theme = self.settings_manager.get("theme", "default")
        self.setup_ui()
        self.load_chat_list()
        if self.current_theme != "default":
            self.apply_theme(self.current_theme)
        self.check_api_key()

    def setup_ui(self):
        """Build the main window layout."""
        self.setStyleSheet("""
            QWidget {
                background-color: #1E1E1E;
            }
            QPushButton {
                background-color: #3B82F6;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-size: 14px;
                font-family: 'Segoe UI';
            }
            QPushButton:hover {
                background-color: #2563EB;
            }
            QPushButton:pressed {
                background-color: #1D4ED8;
            }
        """)

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.sidebar = ChatSidebar(theme=self.current_theme)
        self.sidebar.new_chat_requested.connect(self.new_chat)
        self.sidebar.chat_selected.connect(self.switch_chat)
        self.sidebar.chat_delete_requested.connect(self.delete_chat_by_id)
        self.sidebar.chat_rename_requested.connect(self.rename_chat)
        self.sidebar.chat_save_requested.connect(self.save_chat_as_txt)
        main_layout.addWidget(self.sidebar)

        self.right_widget = QWidget()
        self.right_layout = QVBoxLayout(self.right_widget)
        self.right_layout.setContentsMargins(0, 0, 0, 0)
        self.right_layout.setSpacing(0)

        self.title_label = QLabel("Eddie AI")
        self.header = create_header(
            self.title_label,
            self,
            self.new_chat,
            self.delete_current_chat,
            self.on_tutorial,
            self.on_settings,
            self.save_current_chat_as_txt,
            self.current_theme,
        )
        self.right_layout.addWidget(self.header)

        chat_container = QWidget()
        chat_container_layout = QVBoxLayout(chat_container)
        chat_container_layout.setContentsMargins(0, 0, 0, 0)
        chat_container_layout.setSpacing(0)
        chat_container_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.chat_area = QFrame()
        self.chat_area.setMinimumWidth(300)
        self.chat_layout = QVBoxLayout(self.chat_area)
        self.chat_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.chat_layout.setContentsMargins(20, 20, 20, 120)
        self.chat_layout.setSpacing(12)
        self.chat_layout.addStretch()

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidget(self.chat_area)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                background-color: #1E1E1E;
                border: none;
            }
            QScrollBar:vertical {
                background-color: #1E1E1E;
                width: 8px;
                border: none;
            }
            QScrollBar::handle:vertical {
                background-color: #3F3F46;
                border-radius: 4px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #52525B;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)

        self.start_screen_widget = create_start_screen_widget()
        chat_container_layout.addWidget(self.start_screen_widget, stretch=1)
        chat_container_layout.addWidget(self.scroll_area, stretch=1)

        self.right_layout.addWidget(chat_container, stretch=1)

        self.notification = QLabel()
        self.notification.setFixedHeight(36)
        self.notification.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.notification.setStyleSheet("""
            QLabel {
                background-color: #22C55E;
                color: white;
                border-radius: 8px;
                font-size: 13px;
                font-weight: 600;
                font-family: 'Segoe UI';
            }
        """)
        self.notification.hide()
        self.right_layout.addWidget(self.notification)

        self.notification_timer = QTimer(self)
        self.notification_timer.setSingleShot(True)
        self.notification_timer.timeout.connect(self.hide_notification)

        self.input_area = InputArea(theme=self.current_theme)
        self.input_area.text_input.textChanged.connect(self.on_text_changed)
        self.input_area.text_input.installEventFilter(self)
        self.input_area.send_btn.clicked.connect(self.send_button_event)
        self.right_layout.addWidget(self.input_area)

        self.disclaimer_label = QLabel("Eddie can make mistakes. Check important information.")
        self.disclaimer_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.disclaimer_label.setStyleSheet("""
            QLabel {
                color: #6B7280;
                font-size: 11px;
                font-family: 'Segoe UI';
                padding: 8px 0 4px 0;
            }
        """)
        self.right_layout.addWidget(self.disclaimer_label)

        main_layout.addWidget(self.right_widget, stretch=1)

        self.loading_indicator = LoadingIndicator()
        self.loading_indicator.setParent(self.scroll_area)
        self.loading_indicator.hide()
        self.position_loading_indicator()

        self.scroll_area.installEventFilter(self)

    def on_text_changed(self):
        """Auto-resize input field based on content."""
        doc_height = self.input_area.text_input.document().size().height()
        if doc_height > 38 and doc_height < 100:
            self.input_area.text_input.setFixedHeight(int(doc_height + 8))

    def eventFilter(self, obj, event):
        """Handle Enter key to send message and position loading indicator."""
        if obj is self.input_area.text_input and event.type() == QKeyEvent.Type.KeyPress:
            if event.key() == Qt.Key.Key_Return or event.key() == Qt.Key.Key_Enter:
                if not event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
                    self.send_button_event()
                    return True
        if obj is self.scroll_area and event.type() == event.Type.Resize:
            self.position_loading_indicator()
        return super().eventFilter(obj, event)

    def position_loading_indicator(self):
        """Position loading indicator at bottom center of scroll area."""
        if hasattr(self, 'loading_indicator') and self.loading_indicator.isVisible():
            width = self.scroll_area.width()
            height = self.scroll_area.height()
            indicator_width = self.loading_indicator.width()
            indicator_height = self.loading_indicator.height()
            x = (width - indicator_width) // 2
            y = height - indicator_height - 20
            self.loading_indicator.move(x, y)

    def load_chat_list(self):
        """Refresh sidebar chat list."""
        self.sidebar.load_chats(self.chat_manager.list_chats())

    def new_chat(self):
        """Create and switch to a new chat."""
        chat = self.chat_manager.create_chat()
        self.current_chat_id = chat["id"]
        self.first_message_sent = False
        self.clear_chat_area()
        self.start_screen_widget.show()
        self.scroll_area.hide()
        self.load_chat_list()
        self.sidebar.set_selected(chat["id"])
        self.title_label.setText("Eddie AI - New Chat")

    def switch_chat(self, chat_id):
        """Switch to a different chat."""
        if chat_id == self.current_chat_id:
            return
        chat = self.chat_manager.get_chat(chat_id)
        if not chat:
            return
        self.current_chat_id = chat_id
        self.clear_chat_area()
        if chat["messages"]:
            self.start_screen_widget.hide()
            self.scroll_area.show()
            self.first_message_sent = True
            for msg in chat["messages"]:
                is_user = msg["role"] == "user"
                self.add_message(msg["content"], is_user)
        else:
            self.start_screen_widget.show()
            self.scroll_area.hide()
            self.first_message_sent = False
        self.sidebar.set_selected(chat_id)
        self.title_label.setText(f"Eddie AI - {chat['title']}")

    def delete_current_chat(self):
        """Delete the currently selected chat."""
        if not self.current_chat_id:
            return
        self.delete_chat_by_id(self.current_chat_id)

    def delete_chat_by_id(self, chat_id):
        """Delete a chat by its ID."""
        chat = self.chat_manager.get_chat(chat_id)
        if not chat:
            return
        dialog = ConfirmDialog(
            self,
            title="Delete Chat",
            message=f'Are you sure you want to delete "{chat["title"]}"?',
            theme=self.current_theme,
        )
        if dialog.exec():
            self.chat_manager.delete_chat(chat_id)
            if self.current_chat_id == chat_id:
                self.current_chat_id = None
                self.first_message_sent = False
                self.clear_chat_area()
                self.start_screen_widget.show()
                self.scroll_area.hide()
                self.title_label.setText("Eddie AI")
            self.load_chat_list()

    def rename_chat(self, chat_id, new_title):
        """Rename a chat."""
        self.chat_manager.rename_chat(chat_id, new_title)
        self.load_chat_list()
        if self.current_chat_id == chat_id:
            self.title_label.setText(f"Eddie AI - {new_title}")

    def show_notification(self, message, success=True):
        """Show a brief notification message."""
        bg_color = "#22C55E" if success else "#EF4444"
        self.notification.setStyleSheet(f"""
            QLabel {{
                background-color: {bg_color};
                color: white;
                border-radius: 8px;
                font-size: 14px;
                font-weight: 600;
                font-family: 'Segoe UI';
            }}
        """)
        self.notification.setText(message)
        self.notification.show()
        self.notification_timer.start(3000)

    def hide_notification(self):
        """Hide the notification."""
        self.notification.hide()

    def save_current_chat_as_txt(self):
        """Save the currently selected chat as a .txt file."""
        if not self.current_chat_id:
            return
        self.save_chat_as_txt(self.current_chat_id)

    def save_chat_as_txt(self, chat_id):
        """Save a chat as a .txt file."""
        chat = self.chat_manager.get_chat(chat_id)
        if not chat:
            self.show_notification("Error: Chat not found", success=False)
            return
        safe_title = "".join(c if c.isalnum() or c in " _-" else "_" for c in chat["title"])
        default_name = f"{safe_title}.txt"
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Chat as Text File",
            default_name,
            "Text Files (*.txt);;All Files (*)",
        )
        if file_path:
            success = self.chat_manager.export_to_txt(chat_id, file_path)
            if success:
                self.show_notification(f"Chat saved successfully to {file_path}")
            else:
                self.show_notification("Error: Failed to save chat", success=False)

    def clear_chat_area(self):
        """Remove all messages from chat area."""
        for i in range(self.chat_layout.count() - 1, -1, -1):
            item = self.chat_layout.itemAt(i)
            if item and item.widget():
                item.widget().deleteLater()
                self.chat_layout.removeItem(item)
        self.chat_layout.addStretch()

    def send_button_event(self):
        """Handle send button click or Enter key."""
        text = self.input_area.text_input.toPlainText().strip()
        if not text:
            return

        if not self.current_chat_id:
            chat = self.chat_manager.create_chat()
            self.current_chat_id = chat["id"]
            self.load_chat_list()
            self.sidebar.set_selected(chat["id"])

        self.chat_manager.save_message(self.current_chat_id, "user", text)
        self.send_message(text, True)
        self.input_area.text_input.setFixedHeight(46)
        self.input_area.text_input.clear()

        if not self.first_message_sent:
            self.first_message_sent = True
            self.hide_start_screen()
            chat = self.chat_manager.get_chat(self.current_chat_id)
            if chat:
                self.load_chat_list()
                self.sidebar.set_selected(self.current_chat_id)
                self.title_label.setText(f"Eddie AI - {chat['title']}")
        else:
            self.scroll_area.show()

        if self.is_waiting:
            return
        self.is_waiting = True
        self.input_area.send_btn.setEnabled(False)
        self.input_area.text_input.setEnabled(False)

        dark = self.current_theme != "light"
        send_disabled = "#3F3F46" if dark else "#D1D5DB"

        self.input_area.send_btn.setStyleSheet(f"""
                #sendBtn {{
                    background-color: {send_disabled};
                    border: none;
                    border-radius: 18px;
                }}
            """)

        chat = self.chat_manager.get_chat(self.current_chat_id)
        messages = chat["messages"] if chat else [{"role": "user", "content": text}]
        api_key = self.settings_manager.get("api_key", "")
        self.ai_worker = AIWorker(messages, api_key)
        self.ai_worker.response_received.connect(self.on_ai_response)
        self.ai_worker.error_occurred.connect(self.on_ai_error)
        self.ai_worker.finished.connect(self.on_ai_finished)
        self.ai_worker.start()
        self.loading_indicator.show_loading()
        self.position_loading_indicator()

    def on_ai_response(self, response):
        """Handle AI response received."""
        if self.current_chat_id:
            self.chat_manager.save_message(self.current_chat_id, "assistant", response)
        self.send_message(response, False)

    def on_ai_error(self, error_msg):
        """Handle AI request error."""
        self.send_message(error_msg, False)

    def on_ai_finished(self):
        """Reset UI after AI request completes."""
        self.loading_indicator.hide_loading()
        self.is_waiting = False
        self.input_area.send_btn.setEnabled(True)
        self.input_area.text_input.setEnabled(True)

        dark = self.current_theme != "light"
        send_disabled = "#3F3F46" if dark else "#D1D5DB"

        self.input_area.send_btn.setStyleSheet(f"""
            #sendBtn {{
                background-color: #3B82F6;
                border: none;
                border-radius: 18px;
            }}
            #sendBtn:hover {{
                background-color: #2563EB;
            }}
            #sendBtn:pressed {{
                background-color: #1D4ED8;
            }}
            #sendBtn:disabled {{
                background-color: {send_disabled};
            }}
        """)

    def hide_start_screen(self):
        """Hide start screen and show chat area."""
        self.start_screen_widget.hide()
        self.scroll_area.show()

    def scroll_to_bottom(self):
        """Scroll chat area to bottom."""
        bar = self.scroll_area.verticalScrollBar()
        bar.setValue(bar.maximum())

    def send_message(self, text: str, is_user: bool) -> str:
        """Display a message in the chat."""
        if text:
            self.add_message(text, is_user=is_user)
            return text
        return None

    def add_message(self, text, is_user):
        """Add a chat bubble to the chat area."""
        bubble = ChatBubble(text, is_user=is_user, theme=self.current_theme)
        self.chat_layout.insertWidget(self.chat_layout.count() - 1, bubble)

    def check_api_key(self):
        """Check if API key is set and show dialog if not. Exit if no key provided."""
        api_key = self.settings_manager.get("api_key", "")
        if not api_key:
            dialog = ApiKeyDialog(self, theme=self.current_theme)
            if dialog.exec():
                api_key = dialog.get_api_key()
                if api_key:
                    self.settings_manager.set("api_key", api_key)
                else:
                    sys.exit(0)
            else:
                sys.exit(0)

    def on_api_key_saved(self, api_key):
        """Handle API key saved from settings."""
        self.settings_manager.set("api_key", api_key)

    def on_tutorial(self):
        """Open tutorial dialog."""
        dialog = TutorialDialog(self, theme=self.current_theme)
        dialog.exec()

    def update_chat_bubbles(self, theme):
        """Update existing chat bubble styles to match theme."""
        colors = ChatBubble.THEMES.get(theme, ChatBubble.THEMES["default"])
        for i in range(self.chat_layout.count()):
            item = self.chat_layout.itemAt(i)
            if item and item.widget() and isinstance(item.widget(), ChatBubble):
                bubble = item.widget()
                bubble.theme = theme
                if bubble.is_user:
                    bubble._bubble.setStyleSheet(f"""
                        QFrame {{
                            background-color: {colors["user_bg"]};
                            border-radius: 16px;
                        }}
                        QLabel {{
                            color: {colors["user_text"]};
                        }}
                    """)
                else:
                    bubble._bubble.setStyleSheet(f"""
                        QFrame {{
                            background-color: {colors["ai_bg"]};
                            border-radius: 16px;
                        }}
                        QLabel {{
                            color: {colors["ai_text"]};
                        }}
                    """)

    def on_settings(self):
        """Open settings dialog."""
        api_key = self.settings_manager.get("api_key", "")
        dialog = SettingsDialog(self, theme=self.current_theme, existing_api_key=api_key)
        dialog.set_theme_callback(self.apply_theme)
        dialog.set_current_theme(self.current_theme)
        dialog.set_api_key_callback(self.on_api_key_saved)
        dialog.exec()

    def apply_theme(self, theme):
        """Apply the selected theme to all widgets."""
        self.current_theme = theme
        self.settings_manager.set("theme", theme)

        dark = theme == "dark" or theme == "default"
        light = theme == "light"

        bg = "#1E1E1E" if dark else "#F9FAFB"
        sidebar_bg = "#18181B" if dark else "#F3F4F6"
        sidebar_border = "#27272A" if dark else "#E5E7EB"
        header_bg = "#18181B" if dark else "#FFFFFF"
        header_border = "#27272A" if dark else "#E5E7EB"
        text_primary = "#E4E4E7" if dark else "#111827"
        text_secondary = "#A1A1AA" if dark else "#6B7280"
        text_tertiary = "#808080" if dark else "#9CA3AF"
        input_bg = "#27272A" if dark else "#FFFFFF"
        input_border = "#3F3F46" if dark else "#D1D5DB"
        item_hover = "#3F3F46" if dark else "#E5E7EB"
        item_selected = "#27272A" if dark else "#DBEAFE"
        scroll_bg = "#1E1E1E" if dark else "#F9FAFB"
        scroll_handle = "#3F3F46" if dark else "#D1D5DB"
        scroll_handle_hover = "#52525B" if dark else "#9CA3AF"
        send_disabled = "#3F3F46" if dark else "#D1D5DB"

        self.setStyleSheet(f"""
            QWidget {{ background-color: {bg}; }}
            QPushButton {{
                background-color: #3B82F6;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-size: 14px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{ background-color: #2563EB; }}
            QPushButton:pressed {{ background-color: #1D4ED8; }}
        """)

        self.sidebar.set_theme(theme)

        self.scroll_area.setStyleSheet(f"""
            QScrollArea {{
                background-color: {scroll_bg};
                border: none;
            }}
            QScrollBar:vertical {{
                background-color: {scroll_bg};
                width: 8px;
                border: none;
            }}
            QScrollBar::handle:vertical {{
                background-color: {scroll_handle};
                border-radius: 4px;
                min-height: 30px;
            }}
            QScrollBar::handle:vertical:hover {{
                background-color: {scroll_handle_hover};
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
        """)

        self.input_area.text_input.setStyleSheet(f"""
            #chatInput {{
                background-color: transparent;
                border: none;
                color: {text_primary};
                font-size: 15px;
                font-family: 'Segoe UI';
                padding: 8px 12px;
            }}
            #chatInput:focus {{
                border: none;
                outline: none;
            }}
            #chatInput::placeholder {{
                color: {text_tertiary};
            }}
        """)

        self.input_area.findChild(QFrame, "inputContainer").setStyleSheet(f"""
            #inputContainer {{
                background-color: {input_bg};
                border: 1px solid {input_border};
                border-radius: 24px;
            }}
        """)

        self.input_area.send_btn.setStyleSheet(f"""
            #sendBtn {{
                background-color: #3B82F6;
                border: none;
                border-radius: 18px;
            }}
            #sendBtn:hover {{
                background-color: #2563EB;
            }}
            #sendBtn:pressed {{
                background-color: #1D4ED8;
            }}
            #sendBtn:disabled {{
                background-color: {send_disabled};
            }}
        """)

        self.disclaimer_label.setStyleSheet(f"""
            QLabel {{
                color: {text_tertiary};
                font-size: 11px;
                font-family: 'Segoe UI';
                padding: 8px 0 4px 0;
            }}
        """)

        self.right_layout.removeWidget(self.header)
        self.header.deleteLater()
        self.header = create_header(
            self.title_label,
            self,
            self.new_chat,
            self.delete_current_chat,
            self.on_tutorial,
            self.on_settings,
            self.save_current_chat_as_txt,
            theme,
        )
        self.right_layout.insertWidget(0, self.header)

        self.start_screen_widget.setStyleSheet(f"""
            #startScreen {{
                background-color: {bg};
            }}
        """)

        for child in self.start_screen_widget.findChildren(QLabel):
            if "Hello" in child.text():
                child.setStyleSheet(f"""
                    color: {text_primary};
                    font-size: 20px;
                    font-weight: 600;
                    font-family: 'Segoe UI';
                """)
            elif "intelligent" in child.text():
                child.setStyleSheet(f"""
                    color: {text_secondary};
                    font-size: 14px;
                    font-family: 'Segoe UI';
                """)

        self.loading_indicator.thinking_label.setStyleSheet(f"""
            color: {text_tertiary};
            font-size: 13px;
            font-family: 'Segoe UI';
        """)

        self.update_chat_bubbles(theme)


def resource_path(relative_path):
    """Get absolute path to resource, works for dev and PyInstaller."""
    if getattr(sys, "frozen", False):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    icon_path = resource_path("AppIcon.svg")
    app.setWindowIcon(QIcon(icon_path))
    window = ModernChatUI()
    window.setWindowIcon(QIcon(icon_path))
    window.show()
    sys.exit(app.exec())
