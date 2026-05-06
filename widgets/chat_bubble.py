from PyQt6.QtCore import QRect, QSize, Qt
from PyQt6.QtGui import QFont, QFontMetrics
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QSizePolicy

from utils.markdown_converter import markdown_to_html


class ChatBubble(QFrame):
    """Chat message bubble widget."""

    MAX_WIDTH = 600
    MARGIN = 14
    PADDING = 10

    THEMES = {
        "dark": {"user_bg": "#3B82F6", "ai_bg": "#27272A", "ai_text": "#E4E4E7", "user_text": "#FFFFFF"},
        "light": {"user_bg": "#3B82F6", "ai_bg": "#F3F4F6", "ai_text": "#111827", "user_text": "#FFFFFF"},
        "default": {"user_bg": "#3B82F6", "ai_bg": "#27272A", "ai_text": "#E4E4E7", "user_text": "#FFFFFF"},
    }

    def __init__(self, text, is_user=True, theme="default", parent=None):
        super().__init__(parent)
        self.is_user = is_user
        self.text = text
        self.theme = theme
        self._bubble = None
        self._label = None
        self._text_width = 0
        self._text_height = 0
        self.setup_ui()
        self._compute_text_size()

    def setup_ui(self):
        """Build the bubble UI layout."""
        colors = self.THEMES.get(self.theme, self.THEMES["default"])

        self._outer_layout = QHBoxLayout(self)
        self._outer_layout.setContentsMargins(0, 4, 0, 4)
        self._outer_layout.setSpacing(0)

        self._bubble = QFrame()
        self._bubble.setFrameShape(QFrame.Shape.NoFrame)
        self._bubble.setSizePolicy(
            QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred
        )

        bubble_layout = QVBoxLayout(self._bubble)
        bubble_layout.setContentsMargins(
            self.MARGIN, self.PADDING, self.MARGIN, self.PADDING
        )
        bubble_layout.setSpacing(0)

        self._label = QLabel(self.text)
        self._label.setWordWrap(True)
        self._label.setFont(QFont("Segoe UI", 10))
        self._label.setTextFormat(Qt.TextFormat.PlainText)
        self._label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self._label.setOpenExternalLinks(True)
        bubble_layout.addWidget(self._label)

        if self.is_user:
            self._label.setTextFormat(Qt.TextFormat.PlainText)
            self._label.setText(self.text)
            self._bubble.setStyleSheet(f"""
                QFrame {{
                    background-color: {colors["user_bg"]};
                    border-radius: 16px;
                }}
                QLabel {{
                    color: {colors["user_text"]};
                }}
            """)
            self._outer_layout.addWidget(
                self._bubble, alignment=Qt.AlignmentFlag.AlignRight
            )
        else:
            self._label.setTextFormat(Qt.TextFormat.RichText)
            self._label.setText(markdown_to_html(self.text))
            self._label.setMaximumWidth(self.MAX_WIDTH - (2 * self.MARGIN))
            self._bubble.setStyleSheet(f"""
                QFrame {{
                    background-color: {colors["ai_bg"]};
                    border-radius: 16px;
                }}
                QLabel {{
                    color: {colors["ai_text"]};
                }}
            """)
            self._outer_layout.addWidget(
                self._bubble, alignment=Qt.AlignmentFlag.AlignLeft
            )

    def _compute_text_size(self):
        """Calculate text dimensions for proper sizing."""
        font = QFont("Segoe UI", 10)
        fm = QFontMetrics(font)
        available = self.MAX_WIDTH - (2 * self.MARGIN)
        rect = fm.boundingRect(
            QRect(0, 0, available, 100000), Qt.TextFlag.TextWordWrap, self.text
        )
        self._text_width = rect.width()
        self._text_height = rect.height()

        w = min(max(self._text_width, 40), self.MAX_WIDTH) + (2 * self.MARGIN)
        h = self._text_height + (2 * self.PADDING)

        if self.is_user:
            self._bubble.setFixedSize(w, h)

    def sizeHint(self):
        w = min(max(self._text_width, 40), self.MAX_WIDTH) + (2 * self.MARGIN)
        h = self._text_height + (2 * self.PADDING)
        return QSize(w, h)
