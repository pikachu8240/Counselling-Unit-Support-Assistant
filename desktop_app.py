"""Starts the assistant on this PC and opens the browser. Used for the .exe build."""
import threading, webbrowser
from app import app
if __name__ == "__main__":
    threading.Timer(1.5, lambda: webbrowser.open("http://127.0.0.1:5000")).start()
    app.run(host="127.0.0.1", port=5000, debug=False)
