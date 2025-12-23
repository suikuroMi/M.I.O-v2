# core/alarm_ui.py
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QFrame
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QCursor

class AlarmPopup(QWidget):
    def __init__(self, message, on_close_callback=None):
        super().__init__()
        self.on_close_callback = on_close_callback
        
        # Window Setup
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(300, 200)
        
        # Layout
        main_layout = QVBoxLayout(self)
        self.container = QFrame()
        self.container.setStyleSheet("""
            QFrame {
                background-color: #1F1F1F;
                border: 2px solid #FFD700;
                border-radius: 15px;
            }
        """)
        main_layout.addWidget(self.container)
        
        content_layout = QVBoxLayout(self.container)
        
        # Title
        title = QLabel("⏰ ALARM")
        title.setStyleSheet("color: #FFD700; font-weight: bold; font-size: 18px; border: none;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        content_layout.addWidget(title)
        
        # Message
        self.msg_label = QLabel(message)
        self.msg_label.setWordWrap(True)
        self.msg_label.setStyleSheet("color: white; font-size: 14px; border: none;")
        self.msg_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        content_layout.addWidget(self.msg_label)
        
        # Close Button
        self.btn = QPushButton("Wake up!")
        self.btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.btn.clicked.connect(self.close_alarm)
        self.btn.setStyleSheet("""
            QPushButton {
                background-color: #FF4B4B;
                color: white;
                font-weight: bold;
                border-radius: 10px;
                padding: 8px;
            }
            QPushButton:hover { background-color: #FF6B6B; }
        """)
        content_layout.addWidget(self.btn)

    def close_alarm(self):
        if self.on_close_callback:
            self.on_close_callback()
        self.close()