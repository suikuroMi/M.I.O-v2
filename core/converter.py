# core/converter.py
import os
import subprocess
from PIL import Image

# Save converted files to Desktop/Mio_Conversions
OUTPUT_DIR = os.path.join(os.path.expanduser("~"), "Desktop", "Mio_Conversions")

def get_desktop_path(filename):
    """Helper to handle paths that might just be filenames."""
    if not os.path.isabs(filename):
        # Check current folder first, then Desktop
        if os.path.exists(filename): return filename
        desktop_f = os.path.join(os.path.expanduser("~"), "Desktop", filename)
        if os.path.exists(desktop_f): return desktop_f
    return filename

def convert_image(input_path, target_format):
    """Converts images using Pillow (PNG, JPG, WEBP, BMP)."""
    try:
        img = Image.open(input_path)
        # Handle transparency for JPG (convert RGBA to RGB)
        if target_format.lower() in ['jpg', 'jpeg'] and img.mode == 'RGBA':
            img = img.convert('RGB')
            
        filename = os.path.splitext(os.path.basename(input_path))[0]
        output_path = os.path.join(OUTPUT_DIR, f"{filename}.{target_format}")
        
        img.save(output_path)
        return f"✅ Image converted: {output_path}"
    except Exception as e:
        return f"❌ Image conversion failed: {e}"

def convert_media(input_path, target_format):
    """Converts Video/Audio using FFmpeg (MP4, MP3, WAV, MKV)."""
    try:
        filename = os.path.splitext(os.path.basename(input_path))[0]
        output_path = os.path.join(OUTPUT_DIR, f"{filename}.{target_format}")
        
        # FFmpeg command: -i input -y (overwrite) output
        # -vn means "no video" (useful for mp4 -> mp3)
        cmd = ['ffmpeg', '-i', input_path, '-y']
        
        if target_format.lower() in ['mp3', 'wav', 'aac']:
             cmd.append('-vn') # Strip video stream if converting to audio
             
        cmd.append(output_path)
        
        # Run FFmpeg silently
        subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        return f"✅ Media converted: {output_path}"
    except FileNotFoundError:
        return "❌ FFmpeg not found. Please install FFmpeg to convert video/audio."
    except Exception as e:
        return f"❌ Media conversion failed: {e}"

def smart_convert(file_path, target_format):
    """Router: Decides if it's an image or media file."""
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        
    full_path = get_desktop_path(file_path.strip())
    
    if not os.path.exists(full_path):
        return f"❌ File not found: {file_path}"
        
    ext = os.path.splitext(full_path)[1].lower()
    target_format = target_format.lower().replace(".", "").strip()
    
    # Image Formats
    if ext in ['.png', '.jpg', '.jpeg', '.webp', '.bmp', '.tiff']:
        return convert_image(full_path, target_format)
    
    # Media Formats
    elif ext in ['.mp4', '.mkv', '.avi', '.mov', '.mp3', '.wav', '.flac', '.m4a']:
        return convert_media(full_path, target_format)
        
    return "❌ File type not supported for conversion."