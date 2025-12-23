# core/productivity.py
import json
import os
import time
from datetime import datetime

# Paths
SNIPPETS_FILE = "mio_snippets.json"
HISTORY_FILE = "mio_history.log"

# --- 1. SNIPPET MANAGER ---
def manage_snippet(action, name, content=None):
    """Save, Load, or List code snippets."""
    try:
        # Load existing snippets
        if os.path.exists(SNIPPETS_FILE):
            with open(SNIPPETS_FILE, 'r') as f:
                snippets = json.load(f)
        else:
            snippets = {}

        action = action.lower()

        # SAVE
        if action == "save":
            if not content: return "❌ Error: No content provided to save."
            snippets[name] = content
            with open(SNIPPETS_FILE, 'w') as f:
                json.dump(snippets, f, indent=2)
            return f"✅ Snippet '{name}' saved!"

        # LOAD
        elif action == "load":
            if name in snippets:
                return f"📋 SNIPPET '{name}':\n\n{snippets[name]}"
            return f"❌ Snippet '{name}' not found."

        # LIST
        elif action == "list":
            if not snippets: return "No snippets saved yet."
            return "📂 SAVED SNIPPETS:\n" + "\n".join([f"- {k}" for k in snippets.keys()])

        # DELETE
        elif action == "delete":
            if name in snippets:
                del snippets[name]
                with open(SNIPPETS_FILE, 'w') as f:
                    json.dump(snippets, f, indent=2)
                return f"🗑️ Snippet '{name}' deleted."
            return f"❌ Snippet '{name}' not found."

        return "❌ Unknown snippet action. Use: save, load, list, delete."

    except Exception as e:
        return f"❌ Snippet Error: {e}"

# --- 2. COMMAND AUDIT LOG (HISTORY) ---
def log_command(tool_name, details):
    """Logs every tool usage to a file."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = f"[{timestamp}] [TOOL: {tool_name}] {details}\n"
    
    try:
        with open(HISTORY_FILE, 'a', encoding='utf-8') as f:
            f.write(entry)
    except:
        print("⚠️ Failed to write to history log.")

def get_recent_history(limit=10):
    """Reads the last few actions Mio performed."""
    if not os.path.exists(HISTORY_FILE):
        return "📜 History log is empty."
    
    try:
        with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            return "".join(lines[-int(limit):])
    except Exception as e:
        return f"❌ Error reading history: {e}"