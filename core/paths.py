# core/paths.py
import os
import sys

def get_base_path():
    """
    Returns the base path of the application.
    Works for dev environment (Python script) AND frozen environment (PyInstaller .exe).
    """
    if getattr(sys, 'frozen', False):
        # If running as a compiled .exe
        return sys._MEIPASS
    else:
        # If running as a script, go up one level from 'core/' to root
        return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def get_asset_path(filename):
    """
    Smartly finds an asset (image, icon, sound).
    Usage: get_asset_path("mio_idle.png") -> "C:/.../assets/mio_idle.png"
    """
    base = get_base_path()
    # Check assets folder
    full_path = os.path.join(base, "assets", filename)
    return full_path