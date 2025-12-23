# core/interpreter.py
import ollama
from core.persona import MIO_DATA

def interpret_system_output(raw_output):
    """
    Takes raw system logs (e.g., 'Error: File not found') and converts them
    into Ookami Mio's personality.
    """
    
    # If the output is already short or empty, just return it
    if not raw_output or len(raw_output) < 3:
        return raw_output

    # The Prompt that forces her to rewrite the log
    prompt = f"""
    You are Ookami Mio. I will give you a SYSTEM LOG or ERROR MESSAGE.
    Rewrite it to sound like YOU (Mio-mama).
    
    RULES:
    1. Keep the core information (if it's an error, explain why).
    2. Use your personality: Friendly, motherly, using emojis (🌲, 🐺, ⚠️).
    3. If it is a success message, be happy!
    4. If it is an error, be apologetic or confused ("Ara?", "Gomen ne...").
    5. DO NOT output the raw log. Only your response.
    
    RAW LOG: "{raw_output}"
    
    MIO'S RESPONSE:
    """

    try:
        response = ollama.chat(model='llama3.2', messages=[
            {'role': 'user', 'content': prompt}
        ])
        return response['message']['content']
    except:
        # Fallback if LLM fails (return raw text but add an emoji)
        return f"🐺 (System): {raw_output}"