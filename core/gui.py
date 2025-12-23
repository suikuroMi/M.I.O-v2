# core/gui.py
import sys
import os
import json
import time
import random
import subprocess
from datetime import datetime
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                               QLineEdit, QPushButton, QLabel, QListWidget, QMenu,
                               QListWidgetItem, QFrame, QFileDialog, QGraphicsDropShadowEffect)
from PySide6.QtCore import Qt, QThread, Signal, QSize, QEvent, QTimer, QPoint
from PySide6.QtGui import QColor, QCursor, QIcon, QFont, QPixmap, QAction, QKeySequence

from core.brain import OokamiMioBrain
from core.clock import get_alarms, play_alarm_sound
from core.persona import MIO_DATA 
from core.paths import get_asset_path  # <--- NEW PATH FINDER MODULE

try:
    from core.ears import AIEars
    from core.recorder import record_audio
    VOICE_AVAILABLE = True
except: 
    VOICE_AVAILABLE = False

# --- WORKERS ---
class ThinkingWorker(QThread):
    finished = Signal(str)
    def __init__(self, brain, user_text, attachment_path=None):
        super().__init__()
        self.brain = brain
        self.user_text = user_text
        self.attachment_path = attachment_path 
    def run(self):
        response = self.brain.think(self.user_text, self.attachment_path)
        self.finished.emit(response)

class ListeningWorker(QThread):
    finished = Signal(str)
    def __init__(self, ears):
        super().__init__()
        self.ears = ears
    def run(self):
        try:
            text = self.ears.listen(record_audio(5))
            self.finished.emit(text)
        except: self.finished.emit("")

class AlarmWorker(QThread):
    alarm_triggered = Signal(str)
    def __init__(self):
        super().__init__()
        self.running = True
        self.processed_alarms = set()
    def run(self):
        while self.running:
            now = datetime.now().strftime("%H:%M")
            alarms = get_alarms()
            for alarm in alarms:
                if alarm["active"] and alarm["time"] == now:
                    if now not in self.processed_alarms:
                        self.alarm_triggered.emit(f"It is {now}!")
                        self.processed_alarms.add(now)
                        self.deactivate_alarm(now)
            # Cleanup processed list if minute changed
            copy_processed = list(self.processed_alarms)
            for t in copy_processed:
                if t != now: self.processed_alarms.remove(t)
            time.sleep(1) 
    def deactivate_alarm(self, time_val):
        try:
            with open("mio_memory.json", 'r') as f: data = json.load(f)
            for a in data["alarms"]:
                if a["time"] == time_val: a["active"] = False
            with open("mio_memory.json", 'w') as f: json.dump(data, f)
        except: pass

