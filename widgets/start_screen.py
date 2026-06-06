import os
import sys

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QFrame, QLabel, QVBoxLayout, QWidget, QSizePolicy


def create_start_screen_widget():
    """Create the centered start screen with greeting."""
    container = QFrame()
    container.setObjectName("startScreen")
    container.setStyleSheet("""
        #startScreen {
            background-color: #1E1E1E;
        }
    """)

    main_layout = QVBoxLayout(container)
    main_layout.setContentsMargins(0, 0, 0, 0)
    main_layout.setSpacing(0)

    spacer_top = QWidget()
    spacer_top.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
    main_layout.addWidget(spacer_top)

    content_widget = QWidget()
    content_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
    content_layout = QVBoxLayout(content_widget)
    content_layout.setContentsMargins(40, 0, 40, 0)
    content_layout.setSpacing(16)
    content_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

    logo = QLabel()
    logo.setFixedSize(56, 56)
    if hasattr(sys, '_MEIPASS'):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    icon_pixmap = QPixmap(os.path.join(base_path, "AppIcon.svg"))
    logo.setPixmap(icon_pixmap.scaled(56, 56, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
    content_layout.addWidget(logo, alignment=Qt.AlignmentFlag.AlignCenter)

    greeting_label = QLabel("Hello, I'm Eddie")
    greeting_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    greeting_label.setStyleSheet("""
        color: #FFFFFF;
        font-size: 20px;
        font-weight: 600;
        font-family: 'Segoe UI';
    """)
    content_layout.addWidget(greeting_label)

    subtitle_label = QLabel("Your intelligent assistant. Ask me anything — code, writing, analysis, or just a chat.")
    subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    subtitle_label.setWordWrap(True)
    subtitle_label.setStyleSheet("""
        color: #9CA3AF;
        font-size: 14px;
        line-height: 1.5;
        font-family: 'Segoe UI';
    """)
    content_layout.addWidget(subtitle_label)

    main_layout.addWidget(content_widget)

    spacer_bottom = QWidget()
    spacer_bottom.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
    main_layout.addWidget(spacer_bottom)

    return container
