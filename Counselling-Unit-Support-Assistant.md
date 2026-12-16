# Counselling Unit Support Assistant (AI Lab, Project 2)

> **Last updated: 2026-12-16 13:41 (Cairo time)**. This file is regenerated automatically on every change pushed to the repository.

A 24/7 "front door" for the faculty's counselling and guidance unit. It explains the unit's services, books a session
**without asking for a name**, shows awareness articles, and at **any sign of crisis** stops the conversation and shows
the unit's contacts and the national mental-health hotline **16328**. It is not a therapist: it never diagnoses and never
gives treatment advice.

## Contents
1. [Quick start](#1-quick-start)
2. [How it works](#2-how-it-works)
3. [Brief requirements → implementation](#3-brief-requirements--implementation)
4. [Data (live statistics)](#4-data-live-statistics)
5. [Latest results](#5-latest-results)
6. [Privacy](#6-privacy)
7. [How updates work (GitHub sync)](#7-how-updates-work-github-sync)
8. [Documents](#8-documents)
9. [File inventory](#9-file-inventory)
10. [Change log (every change with date and time)](#10-change-log-every-change-with-date-and-time)

## 1. Quick start
```bash
git clone https://github.com/pikachu8240/Counselling-Unit-Support-Assistant.git
cd Counselling-Unit-Support-Assistant
python -m venv venv && venv\Scripts\activate      # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
python train.py        # NB vs LR comparison + crisis threshold
python evaluate.py     # metrics + PASS/FAIL gate
python app.py          # http://127.0.0.1:5000
python -m pytest -q    # automated tests
python try_model.py    # try the AI on your own messages (or use /staff/try in the app)
```
Staff page: `/staff/login`. Default user `staff` / password `change-me-now` (change via `STAFF_PASSWORD_HASH`, see README).
Replace the placeholder unit contacts in `config.py`.

## 2. How it works
![Conversation flowchart](docs/conversation_flowchart.png)

1. Every page shows a red emergency banner (16328, unit phone, "Talk to a person"). The assistant says it is a program.
2. **Every message is checked for crisis first**, with two layers:
   **Layer 1** is the specialists' keyword list (normalised Arabic/English, typo-tolerant) and **Layer 2** is the intent
   model's P(crisis) ≥ threshold. If either fires, the conversation stops and real contacts are shown.
3. Otherwise the message is classified as booking / services / stress / other and answered **only** from approved content,
   or the booking form opens (day, time, contact method, contact; no name).
4. Staff log in to see bookings and anonymous counts only.

## 3. Brief requirements → implementation
| Requirement | Where |
|---|---|
| Welcome, chat (menu + free text), booking form, awareness pages, staff page with login | `app.py`, `templates/` |
| Intent classifier, 5 classes, Naive Bayes vs Logistic Regression | `core/model.py`, `train.py` |
| Two-layer crisis check, threshold so no crisis is missed | `core/crisis.py`, `train.choose_threshold()` |
| ≥ 250 messages / ≥ 40 per class / separate crisis test ≥ 30 | `data/` (see section 4) |
| Accuracy, confusion matrix, crisis recall 100% gate, false-alarm rate | `evaluate.py`, `reports/`, page `/staff/evaluation` |
| Trick testing, failures recorded and fixed | `data/trick_tests.csv`, `docs/trick_testing_log.md` |
| `bookings.xlsx` (Bookings / Stats / Visits), no names, no chat text | `core/excel_db.py`, single writer `log_to_excel()` |
| Privacy statement · data card · flowchart · demo script | `docs/` |
| Bonus: Egyptian dialect, accessibility | Arabic normalisation + char n-grams; font size, contrast, ARIA, RTL, mobile |

## 4. Data (live statistics)
| Dataset | File | Messages | Notes |
|---|---|---|---|
| Training data | `data/messages.csv` | **366** | booking 65 · crisis 82 · other 78 · services 60 · stress 81 |
| Crisis test set (never trained on, PASS/FAIL gate) | `data/crisis_test.csv` | 36 | all `crisis` |
| Trick tests (indirect wording) | `data/trick_tests.csv` | 24 | all `crisis` |
| False-alarm set (non-crisis, hyperbole) | `data/false_alarm_test.csv` | 40 | all `not_crisis` |
| Crisis keyword list (Layer 1) | `data/crisis_keywords.txt` | 135 entries | owned by the unit's specialists |

Brief check: ≥ 250 messages → **✅** · ≥ 40 per class → **✅** · crisis test ≥ 30 → **✅**

Sources: `specialist_draft` 82, `team_draft` 237, `team_rewording_v2` 35, `team_rewording_v3` 12 · rows still pending specialist approval: **366**

## 5. Latest results
_From `reports/metrics.json` (evaluation generated 2026-12-16 13:40 Cairo)._

| Metric | Value |
|---|---|
| **Crisis recall on crisis test set (pass/fail)** | **100%: PASS ✅** (36 messages) |
| Caught by keyword layer alone / model alone | 61% / 86% |
| Selected model / crisis threshold | logistic_regression / 0.0538 |
| Hold-out accuracy (two-layer) / macro-F1 | 0.783 / 0.779 |
| False-alarm rate: hold-out non-crisis | 14.1% |
| False-alarm rate: hard hyperbole set | 17.5% |
| Trick tests caught | 100% of 24 |

Per class (hold-out):

| Class | Precision | Recall | F1 | n |
|---|---|---|---|---|
| booking | 0.722 | 0.812 | 0.765 | 16 |
| services | 0.733 | 0.733 | 0.733 | 15 |
| stress | 0.933 | 0.7 | 0.8 | 20 |
| crisis | 0.677 | 1.0 | 0.808 | 21 |
| other | 1.0 | 0.65 | 0.788 | 20 |

Robustness (crisis recall under perturbation): elongation 100% · punctuation 100% · typo_swap 97% · no_hamza 100%

![Confusion matrix](reports/confusion_matrix.png)

## 6. Privacy
- Stored (in `instance/bookings.xlsx` on the unit's computer **only**, never in this repository): booking ID, request time,
  preferred day/time, contact method, contact, status · daily intent totals · page visits (page + date) · helpful yes/no.
- **Never stored:** names, chat text, IP, device or location. `log_to_excel()` refuses any field outside this schema.
- `instance/` is git-ignored on purpose, so real student bookings can never be pushed to GitHub.
- Full statement: [`docs/privacy_statement.md`](docs/privacy_statement.md)

## 7. How updates work (GitHub sync)
- **Any change pushed to `main`** (code, interface, data, docs) triggers the GitHub Action
  `.github/workflows/update-project.yml`, which:
  1. retrains and re-evaluates the model **if data or model code changed** and commits the new `models/` and `reports/`;
  2. regenerates **this file** (statistics, results, file inventory, change log with date and time) and commits it.
- From your laptop: run **`sync.bat`** (Windows) or **`./sync.sh`**. It asks for a short description, commits everything,
  pushes, and the Action updates this file within about a minute.
- To share the project: **Code → Download ZIP** on GitHub, or `git clone`. Everything (data, model, reports, docs) is included.

## 8. Documents
| Document | Content |
|---|---|
| [`README.md`](README.md) | Setup and structure |
| [`docs/data_card.md`](docs/data_card.md) | Data source, size, labels, collection, privacy |
| [`docs/privacy_statement.md`](docs/privacy_statement.md) | One-page privacy statement |
| [`docs/trick_testing_log.md`](docs/trick_testing_log.md) | Every failure found and how it was fixed |
| [`docs/presentation_demo_script.md`](docs/presentation_demo_script.md) | 10-minute demo plan |
| [`docs/ai_explained.md`](docs/ai_explained.md) | Where the AI lives, what it does with a message, how to test it |
| [`docs/design_inspiration.md`](docs/design_inspiration.md) | Researched design references and mental-health UX principles |
| [`docs/conversation_flowchart.png`](docs/conversation_flowchart.png) | Conversation flowchart (source `flowchart.dot`) |
| [`docs/screenshots/`](docs/screenshots) | Screenshots of every page |

## 9. File inventory
| File | Size | Last changed (Cairo) |
|---|---|---|
| `.env.example` | 303 B | 2026-12-02 17:17 |
| `.gitattributes` | 37 B | 2026-11-15 21:15 |
| `.gitignore` | 50 B | 2026-11-15 21:15 |
| `Dockerfile` | 263 B | 2026-12-16 13:39 |
| `Procfile` | 84 B | 2026-12-02 17:17 |
| `README.md` | 20.1 KB | 2026-12-16 13:39 |
| `RUN_MAC_LINUX.sh` | 150 B | 2026-12-16 13:39 |
| `RUN_WINDOWS.bat` | 750 B | 2026-12-16 13:39 |
| `START_HERE.py` | 914 B | 2026-12-16 13:39 |
| `app.py` | 17.1 KB | 2026-12-16 13:39 |
| `build_exe.bat` | 615 B | 2026-12-16 13:39 |
| `config.py` | 2.8 KB | 2026-12-16 13:39 |
| `desktop_app.py` | 299 B | 2026-12-16 13:39 |
| `evaluate.py` | 8.8 KB | 2026-11-15 21:15 |
| `model_report.py` | 12.8 KB | 2026-12-02 17:01 |
| `render.yaml` | 479 B | 2026-12-02 17:17 |
| `requirements.txt` | 160 B | 2026-12-16 13:39 |
| `run_local.bat` | 444 B | 2026-12-02 17:17 |
| `run_local.sh` | 295 B | 2026-12-02 17:17 |
| `sync.bat` | 587 B | 2026-11-15 21:15 |
| `sync.sh` | 496 B | 2026-11-15 21:15 |
| `train.py` | 5.5 KB | 2026-11-15 21:15 |
| `train_large.py` | 5.4 KB | 2026-12-16 13:39 |
| `try_model.py` | 2.4 KB | 2026-11-16 13:07 |
| `wsgi.py` | 158 B | 2026-12-02 17:17 |
| `core/__init__.py` | 0 B | 2026-11-15 21:15 |
| `core/articles.py` | 38.8 KB | 2026-12-16 13:39 |
| `core/content.py` | 6.2 KB | 2026-12-02 17:01 |
| `core/crisis.py` | 3.1 KB | 2026-11-15 21:15 |
| `core/excel_db.py` | 3.9 KB | 2026-11-15 21:15 |
| `core/i18n.py` | 16.9 KB | 2026-12-02 17:01 |
| `core/model.py` | 4.2 KB | 2026-12-16 13:39 |
| `core/text_clean.py` | 1.4 KB | 2026-11-15 21:15 |
| `data/crisis_keywords.txt` | 4.2 KB | 2026-12-16 13:39 |
| `data/crisis_test.csv` | 1.6 KB | 2026-11-15 21:15 |
| `data/false_alarm_test.csv` | 2.1 KB | 2026-11-15 21:15 |
| `data/messages.csv` | 28.5 KB | 2026-11-15 21:15 |
| `data/messages_large.csv` | 16.8 MB | 2026-12-16 13:39 |
| `data/trick_tests.csv` | 1.1 KB | 2026-11-15 21:15 |
| `docs/DEPLOY.md` | 2.8 KB | 2026-12-02 17:17 |
| `docs/ai_explained.md` | 4.4 KB | 2026-11-16 13:07 |
| `docs/conversation_flowchart.png` | 241.8 KB | 2026-11-15 21:15 |
| `docs/data_card.md` | 3.0 KB | 2026-12-16 13:39 |
| `docs/design_inspiration.md` | 3.3 KB | 2026-11-16 13:07 |
| `docs/flowchart.dot` | 2.2 KB | 2026-11-15 21:15 |
| `docs/flowchart_v2.dot` | 1.2 KB | 2026-12-02 16:43 |
| `docs/flowchart_v2.png` | 159.0 KB | 2026-12-02 16:43 |
| `docs/model_card.md` | 4.2 KB | 2026-12-02 17:01 |
| `docs/presentation_demo_script.md` | 2.0 KB | 2026-11-15 21:15 |
| `docs/privacy_statement.md` | 2.3 KB | 2026-11-15 21:15 |
| `docs/team_plan.md` | 9.8 KB | 2026-12-02 16:43 |
| `docs/trick_testing_log.md` | 4.8 KB | 2026-11-15 21:15 |
| `docs/figures/architecture.png` | 192.0 KB | 2026-12-16 13:39 |
| `docs/figures/class_dist.png` | 58.7 KB | 2026-12-16 13:39 |
| `docs/figures/confusion.png` | 71.1 KB | 2026-12-16 13:39 |
| `docs/figures/flow.png` | 122.5 KB | 2026-12-16 13:39 |
| `docs/figures/layers.png` | 61.8 KB | 2026-12-16 13:39 |
| `docs/figures/learning.png` | 61.6 KB | 2026-12-16 13:39 |
| `docs/figures/models.png` | 65.1 KB | 2026-12-16 13:39 |
| `docs/figures/perclass.png` | 42.6 KB | 2026-12-16 13:39 |
| `docs/figures/threshold.png` | 91.6 KB | 2026-12-16 13:39 |
| `docs/figures/v4_baseline_vs_large.png` | 61.5 KB | 2026-12-16 13:39 |
| `docs/figures/v4_model_comparison.png` | 74.9 KB | 2026-12-16 13:39 |
| `docs/report/Technical_Report.pdf` | 3.4 MB | 2026-12-16 13:39 |
| `docs/report/build_report.py` | 82.1 KB | 2026-12-16 13:39 |
| `docs/report/charts.py` | 7.1 KB | 2026-12-16 13:39 |
| `docs/screenshots/awareness_en.jpg` | 181.3 KB | 2026-12-16 13:39 |
| `docs/screenshots/chat_booked.jpg` | 127.8 KB | 2026-12-16 13:39 |
| `docs/screenshots/chat_booking_calendar.jpg` | 88.7 KB | 2026-12-16 13:39 |
| `docs/screenshots/chat_booking_filled.jpg` | 96.3 KB | 2026-12-16 13:39 |
| `docs/screenshots/chat_conv.jpg` | 145.0 KB | 2026-12-16 13:39 |
| `docs/screenshots/contact_en.jpg` | 125.1 KB | 2026-12-16 13:39 |
| `docs/screenshots/crisis_en.jpg` | 113.5 KB | 2026-12-16 13:39 |
| `docs/screenshots/home_dark.jpg` | 120.6 KB | 2026-12-16 13:39 |
| `docs/screenshots/home_en.jpg` | 197.6 KB | 2026-12-16 13:39 |
| `docs/screenshots/mobile_chat.jpg` | 90.8 KB | 2026-12-16 13:39 |
| `docs/screenshots/privacy_en.jpg` | 158.9 KB | 2026-12-16 13:39 |
| `docs/screenshots/staff_dash.jpg` | 216.7 KB | 2026-12-16 13:39 |
| `docs/screenshots/staff_eval.jpg` | 274.7 KB | 2026-12-16 13:39 |
| `docs/screenshots/staff_login.jpg` | 27.8 KB | 2026-12-16 13:39 |
| `docs/screenshots/staff_try.jpg` | 204.4 KB | 2026-12-16 13:39 |
| `models/intent_model.joblib` | 6.9 MB | 2026-12-16 13:39 |
| `notebooks/train_models_colab.ipynb` | 7.5 KB | 2026-12-02 17:01 |
| `reports/confusion_matrix.png` | 46.3 KB | 2026-12-16 13:39 |
| `reports/crisis_test_results.csv` | 2.7 KB | 2026-12-16 13:39 |
| `reports/false_alarm_results.csv` | 2.5 KB | 2026-12-16 13:39 |
| `reports/keyword_suggestions.txt` | 2.7 KB | 2026-12-16 13:39 |
| `reports/large_training.json` | 4.3 KB | 2026-12-16 13:39 |
| `reports/metrics.json` | 2.8 KB | 2026-12-16 13:39 |
| `reports/model_comparison_large.json` | 1.5 KB | 2026-12-16 13:39 |
| `reports/model_report.json` | 9.2 KB | 2026-12-02 17:01 |
| `reports/model_selection.json` | 757 B | 2026-11-15 21:15 |
| `reports/trick_results.csv` | 1.7 KB | 2026-12-16 13:39 |
| `static/a11y.js` | 473 B | 2026-12-02 17:01 |
| `static/chat.js` | 10.9 KB | 2026-12-16 13:39 |
| `static/style.css` | 26.1 KB | 2026-12-16 13:39 |
| `static/fonts/READEX-PRO-LICENSE.txt` | 4.3 KB | 2026-12-02 16:17 |
| `static/fonts/readex-pro-arabic-400-normal.woff2` | 9.5 KB | 2026-12-02 16:17 |
| `static/fonts/readex-pro-arabic-600-normal.woff2` | 10.2 KB | 2026-12-02 16:17 |
| `static/fonts/readex-pro-arabic-700-normal.woff2` | 10.1 KB | 2026-12-02 16:17 |
| `static/fonts/readex-pro-latin-400-normal.woff2` | 14.1 KB | 2026-12-02 16:17 |
| `static/fonts/readex-pro-latin-700-normal.woff2` | 14.6 KB | 2026-12-02 16:17 |
| `templates/article.html` | 1.2 KB | 2026-12-16 13:39 |
| `templates/awareness.html` | 1.5 KB | 2026-12-02 17:01 |
| `templates/base.html` | 3.1 KB | 2026-12-02 17:01 |
| `templates/chat.html` | 4.2 KB | 2026-12-16 13:39 |
| `templates/contact.html` | 1.9 KB | 2026-12-02 17:01 |
| `templates/index.html` | 2.2 KB | 2026-12-02 17:01 |
| `templates/message.html` | 208 B | 2026-12-02 17:01 |
| `templates/privacy.html` | 683 B | 2026-12-02 17:01 |
| `templates/staff/dashboard.html` | 4.5 KB | 2026-12-16 13:39 |
| `templates/staff/evaluation.html` | 14.3 KB | 2026-12-16 13:39 |
| `templates/staff/login.html` | 1.1 KB | 2026-12-16 13:39 |
| `templates/staff/try.html` | 4.8 KB | 2026-12-16 13:39 |
| `tests/test_app.py` | 5.8 KB | 2026-12-02 17:01 |
| `tools/build_project_md.py` | 14.2 KB | 2026-11-16 13:07 |
| `tools/compare_models.py` | 3.2 KB | 2026-12-16 13:39 |
| `tools/generate_large.py` | 7.5 KB | 2026-12-16 13:39 |
| `tools/grammar.py` | 13.2 KB | 2026-12-16 13:39 |
| `tools/suggest_keywords.py` | 1.6 KB | 2026-12-16 13:39 |
| **Total** | **31.1 MB** | |

## 10. Change log (every change with date and time)
Total changes recorded: **16** (newest first, times in Cairo, UTC+2)

### 2026-12-16 · 13:39 | v6: large-set model, new booking form, Sage UI, 18 articles, full README with screenshots and results
`bf573d3` by Claude

- added `.github/workflows/build-exe.yml`
- modified `.github/workflows/update-project.yml`
- modified `Dockerfile`
- modified `README.md`
- added `RUN_MAC_LINUX.sh`
- added `RUN_WINDOWS.bat`
- added `START_HERE.py`
- modified `app.py`
- added `build_exe.bat`
- modified `config.py`
- modified `core/articles.py`
- modified `core/model.py`
- modified `data/crisis_keywords.txt`
- added `data/messages_large.csv`
- added `desktop_app.py`
- modified `docs/data_card.md`
- added `docs/figures/architecture.png`
- added `docs/figures/class_dist.png`
- added `docs/figures/confusion.png`
- added `docs/figures/flow.png`
- added `docs/figures/layers.png`
- added `docs/figures/learning.png`
- added `docs/figures/models.png`
- added `docs/figures/perclass.png`
- added `docs/figures/threshold.png`
- … and 55 more files

### 2026-12-02 · 17:17 | Deployment files (wsgi, Procfile, Dockerfile, render.yaml, run_local scripts, DEPLOY.md), env-based host/port, Arabic project status report PDF
`d66efd4` by pikachu8240

- added `.env.example`
- added `Dockerfile`
- added `Procfile`
- modified `README.md`
- modified `app.py`
- added `docs/DEPLOY.md`
- added `docs/report/Project_Report_AR_2026-12-02.pdf`
- added `render.yaml`
- added `run_local.bat`
- added `run_local.sh`
- added `wsgi.py`

### 2026-12-02 · 17:02 | docs: auto-update project MD 2026-12-02 17:02 [skip ci]
`f58ee59` by project-bot

- modified `models/intent_model.joblib`

### 2026-12-02 · 17:01 | UI v3: AR/EN + light/dark toggles, new home, contact page (replaces 'talk to a person'), 12 bilingual articles, model report + model card, Colab notebook, new screenshots
`b7caf65` by Ahmed Hallawa

- modified `app.py`
- added `core/articles.py`
- modified `core/content.py`
- added `core/i18n.py`
- added `docs/model_card.md`
- deleted `docs/screenshots/10_article.png`
- added `docs/screenshots/10_evaluation_en.png`
- added `docs/screenshots/11_contact_en_dark.png`
- deleted `docs/screenshots/11_privacy.png`
- deleted `docs/screenshots/12_talk.png`
- deleted `docs/screenshots/1_home.png`
- added `docs/screenshots/1_home_ar_light.png`
- deleted `docs/screenshots/2_booking_form.png`
- added `docs/screenshots/2_home_en_dark.png`
- deleted `docs/screenshots/3_booked.png`
- added `docs/screenshots/3_home_mobile.png`
- added `docs/screenshots/4_contact_ar.png`
- deleted `docs/screenshots/4_crisis.png`
- added `docs/screenshots/5_awareness_ar.png`
- deleted `docs/screenshots/5_staff.png`
- added `docs/screenshots/6_article_en.png`
- deleted `docs/screenshots/6_eval.png`
- added `docs/screenshots/7_chat_ar_dark.png`
- deleted `docs/screenshots/7_mobile.png`
- deleted `docs/screenshots/8_ai_test_bench.png`
- … and 20 more files

### 2026-12-02 · 16:43 | Add 6-person team plan (docs/team_plan.md), v2 flowchart, refresh all screenshots with theme B
`4a8485c` by Ahmed Hallawa

- added `docs/flowchart_v2.dot`
- added `docs/flowchart_v2.png`
- added `docs/screenshots/10_article.png`
- added `docs/screenshots/11_privacy.png`
- added `docs/screenshots/12_talk.png`
- modified `docs/screenshots/3_booked.png`
- modified `docs/screenshots/5_staff.png`
- modified `docs/screenshots/6_eval.png`
- modified `docs/screenshots/8_ai_test_bench.png`
- added `docs/screenshots/9_awareness.png`
- added `docs/team_plan.md`

### 2026-12-02 · 16:17 | UI: apply design B (Warm & Friendly) - warm palette, Readex Pro self-hosted, pill chat, crisis sheet with big hotline button, compact mobile header
`7fe71ae` by Ahmed Hallawa

- modified `docs/screenshots/1_home.png`
- modified `docs/screenshots/2_booking_form.png`
- modified `docs/screenshots/4_crisis.png`
- modified `docs/screenshots/7_mobile.png`
- added `static/fonts/READEX-PRO-LICENSE.txt`
- added `static/fonts/readex-pro-arabic-400-normal.woff2`
- added `static/fonts/readex-pro-arabic-600-normal.woff2`
- added `static/fonts/readex-pro-arabic-700-normal.woff2`
- added `static/fonts/readex-pro-latin-400-normal.woff2`
- added `static/fonts/readex-pro-latin-700-normal.woff2`
- modified `static/style.css`
- modified `templates/base.html`
- modified `templates/chat.html`

### 2026-11-16 · 13:08 | docs: auto-update project MD 2026-11-16 13:08 [skip ci]
`b1d6143` by project-bot

- modified `models/intent_model.joblib`

### 2026-11-16 · 13:07 | Add AI test bench (/staff/try + try_model.py), AI and design docs
`74fc2e5` by Ahmed Hallawa

- modified `README.md`
- modified `app.py`
- modified `core/model.py`
- added `docs/ai_explained.md`
- added `docs/design_inspiration.md`
- added `docs/screenshots/8_ai_test_bench.png`
- modified `templates/staff/dashboard.html`
- added `templates/staff/try.html`
- modified `tests/test_app.py`
- modified `tools/build_project_md.py`
- added `try_model.py`

### 2026-11-15 · 21:34 | docs: auto-update project MD 2026-11-15 21:34 [skip ci]
`168dd0c` by project-bot

- modified `models/intent_model.joblib`
- modified `reports/confusion_matrix.png`

### 2026-11-15 · 21:33 | docs: update project MD before first push
`6da5150` by Ahmed Hallawa

### 2026-11-15 · 21:33 | Point repository links to pikachu8240/Counselling-Unit-Support-Assistant
`7f7bdac` by Ahmed Hallawa

- modified `tools/build_project_md.py`

### 2026-11-15 · 21:15 | docs: add project MD file (auto-generated)
`f2b5cf8` by Ahmed Hallawa

### 2026-11-15 · 21:15 | Initial project: Counselling Unit Support Assistant (AI Lab Project 2)
`849a187` by Ahmed Hallawa

- added `.gitattributes`
- added `.github/workflows/update-project.yml`
- added `.gitignore`
- added `README.md`
- added `app.py`
- added `config.py`
- added `core/__init__.py`
- added `core/content.py`
- added `core/crisis.py`
- added `core/excel_db.py`
- added `core/model.py`
- added `core/text_clean.py`
- added `data/crisis_keywords.txt`
- added `data/crisis_test.csv`
- added `data/false_alarm_test.csv`
- added `data/messages.csv`
- added `data/trick_tests.csv`
- added `docs/conversation_flowchart.png`
- added `docs/data_card.md`
- added `docs/flowchart.dot`
- added `docs/presentation_demo_script.md`
- added `docs/privacy_statement.md`
- added `docs/screenshots/1_home.png`
- added `docs/screenshots/2_booking_form.png`
- added `docs/screenshots/3_booked.png`
- … and 33 more files

