from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton
)


class ApiKeyDialog(QDialog):
    """Dialog for entering OpenRouter API key."""

    def __init__(self, parent=None, theme="default", existing_key=""):
        super().__init__(parent)
        self.setWindowTitle("API Key Required")
        self.setFixedSize(450, 220)
        self.setModal(True)
        self.theme = theme
        self.existing_key = existing_key
        self.setup_ui()

    def setup_ui(self):
        """Build API key dialog UI."""
        dark = self.theme != "light"
        bg = "#1E1E1E" if dark else "#F9FAFB"
        text = "#E4E4E7" if dark else "#111827"
        secondary = "#A1A1AA" if dark else "#6B7280"
        input_bg = "#27272A" if dark else "#FFFFFF"
        input_border = "#3F3F46" if dark else "#D1D5DB"
        btn_bg = "#3B82F6"
        btn_hover = "#2563EB"
        cancel_bg = "#27272A" if dark else "#F3F4F6"
        cancel_hover = "#3F3F46" if dark else "#E5E7EB"

        self.setStyleSheet(f"""
            QDialog {{
                background-color: {bg};
            }}
            QLabel {{
                color: {text};
                font-family: 'Segoe UI';
            }}
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(16)

        title = QLabel("OpenRouter API Key")
        title.setStyleSheet("font-size: 18px; font-weight: 600;")
        main_layout.addWidget(title)

        description = QLabel(
            "Please enter your OpenRouter API key to use Eddie AI. "
            "You can get one at openrouter.ai. Your key is saved locally."
        )
        description.setWordWrap(True)
        description.setStyleSheet(f"font-size: 13px; color: {secondary};")
        main_layout.addWidget(description)

        self.api_key_input = QLineEdit()
        self.api_key_input.setPlaceholderText("sk-or-v1-...")
        self.api_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        if self.existing_key:
            self.api_key_input.setText(self.existing_key)
        self.api_key_input.setFixedHeight(40)
        self.api_key_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {input_bg};
                color: {text};
                border: 1px solid {input_border};
                border-radius: 8px;
                padding: 0 12px;
                font-size: 14px;
                font-family: 'Segoe UI';
            }}
            QLineEdit:focus {{
                border: 1px solid {btn_bg};
            }}
        """)
        main_layout.addWidget(self.api_key_input)

        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(8)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedWidth(100)
        cancel_btn.setFixedHeight(36)
        cancel_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {cancel_bg};
                color: {text};
                border: 1px solid {input_border};
                border-radius: 6px;
                font-size: 13px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background-color: {cancel_hover};
            }}
        """)
        cancel_btn.clicked.connect(self.reject)

        save_btn = QPushButton("Save")
        save_btn.setFixedWidth(100)
        save_btn.setFixedHeight(36)
        save_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {btn_bg};
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 13px;
                font-family: 'Segoe UI';
            }}
            QPushButton:hover {{
                background-color: {btn_hover};
            }}
        """)
        save_btn.clicked.connect(self.on_save)

        buttons_layout.addStretch()
        buttons_layout.addWidget(cancel_btn)
        buttons_layout.addWidget(save_btn)
        main_layout.addLayout(buttons_layout)

    def on_save(self):
        """Handle save button click."""
        api_key = self.api_key_input.text().strip()
        if not api_key:
            return
        self.accept()

    def get_api_key(self):
        """Return the entered API key."""
        return self.api_key_input.text().strip()
