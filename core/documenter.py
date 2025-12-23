# core/documenter.py
import os
import markdown
import webbrowser
import ollama
from core.coder import get_full_path

def generate_readme(folder_path):
    """Scans a folder and writes a README.md using AI."""
    try:
        full_path = get_full_path(folder_path)
        if not os.path.exists(full_path): return "❌ Folder not found."

        # 1. Scan the project structure
        file_summary = []
        for root, dirs, files in os.walk(full_path):
            if "venv" in root or ".git" in root or "__pycache__" in root: continue
            for f in files:
                if f.endswith(('.py', '.js', '.html', '.css', '.json')):
                    file_summary.append(f)
                    # Grab first few lines of code for context
                    try:
                        with open(os.path.join(root, f), 'r', encoding='utf-8') as code_file:
                            file_summary.append(f"--- START {f} ---\n{code_file.read()[:500]}\n--- END ---")
                    except: pass
        
        context = "\n".join(file_summary[:10]) # Limit to first 10 files to save context
        
        # 2. Ask AI to write docs
        print(f"🧠 Generating documentation for {os.path.basename(full_path)}...")
        prompt = f"""
        Write a professional README.md for this project.
        
        Project Context:
        {context}
        
        Include:
        - Project Title (Guess from folder name)
        - Description
        - Installation Instructions
        - Usage Guide
        """
        
        response = ollama.chat(model='llama3.2', messages=[{'role': 'user', 'content': prompt}])
        content = response['message']['content']
        
        # 3. Save file
        readme_path = os.path.join(full_path, "README.md")
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(content)
            
        return f"✅ Documentation generated: {readme_path}"

    except Exception as e: return f"❌ Doc Gen Error: {e}"

def preview_markdown(file_path):
    """Converts MD to HTML and opens in browser."""
    try:
        full_path = get_full_path(file_path)
        if not os.path.exists(full_path): return "❌ File not found."
        
        with open(full_path, 'r', encoding='utf-8') as f:
            md_text = f.read()
            
        # Convert to HTML with some basic styling
        html = markdown.markdown(md_text, extensions=['fenced_code', 'tables'])
        
        final_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: sans-serif; max_width: 800px; margin: 0 auto; padding: 20px; line-height: 1.6; background: #f4f4f4; color: #333; }}
                pre {{ background: #2d2d2d; color: #f8f8f2; padding: 15px; border-radius: 5px; overflow-x: auto; }}
                code {{ font-family: 'Consolas', monospace; }}
                h1, h2, h3 {{ color: #2c3e50; }}
                blockquote {{ border-left: 4px solid #ddd; padding-left: 10px; color: #666; }}
            </style>
        </head>
        <body>
            {html}
        </body>
        </html>
        """
        
        # Save temp HTML
        temp_html = full_path + ".html"
        with open(temp_html, 'w', encoding='utf-8') as f:
            f.write(final_html)
            
        webbrowser.open(f"file://{temp_html}")
        return f"✅ Opening preview for {os.path.basename(file_path)}"
        
    except Exception as e: return f"❌ Preview Error: {e}"