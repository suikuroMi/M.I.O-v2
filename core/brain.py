# core/brain.py
import ollama
import subprocess
import os
import webbrowser
import json
import re
from PIL import Image 
from core.persona import SYSTEM_PROMPT
from core.interpreter import interpret_system_output 

# --- TOOLS ---
from core.tools import (
    search_web, install_program, get_clipboard_content, get_system_stats, read_file, 
    list_files, analyze_image, transcribe_file, 
    run_downloader, run_converter, run_extended_utils, make_directory,
    launch_terminal, run_analysis, run_review, run_explain,
    run_snippet, check_history, change_directory, check_workspace,
    run_plot, run_move,
    run_github_sync, run_github_pages, run_github_clone,
    run_docs, run_preview
)

# --- REAL CODING TOOLS ---
from core.coder import (
    write_code_file, 
    open_vscode,
    create_project_from_template as use_template,
    run_python_file as run_script,
    append_code_file as append_code,
    init_git as run_git_init
)

from core.shortcuts import SHORTCUTS 
from core.clock import save_alarm 

class OokamiMioBrain:
    def __init__(self, model="llama3.2"):
        self.model = model
        self.conversation_history = []
        self.memory_file = "mio_memory.json"
        self.load_memory()

    def load_memory(self):
        try:
            if os.path.exists(self.memory_file):
                with open(self.memory_file, 'r') as f: 
                    self.memory = json.load(f)
            else: 
                self.memory = {"alarms": []}
            
            if "alarms" not in self.memory: 
                self.memory["alarms"] = []
        except: 
            self.memory = {"alarms": []}

    def save_memory(self):
        try: 
            with open(self.memory_file, 'w') as f: 
                json.dump(self.memory, f)
        except: 
            pass

    # --- NEW: SANITIZER METHOD ---
    def _sanitize_arg(self, arg):
        """Strips common conversational filler from arguments inside tags."""
        # 1. Strip Chatty Prefixes (e.g. "Sure!", "Okay, moving...", "Here is")
        clean = re.sub(r"^(sure|okay|ok|alright|on it|moving|copying|here|i'll|please|let's|just|well)\s*(!|\.|,)?\s*", "", arg, flags=re.IGNORECASE)
        # 2. Strip Quotes that might have been captured
        clean = clean.strip().strip('"').strip("'")
        return clean
    # -----------------------------

    def think(self, user_input, attachment_path=None):
        system_msg = None

        # 1. HANDLE ATTACHMENTS
        if attachment_path:
            ext = os.path.splitext(attachment_path)[1].lower()
            if ext in ['.png', '.jpg', '.jpeg', '.bmp', '.webp']:
                print("👁️ Mio is looking...")
                try:
                    if ext not in ['.png', '.jpg', '.jpeg']:
                        img = Image.open(attachment_path)
                        attachment_path = "temp_converted.png"
                        img.save(attachment_path)
                    desc = analyze_image(attachment_path)
                    system_msg = f"SYSTEM: User attached image. Description: {desc}"
                except: pass
            elif ext in ['.mp3', '.wav', '.m4a']:
                print("👂 Mio is listening...")
                transcript = transcribe_file(attachment_path)
                system_msg = f"SYSTEM: User attached audio. Transcript: {transcript}"
            elif ext in ['.txt', '.py', '.js', '.md', '.csv', '.json']:
                print("📖 Mio is reading...")
                content = read_file(attachment_path)
                system_msg = f"SYSTEM: User attached file. Content: {content}"
            
            if system_msg:
                self.conversation_history.append({'role': 'system', 'content': system_msg})

        # 2. Add User Input
        if user_input:
            self.conversation_history.append({'role': 'user', 'content': user_input})
            
            # GOD MODE Check
            user_tool_results = self._process_tools(user_input)
            if user_tool_results:
                print("⚡ Manual Override Detected!")
                combined = "\n".join(user_tool_results)
                return interpret_system_output(combined)
        
        # 3. FIRST PASS THINKING
        reply = self._chat_with_ollama()

        # 4. Process AI Tools
        ai_tool_results = self._process_tools(reply)
        
        # 5. Handle Results
        if ai_tool_results:
            combined_results = "\n".join(ai_tool_results)
            print("⚙️ Interpreting Tool Output...")
            final_reply = interpret_system_output(combined_results)
            
            self.conversation_history.append({'role': 'assistant', 'content': final_reply})
            return self.process_simple_commands(final_reply)

        return self.process_simple_commands(reply)

    def _process_tools(self, text):
        results = []

        # =======================================================
        # 🚨 PRIORITY 1: CREATION TOOLS (Run these FIRST!) 🚨
        # =======================================================

        # --- TEMPLATE (Create Project) ---
        if re.search(r"\[TEMPLATE\]", text, re.IGNORECASE):
            matches = re.finditer(r"\[TEMPLATE\](.*?)\[/TEMPLATE\]", text, re.DOTALL | re.IGNORECASE)
            for match in matches:
                content = self._sanitize_arg(match.group(1).strip()) # <--- SANITIZED
                if "|" in content:
                    name, type_ = content.split("|", 1)
                    results.append(f"SYSTEM: {use_template(name.strip(), type_.strip())}")

        # --- MKDIR (Create Folder) ---
        if re.search(r"\[MKDIR\]", text, re.IGNORECASE): 
            matches = re.finditer(r"\[MKDIR\](.*?)\[/MKDIR\]", text, re.DOTALL | re.IGNORECASE)
            for match in matches:
                path = self._sanitize_arg(match.group(1).strip()) # <--- SANITIZED
                results.append(f"SYSTEM: {make_directory(path)}")

        # --- WRITE (Create File) ---
        if re.search(r"\[WRITE\]", text, re.IGNORECASE): 
            matches = re.finditer(r"\[WRITE\](.*?)\[/WRITE\]", text, re.DOTALL | re.IGNORECASE)
            for match in matches:
                content_raw = self._sanitize_arg(match.group(1).strip()) # <--- SANITIZED
                if "|" in content_raw:
                    fname, fcontent = content_raw.split("|", 1)
                    results.append(f"SYSTEM: {write_code_file(fname.strip(), fcontent.strip())}")

        # =======================================================
        # 🚨 PRIORITY 2: GITHUB & ACTIONS (Run these SECOND) 🚨
        # =======================================================

        # --- GITHUB HANDLER ---
        if re.search(r"\[GITHUB\]", text, re.IGNORECASE):
            matches = re.finditer(r"\[GITHUB\](.*?)\[/GITHUB\]", text, re.DOTALL | re.IGNORECASE)
            for match in matches:
                content = self._sanitize_arg(match.group(1).strip()) # <--- SANITIZED
                
                if "|" in content:
                    parts = [p.strip() for p in content.split("|")]
                    action = parts[0].lower()
                    
                    if action == "push":
                        folder = parts[1] if len(parts) > 1 else "."
                        repo = parts[2] if len(parts) > 2 else "."
                        vis = parts[3] if len(parts) > 3 else "public"
                        results.append(f"SYSTEM: {run_github_sync(folder, repo, vis)}")
                    elif action == "clone":
                         results.append(f"SYSTEM: {run_github_clone(parts[1])}")
                    elif action == "pages":
                        results.append(f"SYSTEM: {run_github_pages(parts[1])}")

                else:
                    # Smart Fallback
                    if content.lower().startswith("push"):
                        args = content[4:].strip()
                        vis = "public"
                        if "--private" in args:
                            vis = "private"
                            args = args.replace("--private", "")
                        elif "--public" in args:
                            vis = "public"
                            args = args.replace("--public", "")
                        folder = args.strip()
                        results.append(f"SYSTEM: {run_github_sync(folder, '.', vis)}")
                    elif content.lower().startswith("clone"):
                        url = content[5:].strip()
                        results.append(f"SYSTEM: {run_github_clone(url)}")

        # --- FILE OPERATIONS (MOVE) ---
        if re.search(r"\[MOVE\]", text, re.IGNORECASE):
            matches = re.finditer(r"\[MOVE\](.*?)\[/MOVE\]", text, re.DOTALL | re.IGNORECASE)
            for match in matches:
                content = self._sanitize_arg(match.group(1).strip()) # <--- SANITIZED
                content = re.sub(r"^move\s*\|\s*", "", content, flags=re.IGNORECASE)
                
                if "|" in content:
                    src, dst = content.split("|", 1)
                    results.append(f"SYSTEM: {run_move(src.strip(), dst.strip())}")
                else:
                    results.append("SYSTEM: Error - Use [MOVE] Source | Dest [/MOVE]")

        # --- DEV TOOLS ---
        if re.search(r"\[RUN\]", text, re.IGNORECASE):
            matches = re.finditer(r"\[RUN\](.*?)\[/RUN\]", text, re.DOTALL | re.IGNORECASE)
            for match in matches:
                arg = self._sanitize_arg(match.group(1).strip())
                results.append(f"SYSTEM: {run_script(arg)}")

        if re.search(r"\[APPEND\]", text, re.IGNORECASE):
            matches = re.finditer(r"\[APPEND\](.*?)\[/APPEND\]", text, re.DOTALL | re.IGNORECASE)
            for match in matches:
                content = self._sanitize_arg(match.group(1).strip())
                if "|" in content:
                    fpath, code = content.split("|", 1)
                    results.append(f"SYSTEM: {append_code(fpath.strip(), code.strip())}")

        # --- TERMINAL ---
        if re.search(r"\[TERMINAL\]", text, re.IGNORECASE):
            matches = re.finditer(r"\[TERMINAL\](.*?)\[/TERMINAL\]", text, re.DOTALL | re.IGNORECASE)
            for match in matches:
                arg = self._sanitize_arg(match.group(1).strip())
                results.append(f"SYSTEM: {launch_terminal(arg)}")

        # --- PRODUCTIVITY ---
        if re.search(r"\[SNIPPET\]", text, re.IGNORECASE):
            matches = re.finditer(r"\[SNIPPET\](.*?)\[/SNIPPET\]", text, re.DOTALL | re.IGNORECASE)
            for match in matches:
                content = self._sanitize_arg(match.group(1).strip())
                parts = content.split("|", 2)
                if len(parts) == 3:
                    results.append(f"SYSTEM: {run_snippet(parts[0].strip(), parts[1].strip(), parts[2].strip())}")
                elif len(parts) == 2:
                    results.append(f"SYSTEM: {run_snippet(parts[0].strip(), parts[1].strip())}")

        if re.search(r"\[HISTORY\]", text, re.IGNORECASE):
            matches = re.finditer(r"\[HISTORY\](.*?)\[/HISTORY\]", text, re.DOTALL | re.IGNORECASE)
            for match in matches:
                limit = match.group(1).strip()
                if not limit.isdigit(): limit = 10
                results.append(f"SYSTEM: {check_history(limit)}")
        
        if re.search(r"\[DOCS\]", text, re.IGNORECASE):
            matches = re.finditer(r"\[DOCS\](.*?)\[/DOCS\]", text, re.DOTALL | re.IGNORECASE)
            for match in matches:
                arg = self._sanitize_arg(match.group(1).strip())
                results.append(f"SYSTEM: {run_docs(arg)}")

        if re.search(r"\[PREVIEW\]", text, re.IGNORECASE):
            matches = re.finditer(r"\[PREVIEW\](.*?)\[/PREVIEW\]", text, re.DOTALL | re.IGNORECASE)
            for match in matches:
                arg = self._sanitize_arg(match.group(1).strip())
                results.append(f"SYSTEM: {run_preview(arg)}")

        # --- UTILS ---
        util_matches = re.finditer(r"\[UTIL\](.*?)\[/UTIL\]", text, re.DOTALL | re.IGNORECASE)
        for match in util_matches:
            content = self._sanitize_arg(match.group(1).strip())
            if "|" in content:
                cmd, arg = content.split("|", 1)
                results.append(f"SYSTEM: {run_extended_utils(cmd.strip(), arg.strip())}")
            else:
                results.append(f"SYSTEM: {run_extended_utils(content.strip())}")

        # --- WORKSPACE ---
        if re.search(r"\[CD\]", text, re.IGNORECASE):
            matches = re.finditer(r"\[CD\](.*?)\[/CD\]", text, re.DOTALL | re.IGNORECASE)
            for match in matches:
                arg = self._sanitize_arg(match.group(1).strip())
                results.append(f"SYSTEM: {change_directory(arg)}")

        if re.search(r"\[PWD\]", text, re.IGNORECASE):
             results.append(f"SYSTEM: {check_workspace()}")

        # --- CONVERTER ---
        conv_matches = re.finditer(r"\[[CK]ONVERT\](.*?)\[/[CK]ONVERT\]", text, re.DOTALL | re.IGNORECASE)
        for match in conv_matches:
            content = self._sanitize_arg(match.group(1).strip())
            if "|" in content:
                fpath, fmt = content.split("|", 1)
                results.append(f"SYSTEM: {run_converter(fpath.strip(), fmt.strip())}")
            else:
                fpath = content.strip()
                ext = os.path.splitext(fpath)[1].lower()
                if ext in ['.png', '.webp', '.bmp']: default_fmt = 'jpg'
                elif ext in ['.mp4', '.mkv', '.avi']: default_fmt = 'mp3'
                else: default_fmt = 'jpg'
                results.append(f"SYSTEM: {run_converter(fpath, default_fmt)}")

        # --- DOWNLOADER ---
        if re.search(r"\[DOWNLOAD\]", text, re.IGNORECASE):
            dl_matches = re.finditer(r"\[DOWNLOAD\](.*?)\[/DOWNLOAD\]", text, re.DOTALL | re.IGNORECASE)
            for match in dl_matches:
                content = self._sanitize_arg(match.group(1).strip())
                if "|" in content:
                    url, mode = content.split("|", 1)
                    results.append(f"SYSTEM: {run_downloader(url.strip(), mode.strip())}")
                else:
                    results.append(f"SYSTEM: {run_downloader(content, 'video')}")

        # Standard Tools
        if re.search(r"\[SEARCH\]", text, re.IGNORECASE): results.append(self._handle_search(text))
        if re.search(r"\[INSTALL\]", text, re.IGNORECASE): results.append(self._handle_install(text))
        if re.search(r"\[CLIPBOARD\]", text, re.IGNORECASE): results.append(f"SYSTEM: {get_clipboard_content()}")
        if re.search(r"\[SYSTEM\]", text, re.IGNORECASE): results.append(f"SYSTEM: {get_system_stats()}")
        if re.search(r"\[READ\]", text, re.IGNORECASE): results.append(self._handle_read(text))
        if re.search(r"\[LIST\]", text, re.IGNORECASE): results.append(self._handle_list(text))
        if re.search(r"\[VSCODE\]", text, re.IGNORECASE): results.append(self._handle_vscode(text))
        
        return results

    def _chat_with_ollama(self):
        try:
            messages = [{'role': 'system', 'content': SYSTEM_PROMPT}] + self.conversation_history[-10:]
            response = ollama.chat(model=self.model, messages=messages)
            content = response['message']['content']
            self.conversation_history.append({'role': 'assistant', 'content': content})
            return content
        except Exception as e: return f"Brain Freeze! {e}"

    # --- HANDLERS ---
    def _handle_search(self, text):
        match = re.search(r"\[SEARCH\](.*?)\[/SEARCH\]", text, re.DOTALL | re.IGNORECASE)
        if match: return f"SYSTEM: {search_web(self._sanitize_arg(match.group(1).strip()))}"
        return ""

    def _handle_install(self, text):
        match = re.search(r"\[INSTALL\](.*?)\[/INSTALL\]", text, re.DOTALL | re.IGNORECASE)
        if match: return f"SYSTEM: {install_program(self._sanitize_arg(match.group(1).strip()))}"
        return ""

    def _handle_read(self, text):
        match = re.search(r"\[READ\](.*?)\[/READ\]", text, re.DOTALL | re.IGNORECASE)
        if match: return f"SYSTEM: {read_file(self._sanitize_arg(match.group(1).strip()))}"
        return ""
    
    def _handle_list(self, text):
        match = re.search(r"\[LIST\](.*?)\[/LIST\]", text, re.DOTALL | re.IGNORECASE)
        if match: return f"SYSTEM: {list_files(self._sanitize_arg(match.group(1).strip()))}"
        return ""

    def _handle_vscode(self, text):
        match = re.search(r"\[VSCODE\](.*?)\[/VSCODE\]", text, re.DOTALL | re.IGNORECASE)
        if match: return f"SYSTEM: {open_vscode(self._sanitize_arg(match.group(1).strip()))}"
        return ""

    def process_simple_commands(self, text):
        open_matches = re.finditer(r"\[OPEN\](.*?)\[/OPEN\]", text, re.DOTALL | re.IGNORECASE)
        for match in open_matches:
            original_tag = match.group(0)
            target_raw = match.group(1).strip().lower()
            clean_target = target_raw.replace(' ', '').replace('.', '')
            try:
                if clean_target in SHORTCUTS:
                    path = SHORTCUTS[clean_target]
                    if path.startswith("http"): webbrowser.open(path)
                    else: os.startfile(path)
                elif "." in target_raw and not target_raw.endswith(".exe"):
                    if not target_raw.startswith("http"): target_raw = "https://" + target_raw
                    webbrowser.open(target_raw)
                else: os.startfile(target_raw)
                text = text.replace(original_tag, f"\n[System]: Opened {target_raw}")
            except Exception as e: text = text.replace(original_tag, f"\n[System]: Failed to open {target_raw}")

        alarm_matches = re.finditer(r"\[ALARM\](.*?)\[/ALARM\]", text, re.DOTALL | re.IGNORECASE)
        for match in alarm_matches:
            time_str = match.group(1).strip()
            save_alarm(time_str)
            text = text.replace(match.group(0), f"\n[System]: ⏰ Alarm set for {time_str}")
            
        return text