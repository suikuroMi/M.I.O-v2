# core/git_ops.py
import subprocess
import os
from core.coder import get_full_path

def run_git_cmd(args, cwd):
    """Helper to run git commands safely."""
    try:
        result = subprocess.run(
            args, cwd=cwd, capture_output=True, text=True, check=True
        )
        return True, result.stdout
    except subprocess.CalledProcessError as e:
        return False, e.stderr

def create_and_push_repo(folder_path, repo_name=None, private=False):
    """
    1. Inits git (if needed)
    2. Commits all files
    3. Creates repo on GitHub
    4. Pushes code
    """
    full_path = get_full_path(folder_path)
    if not os.path.exists(full_path):
        return f"❌ Folder not found: {folder_path}"
    
    # If no repo name provided, use folder name
    if not repo_name:
        repo_name = os.path.basename(full_path)

    log = []

    # 1. Initialize Git
    if not os.path.exists(os.path.join(full_path, ".git")):
        ok, msg = run_git_cmd(["git", "init"], full_path)
        log.append("✅ Git Initialized")
    
    # 2. Add & Commit
    run_git_cmd(["git", "add", "."], full_path)
    ok, msg = run_git_cmd(["git", "commit", "-m", "Initial commit by Mio"], full_path)
    if ok: log.append("✅ Files Committed")
    else: log.append("ℹ️ Nothing to commit (clean working tree)")

    # 3. Create GitHub Repo using GH CLI
    # --source=. tells GH to use the current folder
    # --push tells it to push the commits immediately
    visibility = "--private" if private else "--public"
    
    cmd = ["gh", "repo", "create", repo_name, visibility, "--source=.", "--remote=origin", "--push"]
    
    try:
        # We use subprocess directly here to capture the specific GH CLI output
        result = subprocess.run(cmd, cwd=full_path, capture_output=True, text=True)
        
        if result.returncode == 0:
            return f"🚀 SUCCESS! Repo '{repo_name}' created & pushed.\n" + "\n".join(log) + f"\n🔗 URL: https://github.com/rmdelbarrio/{repo_name}" # assuming your username based on context
        else:
            if "already exists" in result.stderr:
                return f"⚠️ Repo '{repo_name}' already exists on GitHub. I only committed local changes."
            return f"❌ GitHub Error: {result.stderr}"
            
    except Exception as e:
        return f"❌ Execution Error: {e}"

def clone_repo(repo_url, target_folder=None):
    """Clones a GitHub repository."""
    try:
        cwd = get_full_path(".") # Current workspace
        args = ["git", "clone", repo_url]
        if target_folder:
            args.append(target_folder)
            
        subprocess.run(args, cwd=cwd, check=True)
        return f"✅ Cloned {repo_url}"
    except Exception as e:
        return f"❌ Clone failed: {e}"