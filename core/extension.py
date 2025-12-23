# core/extension.py
from PySide6.QtCore import QThread, Signal
import time
from datetime import datetime
import json
from core.clock import get_alarms, play_alarm_sound

class BioRhythm(QThread):
    """
    Handles background tasks like Alarms.
    Repurposed from the old 'main.py' logic.
    """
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
            
            # Reset processed list if minute changes
            copy_processed = list(self.processed_alarms)
            for t in copy_processed:
                if t != now:
                    self.processed_alarms.remove(t)

            time.sleep(1) 

    def deactivate_alarm(self, time_val):
        try:
            with open("mio_memory.json", 'r') as f: 
                data = json.load(f)
            for a in data["alarms"]:
                if a["time"] == time_val: 
                    a["active"] = False
            with open("mio_memory.json", 'w') as f: 
                json.dump(data, f)
        except: pass

    def stop(self):
        self.running = False