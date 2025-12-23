# core/ai_tools.py
import ollama
import os

def code_review(file_path):
    """Asks Ollama to review the code."""
    try:
        if not os.path.exists(file_path): return "❌ File not found."
        with open(file_path, 'r', encoding='utf-8') as f:
            code = f.read()
        
        prompt = f"Review this code for errors, security issues, and style:\n\n```python\n{code[:3000]}\n```"
        response = ollama.chat(model='llama3.2', messages=[{'role': 'user', 'content': prompt}])
        return f"🔍 REVIEW:\n{response['message']['content']}"
    except Exception as e: return f"❌ Review Error: {e}"

def explain_code(file_path):
    """Asks Ollama to explain the code."""
    try:
        if not os.path.exists(file_path): return "❌ File not found."
        with open(file_path, 'r', encoding='utf-8') as f:
            code = f.read()
            
        prompt = f"Explain what this code does in simple terms:\n\n```python\n{code[:3000]}\n```"
        response = ollama.chat(model='llama3.2', messages=[{'role': 'user', 'content': prompt}])
        return f"📚 EXPLANATION:\n{response['message']['content']}"
    except Exception as e: return f"❌ Error: {e}"