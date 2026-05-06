from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel


class LoadingIndicator(QFrame):
    """Loading indicator with animated dots."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground)
        self.dot_count = 0
        self.dot_timer = QTimer()
        self.thinking_label = None
        self.loading_dots_label = None
        self.setup_ui()

    def setup_ui(self):
        """Build loading indicator UI."""
        self.setStyleSheet("background: transparent;")
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 0, 0, 10)
        layout.setAlignment(Qt.AlignmentFlag.AlignLeft)

        self.thinking_label = QLabel("Thinking, this can take a few seconds")
        self.thinking_label.setStyleSheet("""
            color: #808080;
            font-size: 13px;
            font-family: 'Segoe UI';
        """)
        self.thinking_label.setAlignment(Qt.AlignmentFlag.AlignLeft)

        loading_dots = QLabel("   ")
        loading_dots.setObjectName("loadingDots")
        loading_dots.setStyleSheet("""
            #loadingDots {
                color: #3B82F6;
                font-size: 16px;
                font-weight: bold;
            }
        """)
        self.loading_dots_label = loading_dots

        layout.addWidget(self.thinking_label)
        layout.addWidget(self.loading_dots_label)
        layout.addStretch()

    def animate_dots(self):
        """Update dot animation."""
        self.dot_count = (self.dot_count + 1) % 4
        dots = "." * self.dot_count
        spaces = " " * (3 - self.dot_count)
        self.loading_dots_label.setText(dots + spaces)

    def show_loading(self):
        """Start loading animation."""
        self.dot_count = 0
        self.loading_dots_label.setText("   ")
        self.show()
        self.dot_timer.start(500)
        self.dot_timer.timeout.connect(self.animate_dots)

    def hide_loading(self):
        """Stop loading animation."""
        self.dot_timer.stop()
        self.hide()
