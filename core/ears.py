# core/ears.py
import whisper
import os

class AIEars:
    def __init__(self, model_size="base"):
        print("Loading Whisper model... (This may take a minute)")
        self.model = whisper.load_model(model_size)

    def listen(self, audio_path):
        """
        Transcribes audio from a file path using FFmpeg.
        """
        if not os.path.exists(audio_path):
            return ""
        
        # Whisper automatically uses FFmpeg to load this file
        result = self.model.transcribe(audio_path)
        return result["text"]