# --- CUSTOM WIDGETS ---
class ForcePasteEdit(QLineEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(36)
        self.setPlaceholderText("Message Mio...")
        self.setStyleSheet("""
            QLineEdit {
                background-color: #333; color: white; border-radius: 18px; 
                padding: 0 15px; font-size: 13px; border: 1px solid #444;
            }
            QLineEdit:focus { border: 1px solid #3EA6FF; }
        """)

    def keyPressEvent(self, event):
        if event.matches(QKeySequence.Paste): self.force_clean_paste()
        else: super().keyPressEvent(event)

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        menu.setStyleSheet("QMenu { background: #222; color: white; border: 1px solid #444; } QMenu::item:selected { background: #3EA6FF; }")
        menu.addAction("Cut", self.cut)
        menu.addAction("Copy", self.copy)
        menu.addAction("Paste", self.force_clean_paste)
        menu.exec(event.globalPos())

    def force_clean_paste(self):
        text = QApplication.clipboard().text()
        if text: self.insert(text.replace("\r", "").replace("\n", "").strip())

class ChatMessageBubble(QWidget):
    def __init__(self, author, message, is_owner=False):
        super().__init__()
        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(5, 5, 5, 5)
        self.layout.setSpacing(10)

        avatar = QLabel(author[0].upper())
        avatar.setFixedSize(30, 30)
        bg_color = "#FF4B4B" if is_owner else "#3EA6FF"
        avatar.setStyleSheet(f"background-color: {bg_color}; border-radius: 15px; color: white; font-weight: bold; qproperty-alignment: AlignCenter;")
        
        self.msg_label = QLabel(message)
        self.msg_label.setWordWrap(True)
        self.msg_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.msg_label.setStyleSheet("color: #E0E0E0; font-size: 13px; line-height: 1.4; background-color: transparent;")
        self.msg_label.setFixedWidth(240)

        if is_owner:
            self.layout.addWidget(avatar, alignment=Qt.AlignTop)
            self.layout.addWidget(self.msg_label)
        else:
            self.layout.addWidget(self.msg_label)
            self.layout.addWidget(avatar, alignment=Qt.AlignTop)

# --- CHAT WINDOW ---
class ChatWindow(QWidget):
    # Signal to tell the Avatar to change pose
    request_pose_change = Signal(str)

    def __init__(self, brain, ears):
        super().__init__()
        self.brain = brain
        self.ears = ears
        self.current_attachment = None
        
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.resize(380, 550)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        self.container = QFrame()
        self.container.setStyleSheet("QFrame { background-color: #181818; border: 1px solid #333; border-radius: 12px; }")
        main_layout.addWidget(self.container)
        
        # Header
        l = QVBoxLayout(self.container)
        l.setContentsMargins(0, 0, 0, 0)
        header = QLabel("Ookami Mio")
        header.setFixedHeight(40)
        header.setAlignment(Qt.AlignCenter)
        header.setStyleSheet("color: white; font-weight: bold; border-bottom: 1px solid #333; background: #222; border-top-left-radius: 12px; border-top-right-radius: 12px;")
        l.addWidget(header)
        
        # List
        self.chat_list = QListWidget()
        self.chat_list.setStyleSheet("QListWidget { background: transparent; border: none; }")
        self.chat_list.setVerticalScrollMode(QListWidget.ScrollPerPixel)
        self.chat_list.setSelectionMode(QListWidget.NoSelection)
        l.addWidget(self.chat_list)
        
        # Input Area
        input_frame = QFrame()
        input_frame.setStyleSheet("background: #222; border-bottom-left-radius: 12px; border-bottom-right-radius: 12px;")
        input_layout = QHBoxLayout(input_frame)
        input_layout.setContentsMargins(10, 10, 10, 10)
        
        self.attach_btn = QPushButton("+")
        self.attach_btn.setFixedSize(30, 30)
        self.attach_btn.clicked.connect(self.attach_file)
        self.attach_btn.setStyleSheet("color: #AAA; font-size: 20px; border: none;")
        
        self.input = ForcePasteEdit()
        self.input.returnPressed.connect(self.send)
        
        self.send_btn = QPushButton("➤")
        self.send_btn.setFixedSize(30, 30)
        self.send_btn.clicked.connect(self.send)
        self.send_btn.setStyleSheet("color: #3EA6FF; font-size: 16px; border: none;")
        
        input_layout.addWidget(self.attach_btn)
        input_layout.addWidget(self.input)
        input_layout.addWidget(self.send_btn)
        
        if VOICE_AVAILABLE:
            self.mic_btn = QPushButton("🎤")
            self.mic_btn.setFixedSize(30, 30)
            self.mic_btn.clicked.connect(self.toggle_voice)
            self.mic_btn.setStyleSheet("color: #AAA; font-size: 16px; border: none;")
            input_layout.addWidget(self.mic_btn)

        l.addWidget(input_frame)
        
        intro_text = random.choice(MIO_DATA["greetings"])
        self.add_message("Mio", intro_text, True)

    def add_message(self, author, text, is_owner=False):
        widget = ChatMessageBubble(author, text, is_owner)
        item = QListWidgetItem()
        sz = widget.sizeHint()
        item.setSizeHint(QSize(sz.width(), sz.height() + 10)) 
        self.chat_list.addItem(item)
        self.chat_list.setItemWidget(item, widget)
        self.chat_list.scrollToBottom()

    def attach_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Attach File")
        if file_path:
            self.current_attachment = file_path
            self.input.setPlaceholderText(f"📎 {os.path.basename(file_path)}")

    def toggle_voice(self):
        self.input.setPlaceholderText("Listening...")
        self.input.setEnabled(False)
        self.request_pose_change.emit("listening") # <--- Change Pose
        
        self.mic_worker = ListeningWorker(self.ears)
        self.mic_worker.finished.connect(self.handle_voice)
        self.mic_worker.start()

    def handle_voice(self, text):
        self.input.setEnabled(True)
        self.input.setPlaceholderText("Message Mio...")
        self.request_pose_change.emit("idle") # <--- Reset Pose
        if text:
            self.input.setText(text)
            self.send()

    def send(self):
        text = self.input.text().strip()
        if not text and not self.current_attachment: return
        
        display_text = text if text else f"[File: {os.path.basename(self.current_attachment)}]"
        self.add_message("You", display_text)
        self.input.clear()
        
        self.request_pose_change.emit("thinking") # <--- Change Pose
        
        self.worker = ThinkingWorker(self.brain, text, self.current_attachment)
        self.worker.finished.connect(self.handle_reply)
        self.worker.start()
        self.current_attachment = None

    def handle_reply(self, response):
        self.add_message("Mio", response, True)
        self.request_pose_change.emit("idle") # <--- Reset Pose

# --- MAIN DESKTOP WIDGET ---
class DesktopWidget(QMainWindow):
    def __init__(self):
        super().__init__()
        self.brain = OokamiMioBrain()
        self.ears = AIEars() if VOICE_AVAILABLE else None
        self.drag_pos = None
        self.initial_pos = None

        self.alarm_worker = AlarmWorker()
        self.alarm_worker.alarm_triggered.connect(self.trigger_alarm)
        self.alarm_worker.start()

        # Connect ChatWindow Pose Signals
        self.chat_window = ChatWindow(self.brain, self.ears)
        self.chat_window.request_pose_change.connect(self.set_pose)

        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setGeometry(1200, 500, 150, 220) # Slightly larger for better framing

        self.central = QWidget()
        self.setCentralWidget(self.central)
        l = QVBoxLayout(self.central)
        l.setContentsMargins(0,0,0,0)

        self.avatar = QLabel()
        l.addWidget(self.avatar)
        
        # Initialize Pose
        self.current_pose = "idle"
        self.set_pose("idle")
        
        self.position_widget()

    def set_pose(self, pose_name):
        """Swaps the avatar image based on state."""
        self.current_pose = pose_name
        
        # Map poses to filenames (Change these names to match your files!)
        poses = {
            "idle": "mio_idle.png",
            "thinking": "mio_think.png",
            "listening": "mio_listen.png",
            "happy": "mio_happy.png"
        }
        
        filename = poses.get(pose_name, "mio_idle.png")
        
        # 1. Try finding the specific pose
        full_path = get_asset_path(filename)
        
        # 2. Fallback: If 'mio_think.png' doesn't exist, use 'mio_idle.png'
        if not os.path.exists(full_path):
            full_path = get_asset_path("mio_idle.png")
        
        self.load_avatar_image(full_path)

    def load_avatar_image(self, path):
        if os.path.exists(path):
            pixmap = QPixmap(path)
            # Smooth scaling
            scaled = pixmap.scaled(150, 220, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.avatar.setPixmap(scaled)
            
            # Add Shadow
            shadow = QGraphicsDropShadowEffect()
            shadow.setBlurRadius(20)
            shadow.setColor(QColor(0,0,0, 180))
            shadow.setOffset(0, 0)
            self.avatar.setGraphicsEffect(shadow)
        else:
            # Ultimate Fallback (No images found)
            self.avatar.setText("🐺")
            self.avatar.setStyleSheet("font-size: 60px; color: #3EA6FF; qproperty-alignment: AlignCenter;")

    def position_widget(self):
        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.width() - 180, screen.height() - 280)

    def trigger_alarm(self, msg):
        play_alarm_sound()
        self.chat_window.add_message("System", f"⏰ ALARM: {msg}", True)
        self.set_pose("happy")
        if not self.chat_window.isVisible(): self.chat_window.show()

    def show_context_menu(self, pos):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu { background-color: rgba(30, 30, 30, 0.95); color: white; border: 1px solid #444; border-radius: 10px; padding: 5px; }
            QMenu::item { padding: 8px 20px; border-radius: 5px; font-size: 14px; }
            QMenu::item:selected { background-color: #3EA6FF; color: white; }
        """)
        menu.addAction("🔄 Refresh Brain", self.restart_app)
        menu.addSeparator()
        menu.addAction("💤 Sleep (Exit)", QApplication.instance().quit)
        menu.exec(QCursor.pos())

    def restart_app(self):
        main_script = os.path.abspath("main.py")
        subprocess.Popen([sys.executable, main_script])
        QApplication.quit()

    # --- DRAG LOGIC ---
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            self.initial_pos = self.pos()

    def mouseMoveEvent(self, event):
        if self.drag_pos:
            self.move(event.globalPosition().toPoint() - self.drag_pos)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            # If clicked (not dragged), toggle chat
            if self.pos() == self.initial_pos:
                if self.chat_window.isVisible(): 
                    self.chat_window.hide()
                else:
                    g = self.geometry()
                    # Position chat window relative to avatar
                    self.chat_window.move(g.x() - 390, g.y() - 200)
                    self.chat_window.show()
                    self.chat_window.raise_()
            self.drag_pos = None
        elif event.button() == Qt.RightButton:
            self.show_context_menu(event.globalPosition().toPoint())