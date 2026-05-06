from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import QFrame, QPushButton, QGraphicsDropShadowEffect, QHBoxLayout, QTextEdit

THEMES = {
    "dark": {
        "input_bg": "#27272A", "input_border": "#3F3F46",
        "text": "#E0E0E0", "placeholder": "#808080",
    },
    "light": {
        "input_bg": "#FFFFFF", "input_border": "#D1D5DB",
        "text": "#111827", "placeholder": "#9CA3AF",
    },
    "default": {
        "input_bg": "#27272A", "input_border": "#3F3F46",
        "text": "#E0E0E0", "placeholder": "#808080",
    },
}


class InputArea(QFrame):
    """Input area with text field and send button."""

    def __init__(self, parent=None, theme="default"):
        super().__init__(parent)
        self.text_input = None
        self.send_btn = None
        self.theme = theme
        self.setup_ui()

    def setup_ui(self):
        """Build input area UI."""
        t = THEMES.get(self.theme, THEMES["default"])

        self.setObjectName("inputFrame")
        self.setStyleSheet("""
            #inputFrame {
                background-color: transparent;
            }
        """)
        self.setFixedHeight(90)

        input_wrapper = QHBoxLayout(self)
        input_wrapper.setContentsMargins(20, 10, 20, 10)
        input_wrapper.setAlignment(Qt.AlignmentFlag.AlignCenter)

        input_container = QFrame()
        input_container.setObjectName("inputContainer")
        input_container.setStyleSheet(f"""
            #inputContainer {{
                background-color: {t["input_bg"]};
                border: 1px solid {t["input_border"]};
                border-radius: 24px;
            }}
        """)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 40 if self.theme == "light" else 80))
        input_container.setGraphicsEffect(shadow)

        input_layout = QHBoxLayout(input_container)
        input_layout.setContentsMargins(8, 6, 6, 6)
        input_layout.setSpacing(4)

        self.text_input = QTextEdit()
        self.text_input.setObjectName("chatInput")
        self.text_input.setPlaceholderText("Message Eddie...")
        self.text_input.setFixedHeight(46)
        self.text_input.setStyleSheet(f"""
            #chatInput {{
                background-color: transparent;
                border: none;
                color: {t["text"]};
                font-size: 15px;
                font-family: 'Segoe UI';
                padding: 8px 12px;
            }}
            #chatInput:focus {{
                border: none;
                outline: none;
            }}
            #chatInput::placeholder {{
                color: {t["placeholder"]};
            }}
        """)

        self.send_btn = QPushButton()
        self.send_btn.setObjectName("sendBtn")
        self.send_btn.setFixedSize(36, 36)
        self.send_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.send_btn.setStyleSheet("""
            #sendBtn {
                background-color: #3F3F46;
                border: none;
                border-radius: 18px;
            }
        """)
        send_icon = self.style().standardIcon(self.style().StandardPixmap.SP_ArrowRight)
        self.send_btn.setIcon(send_icon)
        self.send_btn.setIconSize(QSize(18, 18))

        input_layout.addWidget(self.text_input, stretch=1)
        input_layout.addWidget(self.send_btn)

        input_wrapper.addWidget(input_container)
