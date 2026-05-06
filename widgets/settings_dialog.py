from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QPushButton, QFrame, QLineEdit
)

THEMES = {
    "dark": {
        "bg": "#1E1E1E", "text": "#E4E4E7", "secondary": "#A1A1AA",
        "input_bg": "#27272A", "input_border": "#3F3F46",
        "btn_bg": "#3B82F6", "btn_hover": "#2563EB",
        "cancel_bg": "#27272A", "cancel_hover": "#3F3F46",
    },
    "light": {
        "bg": "#F9FAFB", "text": "#111827", "secondary": "#6B7280",
        "input_bg": "#FFFFFF", "input_border": "#D1D5DB",
        "btn_bg": "#3B82F6", "btn_hover": "#2563EB",
        "cancel_bg": "#F3F4F6", "cancel_hover": "#E5E7EB",
    },
    "default": {
        "bg": "#1E1E1E", "text": "#E4E4E7", "secondary": "#A1A1AA",
        "input_bg": "#27272A", "input_border": "#3F3F46",
        "btn_bg": "#3B82F6", "btn_hover": "#2563EB",
        "cancel_bg": "#27272A", "cancel_hover": "#3F3F46",
    },
}


class SettingsDialog(QDialog):
    """Settings dialog window."""

    def __init__(self, parent=None, theme="default", existing_api_key=""):
        super().__init__(parent)
        self.setWindowTitle("Settings")
        self.setFixedSize(400, 280)
        self.theme_callback = None
        self.api_key_callback = None
        self.theme = theme
        self.existing_api_key = existing_api_key
        self.setup_ui()

    def setup_ui(self):
        """Build settings UI."""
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
        main_layout.setSpacing(20)

        section_title = QLabel("Appearance")
        section_title.setStyleSheet("font-size: 16px; font-weight: 600; color: #FFFFFF;" if self.theme != "light" else "font-size: 16px; font-weight: 600; color: #111827;")
        main_layout.addWidget(section_title)

        theme_row = QHBoxLayout()
        theme_row.setSpacing(12)

        theme_label = QLabel("Theme")
        theme_label.setStyleSheet(f"font-size: 14px; color: {t['secondary']};")

        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Default", "Dark", "Light"])
        self.theme_combo.setFixedWidth(120)
        self.theme_combo.setStyleSheet(f"""
            QComboBox {{
                background-color: {t["input_bg"]};
                color: {t["text"]};
                border: 1px solid {t["input_border"]};
                border-radius: 6px;
                padding: 6px 10px;
                font-family: 'Segoe UI';
            }}
            QComboBox::drop-down {{
                border: none;
                width: 20px;
            }}
            QComboBox QAbstractItemView {{
                background-color: {t["input_bg"]};
                color: {t["text"]};
                border: 1px solid {t["input_border"]};
                selection-background-color: {t["cancel_hover"]};
            }}
        """)

        theme_row.addWidget(theme_label)
        theme_row.addStretch()
        theme_row.addWidget(self.theme_combo)
        main_layout.addLayout(theme_row)

        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFrameShadow(QFrame.Shadow.Sunken)
        separator.setStyleSheet(f"color: {t['input_border']};")
        main_layout.addWidget(separator)

        api_section = QLabel("API")
        api_section.setStyleSheet(f"font-size: 16px; font-weight: 600; color: {'#FFFFFF' if self.theme != 'light' else '#111827'};")
        main_layout.addWidget(api_section)

        api_row = QHBoxLayout()
        api_row.setSpacing(12)

        api_label = QLabel("OpenRouter Key")
        api_label.setStyleSheet(f"font-size: 14px; color: {t['secondary']};")

        self.api_key_input = QLineEdit()
        self.api_key_input.setPlaceholderText("sk-or-v1-...")
        self.api_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        if self.existing_api_key:
            self.api_key_input.setText(self.existing_api_key)
        self.api_key_input.setFixedHeight(32)
        self.api_key_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {t["input_bg"]};
                color: {t["text"]};
                border: 1px solid {t["input_border"]};
                border-radius: 6px;
                padding: 0 10px;
                font-size: 13px;
                font-family: 'Segoe UI';
            }}
            QLineEdit:focus {{
                border: 1px solid {t["btn_bg"]};
            }}
        """)

        api_row.addWidget(api_label)
        api_row.addWidget(self.api_key_input, stretch=1)
        main_layout.addLayout(api_row)

        main_layout.addStretch()

        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(8)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedWidth(100)
        cancel_btn.setStyleSheet(f"""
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
        cancel_btn.clicked.connect(self.reject)

        save_btn = QPushButton("Save")
        save_btn.setFixedWidth(100)
        save_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {t["btn_bg"]};
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background-color: {t["btn_hover"]};
            }}
        """)
        save_btn.clicked.connect(self.on_save)

        buttons_layout.addStretch()
        buttons_layout.addWidget(cancel_btn)
        buttons_layout.addWidget(save_btn)
        main_layout.addLayout(buttons_layout)

    def on_save(self):
        """Handle save button click."""
        theme = self.theme_combo.currentText().lower()
        if self.theme_callback:
            self.theme_callback(theme)
        api_key = self.api_key_input.text().strip()
        if self.api_key_callback:
            self.api_key_callback(api_key)
        self.accept()

    def set_theme_callback(self, callback):
        """Set callback for theme changes."""
        self.theme_callback = callback

    def set_current_theme(self, theme):
        """Set the current theme selection."""
        index = self.theme_combo.findText(theme.capitalize(), Qt.MatchFlag.MatchExactly)
        if index >= 0:
            self.theme_combo.setCurrentIndex(index)

    def set_api_key_callback(self, callback):
        """Set callback for API key changes."""
        self.api_key_callback = callback
