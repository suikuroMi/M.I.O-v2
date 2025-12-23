#!/usr/bin/env python3
"""
Setup script for Ookami Mio Desktop Assistant
"""

import subprocess
import sys
import os

def check_and_install(package):
    """Check if package is installed, install if not"""
    try:
        __import__(package)
        print(f"✓ {package} is already installed")
    except ImportError:
        print(f"Installing {package}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])

def main():
    print("🐺 Setting up Ookami Mio Desktop Assistant...")
    print("=" * 50)
    
    # Check Ollama installation
    try:
        subprocess.run(["ollama", "--version"], capture_output=True)
        print("✓ Ollama is installed")
    except:
        print("⚠ Ollama not found. Please install from: https://ollama.ai/")
        print("After installation, run: ollama pull llama3.2")
    
    # Install Python dependencies
    dependencies = [
        "pyautogui",
        "psutil",
        "pillow",
        "keyboard",
        "pynput",
        "pyperclip"
    ]
    
    for dep in dependencies:
        check_and_install(dep)
    
    # Create directories
    os.makedirs("memory", exist_ok=True)
    os.makedirs("logs", exist_ok=True)
    os.makedirs("screenshots", exist_ok=True)
    
    print("\n" + "=" * 50)
    print("Setup complete! You can now run Mio!")
    print("\nCommands to remember:")
    print("  ollama pull llama3.2    # Download the AI model")
    print("  python main.py          # Start Mio")
    print("\nMio-mama is ready to help! ^^")

if __name__ == "__main__":
    main()