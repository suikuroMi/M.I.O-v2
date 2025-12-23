# core/finder.py
import os

def normalize_name(name, is_file=False):
    """
    Aggressively simplifies a name for comparison.
    'M.I.O v2' -> 'miov2'
    'Mio_Snap_1' -> 'miosnap1'
    """
    if not name: return ""
    clean = name.lower()
    
    # CRITICAL FIX: Only strip extension if we are explicitly looking for a FILE.
    # Folders like "M.I.O" need their dots kept!
    if is_file:
        clean = os.path.splitext(clean)[0] 
        
    # Strip ALL separators to handle 'M.I.O' vs 'MIO'
    for char in [".", "_", "-", " ", "'", '"']:
        clean = clean.replace(char, "")
    return clean

def find_path(target, item_type="folder"):
    """
    Finds a file or folder using:
    1. Direct Path check
    2. Priority Search (Desktop, Docs, Downloads)
    3. Deep Search (Scanning user directory)
    """
    target = target.strip().strip('"').strip("'")
    
    # 1. DIRECT PATH CHECK
    if os.path.exists(target):
        return target
        
    # Prepare target for matching
    target_is_file = (item_type == "file")
    target_clean = normalize_name(target, is_file=target_is_file)
    
    user_home = os.path.expanduser("~")
    # print(f"🕵️‍♀️ Finding '{target}' (looking for '{target_clean}')...")

    # 2. PRIORITY SEARCH (Fast)
    priority_dirs = [
        os.path.join(user_home, "Desktop"),
        os.path.join(user_home, "Documents"),
        os.path.join(user_home, "Downloads"),
        os.path.join(user_home, "Pictures"),
        os.path.join(user_home, "Music"),
        os.path.join(user_home, "Videos"),
        user_home
    ]

    for p_dir in priority_dirs:
        if not os.path.exists(p_dir): continue
        try:
            for item in os.listdir(p_dir):
                full_path = os.path.join(p_dir, item)
                
                # Check Type
                if item_type == "folder" and not os.path.isdir(full_path): continue
                if item_type == "file" and not os.path.isfile(full_path): continue
                
                # Fuzzy Match
                # We check normalization for the item found
                if normalize_name(item, is_file=target_is_file) == target_clean:
                    print(f"🎯 Found (Priority): {full_path}")
                    return full_path
        except: continue

    # 3. DEEP SEARCH (Slow but thorough)
    print("⚠️ Not in priority folders. Scanning entire user directory...")
    
    EXCLUDE_DIRS = {
        'AppData', 'Application Data', 'Cookies', 'Local Settings', 
        'NetHood', 'PrintHood', 'Recent', 'SendTo', 'Start Menu', 
        'Templates', 'Temporary Internet Files', 'Windows', 'Program Files',
        'venv', '.git', '__pycache__', 'node_modules', '$RECYCLE.BIN',
        'ai-assistant', 'Library'
    }

    for root, dirs, files in os.walk(user_home):
        # Prune excluded dirs
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS and not d.startswith('.')]
        
        if item_type == "folder":
            for d in dirs:
                if normalize_name(d, is_file=False) == target_clean:
                    found = os.path.join(root, d)
                    print(f"🎯 Found (Deep Search): {found}")
                    return found
        
        elif item_type == "file":
            for f in files:
                if normalize_name(f, is_file=True) == target_clean:
                    found = os.path.join(root, f)
                    print(f"🎯 Found (Deep Search): {found}")
                    return found

    return None