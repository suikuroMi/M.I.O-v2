# core/tools.py
import os
import shutil
import platform
import psutil
import time
from core.finder import find_path 
from core.coder import find_item_in_user_dirs # <--- USE DEEP SEARCH FOR MOVES

# --- GITHUB IMPORTS ---
from core.github_client import (
    setup_and_push as run_github_sync, 
    deploy_to_pages as run_github_pages, 
    clone_repo_safe as run_github_clone
)

# --- FILES ---
def list_files(path="."):
    try:
        real_path = find_path(path, "folder") if path != "." else os.getcwd()
        if not real_path: return f"❌ Folder '{path}' not found."
        
        items = os.listdir(real_path)
        return f"📂 Files in {os.path.basename(real_path)}:\n" + "\n".join(items[:20])
    except Exception as e: return str(e)

def make_directory(path):
    try:
        if os.path.dirname(path) == "":
            path = os.path.join(os.path.expanduser("~"), "Desktop", path)
        os.makedirs(path, exist_ok=True)
        return f"✅ Created: {path}"
    except Exception as e: return str(e)

def run_move(source, dest):
    # --- UPDATED: Use Independent Deep Search from Coder.py ---
    # This prevents git push issues if finder.py fuzzy match is weird
    real_source = find_item_in_user_dirs(source, "file")
    if not real_source:
        real_source = find_item_in_user_dirs(source, "folder")
    
    if not real_source:
        return f"❌ Error: I searched everywhere but couldn't find '{source}'."

    # 2. FIND DESTINATION (Use regular finder or Deep Search)
    real_dest = find_item_in_user_dirs(dest, "folder")
    
    # If destination folder not found, assume Desktop target
    if not real_dest:
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        potential_dest = os.path.join(desktop, dest)
        if os.path.exists(potential_dest):
            real_dest = potential_dest
        else:
            real_dest = potential_dest

    try:
        if os.path.isdir(real_dest):
            final_dest = os.path.join(real_dest, os.path.basename(real_source))
        else:
            final_dest = real_dest

        os.makedirs(os.path.dirname(final_dest), exist_ok=True)
        shutil.move(real_source, final_dest)
        return f"✅ Moved '{os.path.basename(real_source)}' to '{os.path.basename(os.path.dirname(final_dest))}'"
    except Exception as e:
        return f"❌ Move Failed: {e}"

# --- SYSTEM UTILS ---
def get_clipboard_content():
    try:
        import pyperclip
        return pyperclip.paste()
    except: return "clipboard module missing (pip install pyperclip)"

def get_system_stats():
    cpu = psutil.cpu_percent()
    ram = psutil.virtual_memory().percent
    return f"CPU: {cpu}% | RAM: {ram}%"

def run_extended_utils(command, arg=""):
    cmd = command.lower().strip()
    
    if cmd == "screenshot":
        try:
            import pyautogui
            
            # 1. Define Folder Path
            desktop = os.path.join(os.path.expanduser("~"), "Desktop")
            folder_path = os.path.join(desktop, "Mio_Screenshots")
            
            # 2. Create Folder if missing
            os.makedirs(folder_path, exist_ok=True)
            
            # 3. Calculate Next Number (Auto-Increment)
            existing_files = os.listdir(folder_path)
            max_num = 0
            for f in existing_files:
                if f.lower().startswith("mio_snap_") and f.lower().endswith(".png"):
                    try:
                        num_part = f.lower().replace("mio_snap_", "").replace(".png", "")
                        num = int(num_part)
                        if num > max_num: max_num = num
                    except: pass
            
            next_num = max_num + 1
            filename = f"Mio_Snap_{next_num}.png"
            save_path = os.path.join(folder_path, filename)
            
            # 4. Take Shot
            pyautogui.screenshot(save_path)
            return f"📸 Saved to Mio_Screenshots: {filename}"
            
        except ImportError: return "❌ Install pyautogui for screenshots."
        except Exception as e: return f"❌ Error: {e}"
        
    elif cmd == "weather":
        return "🌤️ Weather check requires an API key (not configured)."
    elif cmd == "clean":
        return "🧹 System clean not implemented yet (safety first!)."
        
    return f"❓ Unknown utility: {cmd}"

# --- WEB ---
def search_web(query):
    import webbrowser
    url = f"https://www.google.com/search?q={query}"
    webbrowser.open(url)
    return f"🔍 Searching Google for: {query}"

def install_program(name):
    return f"📦 To install '{name}', please run: winget install {name}"

# --- BRAIN PLACEHOLDERS ---
def read_file(path): return "Reading..."
def analyze_image(path): return "Analyzing..."
def transcribe_file(path): return "Transcribing..."
def run_downloader(url, mode): 
    try:
        from core.downloader import download_media
        return download_media(url, mode)
    except: return "Downloading..."

def run_converter(path, fmt): return "Converting..."
def run_script(path): return "Running..."
def append_code(path, code): return "Appending..."
def use_template(name, type): return "Templating..."
def launch_terminal(cmd): return "Terminal..."
def run_git_init(path): return "Git Init..."
def run_analysis(path): return "Analyzing..."
def run_review(path): return "Reviewing..."
def run_explain(code): return "Explaining..."
def run_snippet(a,b,c=None): return "Snippet..."
def check_history(limit): return "History..."
def change_directory(path): return "CD..."
def check_workspace(): return os.getcwd()
def run_plot(path, type="line"): return "Plotting..."
def run_docs(path): return "Docs..."
def run_preview(path): return "Preview..."