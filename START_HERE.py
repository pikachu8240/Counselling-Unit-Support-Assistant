"""Double-click / run:  python START_HERE.py
Installs what is missing, starts the assistant on this PC and opens the browser.
Staff login: user "staff" / password "change-me-now" (change it in config.py before real use)."""
import subprocess, sys, threading, webbrowser, importlib.util, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
need = [p for p, m in [("flask", "flask"), ("scikit-learn", "sklearn"), ("joblib", "joblib"), ("pandas", "pandas"),
                       ("openpyxl", "openpyxl"), ("matplotlib", "matplotlib"), ("numpy", "numpy")] if importlib.util.find_spec(m) is None]
if need:
    print("Installing:", need); subprocess.check_call([sys.executable, "-m", "pip", "install", *need])
from app import app
threading.Timer(1.5, lambda: webbrowser.open("http://127.0.0.1:5000")).start()
print("Open http://127.0.0.1:5000   (Ctrl+C to stop)")
app.run(host="127.0.0.1", port=5000, debug=False)
