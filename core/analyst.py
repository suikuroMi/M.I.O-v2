# core/analyst.py
import matplotlib.pyplot as plt
import pandas as pd
import os
# Import the workspace resolver from coder
from core.coder import get_full_path

# Save charts to Desktop/Mio_Charts
OUTPUT_DIR = os.path.join(os.path.expanduser("~"), "Desktop", "Mio_Charts")

def generate_plot(file_path, plot_type="line", x_col=None, y_col=None):
    """Generates a chart from CSV, JSON, or EXCEL."""
    try:
        # FIX: Resolve the path using the current workspace
        full_path = get_full_path(file_path.strip())
        
        if not os.path.exists(full_path):
            return f"❌ File not found: {full_path}"
            
        if not os.path.exists(OUTPUT_DIR):
            os.makedirs(OUTPUT_DIR)
            
        # Load Data (Added Excel Support)
        if full_path.endswith('.csv'):
            df = pd.read_csv(full_path)
        elif full_path.endswith('.json'):
            df = pd.read_json(full_path)
        elif full_path.endswith(('.xls', '.xlsx')):
            df = pd.read_excel(full_path)
        else:
            return "❌ Unsupported file. Use CSV, JSON, or XLSX."

        # Setup Plot
        plt.figure(figsize=(10, 6))
        
        # Auto-detect columns if not specified
        if not x_col: x_col = df.columns[0]
        if not y_col: y_col = df.columns[1] if len(df.columns) > 1 else df.columns[0]

        # Generate Chart
        if plot_type == "bar":
            plt.bar(df[x_col], df[y_col])
        elif plot_type == "scatter":
            plt.scatter(df[x_col], df[y_col])
        elif plot_type == "hist":
            plt.hist(df[y_col])
        else:
            plt.plot(df[x_col], df[y_col]) # Default to Line

        plt.title(f"{plot_type.title()} Chart: {y_col} vs {x_col}")
        plt.xlabel(x_col)
        plt.ylabel(y_col)
        plt.grid(True)
        plt.tight_layout()

        # Save
        filename = f"plot_{len(os.listdir(OUTPUT_DIR))}.png"
        save_path = os.path.join(OUTPUT_DIR, filename)
        plt.savefig(save_path)
        plt.close() 

        return f"📊 Chart saved to: {save_path}"

    except Exception as e:
        return f"❌ Plotting Error: {e}"