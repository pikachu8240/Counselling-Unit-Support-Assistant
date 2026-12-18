@echo off
cd /d "%~dp0.."
REM Run this on WINDOWS (PyInstaller cannot make a .exe from Linux/Mac).
python -m venv venv && call venv\Scripts\activate
pip install -r requirements.txt pyinstaller
pyinstaller --noconfirm --name CounsellingAssistant --onedir ^
  --add-data "templates;templates" --add-data "static;static" --add-data "data;data" ^
  --add-data "models;models" --add-data "reports;reports" --add-data "docs;docs" ^
  --collect-submodules sklearn --hidden-import sklearn.utils._typedefs ^
  --paths . --hidden-import ml.model_report windows_app\desktop_app.py
echo Done: dist\CounsellingAssistant\CounsellingAssistant.exe  (zip the whole folder to share it)
pause
