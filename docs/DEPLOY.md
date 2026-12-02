# Deployment guide

## Can it run on GitHub Pages?
**No — not the working app.** GitHub Pages serves only static files (HTML/CSS/JS). This project is a Flask (Python) server with a
machine-learning model, login and an Excel file, so it needs a Python host. GitHub Pages can only show a *static preview*
(screenshots / a landing page), which is not the real assistant.
GitHub **is** useful as the source of the code: every host below can pull directly from the repository.

> The course brief says deployment is a **bonus** and that a real pilot is allowed **only with the counselling unit's approval**.
> Do not publish a public URL for real students before that approval, and never with the placeholder contacts or the default staff password.

## Options (ranked for this project)
| Host | Cost | Keeps `bookings.xlsx`? | Notes |
|---|---|---|---|
| **PythonAnywhere** (recommended, named in the brief) | free tier | ✅ yes (persistent disk) | simplest for Flask + scikit-learn; HTTPS included |
| Hugging Face Spaces (Docker) | free | ❌ resets on restart | uses the `Dockerfile` (port 7860) |
| Render | free | ❌ ephemeral disk | uses `render.yaml`; sleeps when idle |
| Unit's own PC / university server | – | ✅ | matches the "file stays on the unit's computer" rule best |

## PythonAnywhere — step by step
1. Create a free account at pythonanywhere.com.
2. **Consoles → Bash:**
   ```
   git clone https://github.com/pikachu8240/Counselling-Unit-Support-Assistant.git
   cd Counselling-Unit-Support-Assistant
   python3 -m venv venv && source venv/bin/activate
   pip install -r requirements.txt
   python train.py && python evaluate.py && python model_report.py
   ```
3. **Web → Add a new web app → Manual configuration** (same Python version as the venv).
4. Set *Virtualenv* to `/home/<you>/Counselling-Unit-Support-Assistant/venv`.
5. Edit the WSGI file so it contains only:
   ```python
   import sys, os
   path = "/home/<you>/Counselling-Unit-Support-Assistant"
   if path not in sys.path: sys.path.insert(0, path)
   os.environ["SECRET_KEY"] = "a-long-random-string"
   os.environ["COOKIE_SECURE"] = "1"
   os.environ["STAFF_PASSWORD_HASH"] = "<hash from the command in .env.example>"
   from wsgi import application
   ```
6. Press **Reload**. Open `https://<you>.pythonanywhere.com`.
7. Update later with `git pull` in the console, then Reload.

## Before ANY public deployment (checklist)
- [ ] Unit approved the deployment in writing
- [ ] Real contacts in `config.py` (phone, WhatsApp, email, room, hours)
- [ ] `STAFF_PASSWORD_HASH` and `SECRET_KEY` set through environment variables
- [ ] Specialists approved the dataset, replies and articles
- [ ] HTTPS only (`COOKIE_SECURE=1`)
- [ ] Privacy statement matches what is really stored

## Local one-click
Windows: double-click `run_local.bat` · macOS/Linux: `./run_local.sh` → opens http://127.0.0.1:5000
