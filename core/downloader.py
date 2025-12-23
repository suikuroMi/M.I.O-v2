# core/downloader.py
import os
import yt_dlp
from datetime import datetime

# Save to Desktop/Mio_Downloads folder by default
DOWNLOAD_PATH = os.path.join(os.path.expanduser("~"), "Desktop", "Mio_Downloads")
# Path to cookies file (assumed to be next to main.py)
COOKIES_PATH = os.path.join(os.getcwd(), "cookies.txt")

def download_media(url, mode="video"):
    """
    Downloads media. Forces H.264 (MP4) for maximum compatibility.
    Uses 'mode' (video/audio) to determine format.
    """
    try:
        # 1. Clean the URL just enough to remove newlines (fix pasting issues)
        clean_url = url.strip().replace("\n", "").replace("\r", "")
        
        if not os.path.exists(DOWNLOAD_PATH):
            os.makedirs(DOWNLOAD_PATH)

        # Base options
        ydl_opts = {
            'outtmpl': os.path.join(DOWNLOAD_PATH, '%(title)s.%(ext)s'),
            'quiet': False, # Changed to False so you can see progress in terminal
            'no_warnings': True,
            'restrictfilenames': True,
            'ignoreerrors': True,
        }

        # --- MEMBERSHIP / COOKIES SUPPORT ---
        if os.path.exists(COOKIES_PATH):
            print(f"🍪 Cookies found at: {COOKIES_PATH}")
            ydl_opts['cookiefile'] = COOKIES_PATH

        # Format specifics
        if mode == "audio":
            # Audio: Best quality -> convert to MP3
            ydl_opts.update({
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
            })
        else:
            # Video: FORCE H.264 (avc1) video and AAC (m4a) audio
            # This allows playback on Windows without needing complex codecs
            ydl_opts.update({
                'format': 'bestvideo[ext=mp4][vcodec^=avc]+bestaudio[ext=m4a]/best[ext=mp4]/best',
                'merge_output_format': 'mp4',
            })

        print(f"⬇️ Starting download for: {clean_url} ({mode})")
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(clean_url, download=True)
            if 'entries' in info:
                title = f"Playlist: {info.get('title')}"
            else:
                title = info.get('title', 'Unknown File')
        
        return f"✅ Download Complete: '{title}'\nSaved to: {DOWNLOAD_PATH}"

    except Exception as e:
        return f"❌ Download Error: {str(e)}"