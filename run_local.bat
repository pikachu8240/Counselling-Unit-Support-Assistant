@echo off
REM One-click local run (Windows). Double-click this file.
cd /d "%~dp0"
if not exist venv (
  echo Creating virtual environment...
  python -m venv venv
)
call venv\Scripts\activate
python -m pip install -q -r requirements.txt
if not exist models\intent_model.joblib (
  echo Training the model...
  python train.py
  python evaluate.py
  python model_report.py
)
start "" http://127.0.0.1:5000
python app.py
pause
