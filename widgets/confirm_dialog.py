from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton
)

THEMES = {
    "dark": {
        "bg": "#1E1E1E", "text": "#E4E4E7", "secondary": "#A1A1AA",
        "input_bg": "#27272A", "input_border": "#3F3F46",
        "btn_bg": "#3B82F6", "btn_hover": "#2563EB",
        "cancel_bg": "#27272A", "cancel_hover": "#3F3F46",
        "danger_bg": "#EF4444", "danger_hover": "#DC2626",
    },
    "light": {
        "bg": "#F9FAFB", "text": "#111827", "secondary": "#6B7280",
        "input_bg": "#FFFFFF", "input_border": "#D1D5DB",
        "btn_bg": "#3B82F6", "btn_hover": "#2563EB",
        "cancel_bg": "#F3F4F6", "cancel_hover": "#E5E7EB",
        "danger_bg": "#EF4444", "danger_hover": "#DC2626",
    },
    "default": {
        "bg": "#1E1E1E", "text": "#E4E4E7", "secondary": "#A1A1AA",
        "input_bg": "#27272A", "input_border": "#3F3F46",
        "btn_bg": "#3B82F6", "btn_hover": "#2563EB",
        "cancel_bg": "#27272A", "cancel_hover": "#3F3F46",
        "danger_bg": "#EF4444", "danger_hover": "#DC2626",
    },
}


class ConfirmDialog(QDialog):
    """Themed confirmation dialog."""

    def __init__(self, parent=None, title="", message="", theme="default"):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setFixedSize(360, 140)
        self.theme = theme
        self.setup_ui(message)

    def setup_ui(self, message):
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

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        msg_label = QLabel(message)
        msg_label.setWordWrap(True)
        msg_label.setStyleSheet("font-size: 14px;")
        layout.addWidget(msg_label)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(8)

        no_btn = QPushButton("No")
        no_btn.setFixedWidth(80)
        no_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {t["cancel_bg"]};
                color: {t["text"]};
                border: 1px solid {t["input_border"]};
                border-radius: 6px;
                padding: 8px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background-color: {t["cancel_hover"]};
            }}
        """)
        no_btn.clicked.connect(self.reject)

        yes_btn = QPushButton("Yes")
        yes_btn.setFixedWidth(80)
        yes_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {t["danger_bg"]};
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background-color: {t["danger_hover"]};
            }}
        """)
        yes_btn.clicked.connect(self.accept)

        btn_layout.addStretch()
        btn_layout.addWidget(no_btn)
        btn_layout.addWidget(yes_btn)
        layout.addLayout(btn_layout)
