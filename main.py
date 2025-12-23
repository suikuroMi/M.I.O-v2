import sys
import os

# --- ENVIRONMENT CONFIGURATION ---
# 1. Force PySide6 API
os.environ["QT_API"] = "pyside6"

# 2. Fix "DPI Awareness" Warning & Scaling Issues
# This stops the "SetProcessDpiAwarenessContext() failed" error in terminal
os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "0" 
os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"

# 3. Import GUI Framework
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon

# 4. Import Mio
# We import DesktopWidget because that is the class name in your gui.py
from core.gui import DesktopWidget 

def main():
    print("🚀 Launching Ookami Mio (v2)...")
    
    # Initialize the Application
    app = QApplication(sys.argv)
    
    # Set a clean visual style (Fusion is consistent across Windows/Linux)
    app.setStyle("Fusion")
    
    # Optional: Set App Icon if you have one
    if os.path.exists("assets/mio_idle.png"):
        app.setWindowIcon(QIcon("assets/mio_idle.png"))

    # Spawn the Desktop Widget (The Avatar + Logic)
    try:
        mio = DesktopWidget()
        mio.show()
        
        print("✅ Mio is active. Press Ctrl+C in terminal to force kill if needed.")
        
        # Start the Event Loop
        sys.exit(app.exec())
        
    except Exception as e:
        print(f"❌ CRITICAL ERROR: {e}")
        input("Press Enter to exit...")

if __name__ == "__main__":
    main()