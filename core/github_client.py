# core/github_client.py
import subprocess
import os
import shutil
from core.finder import find_path 

# Global variable to store the found path to git.exe
GIT_EXECUTABLE = "git"

def find_git_executable():
    """Locates git.exe on the system."""
    global GIT_EXECUTABLE
    if shutil.which("git"): return True
    common_paths = [
        r"C:\Program Files\Git\cmd\git.exe",
        r"C:\Program Files\Git\bin\git.exe",
        r"C:\Program Files (x86)\Git\cmd\git.exe",
        os.path.join(os.getenv("LOCALAPPDATA", ""), r"Programs\Git\cmd\git.exe")
    ]
    for path in common_paths:
        if os.path.exists(path):
            GIT_EXECUTABLE = f'"{path}"'
            return True
    return False

def is_tool_installed(name):
    if name == "git": return find_git_executable()
    from shutil import which
    return which(name) is not None

def run_command(args, cwd):
    if args.startswith("git"): args = args.replace("git", GIT_EXECUTABLE, 1)
    try:
        # Filter out 'gh' check to allow basic git commands even if gh is acting up
        if "gh " in args and not is_tool_installed("gh"):
             return False, "❌ Error: 'gh' (GitHub CLI) not found."
             
        result = subprocess.run(args, cwd=cwd, capture_output=True, text=True, shell=True)
        if result.returncode != 0: return False, result.stderr
        return True, result.stdout
    except Exception as e: return False, str(e)

def setup_and_push(folder_name, repo_name=None, visibility="public"):
    """Automates Git setup, handling 'Repo Already Exists' cases."""
    if not is_tool_installed("git"):
        return "❌ CRITICAL: Git is not installed."

    # 1. FIND THE FOLDER
    full_path = find_path(folder_name, "folder")
    
    # Fallback to Desktop if not found via search
    if not full_path:
        desktop_path = os.path.join(os.path.expanduser("~"), "Desktop", folder_name)
        if os.path.exists(desktop_path):
            full_path = desktop_path
    
    if not full_path:
         return f"❌ Error: Could not find project folder '{folder_name}'."

    # Repo Name Default
    if not repo_name or repo_name == ".":
        repo_name = os.path.basename(full_path)

    log = [f"📂 Working in: {full_path}"]

    # 2. GIT INIT & CONFIG
    # Re-running these is safe even if done before
    run_command("git init", full_path)
    run_command('git config user.name "Ookami Mio"', full_path)
    run_command('git config user.email "mio@ai.desktop"', full_path)
    log.append("✅ Git Configured")

    # 3. ADD & COMMIT
    run_command("git add .", full_path)
    ok, msg = run_command('git commit -m "Mio Update"', full_path)
    if ok: log.append("✅ Changes Committed")
    
    # 4. CREATE OR LINK REPO (The Fix)
    vis_flag = "--public" if visibility == "public" else "--private"
    
    # Try to create. 
    # --source=. tells GH to use the current folder. 
    # --remote=origin tells GH to add the remote link.
    create_cmd = f"gh repo create {repo_name} {vis_flag} --source=. --remote=origin"
    ok, msg = run_command(create_cmd, full_path)
    
    if ok: 
        log.append(f"✅ GitHub Repo Created")
    elif "already exists" in msg:
        # RECOVERY MODE: The repo exists on GitHub, but our local folder might not be linked.
        log.append(f"ℹ️ Repo exists on GitHub. Linking manually...")
        
        # 1. Get GitHub Username
        ok_user, user_out = run_command("gh api user --jq .login", full_path)
        if ok_user:
            username = user_out.strip()
            remote_url = f"https://github.com/{username}/{repo_name}.git"
            
            # 2. Force Link
            run_command("git remote remove origin", full_path) # Clean slate
            run_command(f"git remote add origin {remote_url}", full_path)
            log.append(f"🔗 Linked to: {remote_url}")
        else:
            log.append("⚠️ Could not fetch username to link repo.")

    # 5. PUSH
    # We force push to main to ensure local overrides remote if they drifted
    ok, msg = run_command("git push -u origin main", full_path)
    if not ok: 
        ok, msg = run_command("git push -u origin master", full_path)

    if ok:
        return "\n".join(log) + f"\n🚀 SUCCESS! Pushed to https://github.com/rmdelbarrio/{repo_name}"
    else:
        return "\n".join(log) + f"\n❌ Push Failed: {msg}"

def clone_repo_safe(url):
    target_dir = os.path.join(os.path.expanduser("~"), "Desktop")
    if not is_tool_installed("git"): return "❌ Error: Git missing."
    try:
        cmd = f'{GIT_EXECUTABLE} clone "{url}"'
        subprocess.run(cmd, cwd=target_dir, check=True, shell=True)
        return f"✅ Cloned to Desktop."
    except Exception as e: return f"❌ Clone Error: {e}"

def deploy_to_pages(folder_name):
    # Placeholder for now
    return "Pages deployment not fully implemented in this patch."