from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame, QScrollArea
)

THEMES = {
    "dark": {
        "bg": "#1E1E1E", "text": "#E4E4E7", "secondary": "#A1A1AA",
        "input_bg": "#27272A", "input_border": "#3F3F46",
        "btn_bg": "#3B82F6", "btn_hover": "#2563EB",
        "cancel_bg": "#27272A", "cancel_hover": "#3F3F46",
        "card_bg": "#27272A",
    },
    "light": {
        "bg": "#F9FAFB", "text": "#111827", "secondary": "#6B7280",
        "input_bg": "#FFFFFF", "input_border": "#D1D5DB",
        "btn_bg": "#3B82F6", "btn_hover": "#2563EB",
        "cancel_bg": "#F3F4F6", "cancel_hover": "#E5E7EB",
        "card_bg": "#FFFFFF",
    },
    "default": {
        "bg": "#1E1E1E", "text": "#E4E4E7", "secondary": "#A1A1AA",
        "input_bg": "#27272A", "input_border": "#3F3F46",
        "btn_bg": "#3B82F6", "btn_hover": "#2563EB",
        "cancel_bg": "#27272A", "cancel_hover": "#3F3F46",
        "card_bg": "#27272A",
    },
}

STEPS = [
    ("1. Start a New Chat", "Click the menu button (☰) in the top-left corner and select 'New Chat' to begin a fresh conversation."),
    ("2. Type Your Message", "Type your question or prompt in the text input field at the bottom of the window."),
    ("3. Send Your Message", "Click the send button or press Enter to submit your message. Use Shift+Enter for a new line."),
    ("4. View the AI Response", "Eddie will process your message and display a response. Loading indicators show while the AI is thinking."),
    ("5. Switch Between Chats", "Use the sidebar on the left to switch between existing conversations or create new ones."),
    ("6. Save Chats as Text", "Export any chat as a .txt file via the top-right menu or by right-clicking a chat in the sidebar and selecting 'Save Chat as .txt'."),
    ("7. Change the Theme", "Open the menu and select 'Settings' to switch between Dark, Light, and Default themes. Your preference is saved automatically."),
]


class TutorialDialog(QDialog):
    """Tutorial dialog window."""

    def __init__(self, parent=None, theme="default"):
        super().__init__(parent)
        self.setWindowTitle("Tutorial")
        self.setFixedSize(500, 450)
        self.theme = theme
        self.setup_ui()

    def setup_ui(self):
        t = THEMES.get(self.theme, THEMES["default"])

        self.setStyleSheet(f"""
            QDialog {{
                background-color: {t["bg"]};
            }}
            QLabel {{
                color: {t["text"]};
                font-family: 'Segoe UI';
            }}
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(16)

        title = QLabel("Getting Started with Eddie")
        title.setStyleSheet("font-size: 20px; font-weight: 700;")
        main_layout.addWidget(title)

        subtitle = QLabel("Follow these steps to make the most of your experience.")
        subtitle.setStyleSheet(f"font-size: 13px; color: {t['secondary']};")
        main_layout.addWidget(subtitle)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                background-color: transparent;
                border: none;
            }
            QScrollBar:vertical {
                background-color: transparent;
                width: 6px;
                border: none;
            }
            QScrollBar::handle:vertical {
                background-color: #3F3F46;
                border-radius: 3px;
                min-height: 20px;
            }
        """)

        steps_container = QFrame()
        steps_layout = QVBoxLayout(steps_container)
        steps_layout.setContentsMargins(0, 8, 0, 8)
        steps_layout.setSpacing(12)

        for step_title, step_desc in STEPS:
            card = self._create_step_card(step_title, step_desc, t)
            steps_layout.addWidget(card)

        steps_layout.addStretch()
        scroll.setWidget(steps_container)
        main_layout.addWidget(scroll)

        close_btn = QPushButton("Got it!")
        close_btn.setFixedWidth(120)
        close_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {t["btn_bg"]};
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px;
                font-size: 14px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background-color: {t["btn_hover"]};
            }}
        """)
        close_btn.clicked.connect(self.accept)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(close_btn)
        main_layout.addLayout(btn_layout)

    def _create_step_card(self, title, description, theme):
        card = QFrame()
        card.setFixedHeight(80)
        card.setStyleSheet(f"""
            QFrame {{
                background-color: {theme["card_bg"]};
                border-radius: 8px;
            }}
        """)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(4)

        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 14px; font-weight: 600;")
        layout.addWidget(title_label)

        desc_label = QLabel(description)
        desc_label.setWordWrap(True)
        desc_label.setStyleSheet(f"font-size: 12px; color: {theme['secondary']};")
        layout.addWidget(desc_label)

        return card
