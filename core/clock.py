# core/clock.py
import json
import os
import time
import winsound
from datetime import datetime

MEMORY_FILE = "mio_memory.json"

def get_alarms():
    """Reads alarms from memory."""
    try:
        if os.path.exists(MEMORY_FILE):
            with open(MEMORY_FILE, 'r') as f:
                data = json.load(f)
                return data.get("alarms", [])
    except: return []
    return []

def save_alarm(time_str):
    """Saves a new alarm to memory."""
    try:
        data = {}
        if os.path.exists(MEMORY_FILE):
            with open(MEMORY_FILE, 'r') as f: data = json.load(f)
        
        if "alarms" not in data: data["alarms"] = []
        
        # Add new alarm
        data["alarms"].append({"time": time_str, "active": True})
        
        with open(MEMORY_FILE, 'w') as f: json.dump(data, f, indent=4)
        return True
    except: return False

def play_alarm_sound():
    """Plays audio. Prioritizes 'alarm.wav', falls back to Windows System Sound."""
    try:
        if os.path.exists("alarm.wav"):
            # Play user custom file
            winsound.PlaySound("alarm.wav", winsound.SND_FILENAME | winsound.SND_ASYNC)
        else:
            winsound.PlaySound("SystemHand", winsound.SND_ALIAS | winsound.SND_ASYNC)
    except Exception as e:
        print(f"Sound Error: {e}")