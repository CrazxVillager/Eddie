from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit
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


class RenameDialog(QDialog):
    """Rename dialog window."""

    def __init__(self, parent=None, current_name="", theme="default"):
        super().__init__(parent)
        self.setWindowTitle("Rename Chat")
        self.setFixedSize(320, 140)
        self.theme = theme
        self.new_name = None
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

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        label = QLabel("Enter new name:")
        label.setStyleSheet(f"font-size: 13px; color: {t['secondary']};")
        layout.addWidget(label)

        self.line_edit = QLineEdit()
        self.line_edit.setText(self.new_name or "")
        self.line_edit.setFixedHeight(36)
        self.line_edit.setStyleSheet(f"""
            QLineEdit {{
                background-color: {t["input_bg"]};
                color: {t["text"]};
                border: 1px solid {t["input_border"]};
                border-radius: 6px;
                padding: 6px 10px;
                font-family: 'Segoe UI';
            }}
            QLineEdit:focus {{
                border: 1px solid {t["btn_bg"]};
            }}
        """)
        self.line_edit.setText(self.new_name if self.new_name else "")
        layout.addWidget(self.line_edit)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(8)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedWidth(80)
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

        ok_btn = QPushButton("OK")
        ok_btn.setFixedWidth(80)
        ok_btn.setStyleSheet(f"""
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
        ok_btn.clicked.connect(self.on_ok)

        btn_layout.addStretch()
        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(ok_btn)
        layout.addLayout(btn_layout)

        self.line_edit.returnPressed.connect(self.on_ok)
        self.line_edit.selectAll()
        self.line_edit.setFocus()

    def on_ok(self):
        name = self.line_edit.text().strip()
        if name:
            self.new_name = name
            self.accept()
