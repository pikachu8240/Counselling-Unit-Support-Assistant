#!/usr/bin/env bash
# One-click local run (macOS / Linux)
cd "$(dirname "$0")"
[ -d venv ] || python3 -m venv venv
source venv/bin/activate
pip install -q -r requirements.txt
[ -f models/intent_model.joblib ] || { python train.py && python evaluate.py && python model_report.py; }
python app.py
