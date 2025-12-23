# core/recorder.py
import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav
import os

def record_audio(filename="user_voice.wav", duration=5, samplerate=44100):
    """
    Records audio and saves it to a WAV file.
    """
    print(f"Recording for {duration} seconds...")
    
    # Record audio (mono channel)
    recording = sd.rec(int(duration * samplerate), samplerate=samplerate, channels=1)
    sd.wait()  # Wait until recording is finished
    
    print("Recording finished.")
    
    # Save as WAV file (convert float32 to int16 for compatibility)
    wav.write(filename, samplerate, (recording * 32767).astype(np.int16))
    return os.path.abspath(filename)