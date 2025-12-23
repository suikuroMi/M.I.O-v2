# core/extended_tools.py
import psutil
import socket
import shutil
import os
import time
import random
import string
import requests
import platform
import math
import tempfile
import threading
import json
import re # Added for number extraction
from datetime import datetime

# --- CRITICAL IMPORTS ---
try:
    import pyautogui
except ImportError:
    pyautogui = None
    print("⚠️ Warning: pyautogui not found. Screenshots will fail.")

try:
    import qrcode
except ImportError:
    qrcode = None

# --- SCREENSHOT LOGIC (UPDATED) ---
def take_screenshot():
    if not pyautogui: return "❌ Error: pyautogui not installed."
    
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    folder = os.path.join(desktop, "Mio_Screenshot")
    
    if not os.path.exists(folder):
        os.makedirs(folder)
    
    # Smart Numbering Logic
    existing_files = os.listdir(folder)
    max_num = 0
    for f in existing_files:
        # Look for "Mio_Snap_X.png"
        match = re.match(r"Mio_Snap_(\d+)\.png", f)
        if match:
            num = int(match.group(1))
            if num > max_num: max_num = num
            
    next_num = max_num + 1
    filename = f"Mio_Snap_{next_num}.png"
    save_path = os.path.join(folder, filename)
    
    try:
        screenshot = pyautogui.screenshot()
        screenshot.save(save_path)
        return f"📸 Saved: Mio_Snap_{next_num}.png"
    except Exception as e:
        return f"❌ Failed: {e}"

# --- SYSTEM MONITORING ---
def get_running_processes():
    procs = []
    for p in psutil.process_iter(['pid', 'name']):
        try: procs.append(p)
        except: pass
    for p in procs:
        try: p.cpu_percent()
        except: pass
    time.sleep(0.5)
    data = []
    for p in procs:
        try:
            usage = p.cpu_percent()
            name = p.info.get('name', 'Unknown')
            pid = p.info.get('pid', 0)
            if pid != 0:
                data.append({'name': name, 'pid': pid, 'cpu': usage})
        except: pass
    data.sort(key=lambda x: x['cpu'], reverse=True)
    result = "TOP PROCESSES:\n"
    for p in data[:5]:
        result += f"- {p['name']} (PID: {p['pid']}) CPU: {p['cpu']}%\n"
    return result

def get_network_info():
    try:
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)
        return f"Host: {hostname} | Local IP: {local_ip}"
    except: return "Network info unavailable"

def minimize_windows():
    if not pyautogui: return "❌ Error: pyautogui not installed."
    pyautogui.hotkey('win', 'd')
    return "Desktop shown."

# --- UTILITIES ---
def generate_password(length=12):
    chars = string.ascii_letters + string.digits + "!@#$%^&*"
    try: length = int(length)
    except: length = 12
    pwd = ''.join(random.choice(chars) for _ in range(length))
    return f"🔑 Password: {pwd}"

def make_qr_code(data):
    if not qrcode: return "Error: qrcode library not installed."
    save_path = os.path.join(os.path.expanduser("~"), "Desktop", "Mio_QR.png")
    qr = qrcode.make(data)
    qr.save(save_path)
    return f"📱 QR saved to Desktop."

def clean_temp_files():
    temp_dir = tempfile.gettempdir()
    cleaned = 0
    try:
        for filename in os.listdir(temp_dir):
            file_path = os.path.join(temp_dir, filename)
            try:
                if os.path.isfile(file_path) or os.path.islink(file_path):
                    os.unlink(file_path)
                    cleaned += 1
                elif os.path.isdir(file_path):
                    shutil.rmtree(file_path)
                    cleaned += 1
            except: pass
        return f"🧹 Cleaned {cleaned} temp files."
    except Exception as e: return f"Error: {e}"

def focus_mode(minutes=25):
    try:
        minutes = int(minutes)
        def timer():
            time.sleep(minutes * 60)
            if platform.system() == "Windows":
                import winsound
                winsound.Beep(1000, 1000)
        thread = threading.Thread(target=timer)
        thread.daemon = True
        thread.start()
        return f"⏰ Timer set for {minutes}m."
    except: return "❌ Invalid time."

def get_weather(arg=None):
    try:
        w_resp = requests.get(f"https://wttr.in?format=3", timeout=3)
        return f"Weather: {w_resp.text.strip()}"
    except: return "No weather info."

# --- ROUTER ---
def run_extended_command(cmd, arg=None):
    cmd = cmd.lower().strip()
    
    if cmd in ["snapshot", "screenie", "printscreen"]: return take_screenshot()

    if cmd == "screenshot": return take_screenshot()
    if cmd == "minimize": return minimize_windows()
    if cmd == "clean": return clean_temp_files()
    if cmd == "weather": return get_weather(arg)
    if cmd == "password": return generate_password(arg)
    if cmd == "qr": return make_qr_code(arg)
    if cmd == "processes": return get_running_processes()
    if cmd == "network": return get_network_info()
    if cmd == "focus": return focus_mode(arg)

    if cmd in ["file", "move", "copy", "delete", "create"]:
        return "❌ WRONG TOOL. Use [MOVE], [WRITE], or [MKDIR] instead."
    if cmd in ["git", "push", "commit"]:
        return "❌ WRONG TOOL. Use [GITHUB] instead."

    return f"❌ Unknown utility command: '{cmd}'."