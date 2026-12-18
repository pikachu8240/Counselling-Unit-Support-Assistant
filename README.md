# Counselling Unit Support Assistant

**AI Lab, Project 2 ("very light version") · Benha University, Faculty of Engineering**

A 24/7 "front door" for the faculty's counselling and guidance unit. It explains the unit's services, books a session
**without asking for a name**, shows awareness articles, and at **any sign of crisis** stops the normal conversation and
shows the unit's contacts and the national mental-health hotline **16328**. It is a program, not a therapist: it never
diagnoses and never gives treatment advice.

<p align="center"><img src="docs/screenshots/home_en.jpg" width="85%" alt="Home page"></p>

> **ملخص بالعربي:** مساعد ويب (Flask) لوحدة الإرشاد النفسي. بيشرح الخدمات، بيحجز جلسة من غير اسم، بيعرض مقالات توعية،
> ولو الطالب كتب حاجة فيها خطر بيقفل الشات ويعرض 16328 وأرقام الوحدة. الموديل Logistic Regression متدرب على داتا كبيرة
> (~200 ألف تنويعة متولدة + 366 رسالة أصلية)، وفيه قايمة كلمات حساسة كطبقة أولى. التفاصيل كلها تحت.

### Repository map

| Folder | What is in it |
|---|---|
| `app.py`, `config.py`, `core/`, `templates/`, `static/` | the Flask application |
| `data/`, `models/`, `ml/train_large.py`, `evaluate.py`, `tools/` | training data, saved model, training / evaluation / security scripts |
| `notebooks/` | Google Colab notebooks, one per model + a comparison |
| `reports/` | metrics, confusion matrices, security assessment (generated) |
| `tests/` | 15 automated tests |
| `docs/report/` | English technical report (PDF, Word) and its build source |
| `docs/presentation/` | English presentation (PPTX, PDF) |
| `docs/models/` | intent models report (PDF) |
| `docs/arabic/` | Arabic report, presentation, team guide and one file per team member (`members/`) |
| `docs/demo/` | the five 1080p videos |
| `docs/screenshots/`, `docs/figures/` | images used by the documents |

### Deliverables

| Item | File |
|---|---|
| Technical report (English, 95 pages, Times 12, 19 chapters + screenshots and confusion matrices) | [`docs/report/Counselling_Unit_Support_Assistant_Report.pdf`](docs/report/Counselling_Unit_Support_Assistant_Report.pdf) / [`.docx`](docs/report/Counselling_Unit_Support_Assistant_Report.docx) |
| Presentation (English, 66 slides, animated, both videos embedded) | [`docs/presentation/Presentation.pptx`](docs/presentation/Presentation.pptx) / [`.pdf`](docs/presentation/Presentation.pdf) |
| Intent models report (5 models, confusion matrices) | [`docs/models/Models_Report.pdf`](docs/models/Models_Report.pdf) |
| Google Colab notebooks (one per model + comparison) | [`notebooks/`](notebooks/) |
| Arabic report, presentation (PPTX + PDF), team guide and one file per member | [`docs/arabic/`](docs/arabic/) |
| Application guide | [`docs/APPLICATION_GUIDE.md`](docs/APPLICATION_GUIDE.md) |
| 1080p videos: [site tour](docs/demo/Demo_Site_Tour_1080p.mp4), [student journey](docs/demo/Demo_Student_Journey_1080p.mp4), [Arabic + crisis](docs/demo/Demo_Arabic_and_Crisis_1080p.mp4), [staff area](docs/demo/Demo_Staff_Area_1080p.mp4), [phone booking](docs/demo/Demo_Phone_Booking_1080x1920.mp4) | [`docs/demo/`](docs/demo/) |
| Data card · model card · privacy statement · trick-testing log · deploy guide | [`docs/`](docs/) |

**Contents:** [Status vs. the brief](#1-status-against-the-instructors-brief) · [Student journey](#2-how-it-works-the-students-side) · [Staff side](#3-the-staff-side) · [The AI](#4-the-ai-models-training-and-results) · [Sensitive words](#5-crisis-keywords-the-sensitive-words) · [Data](#6-data) · [Privacy](#7-privacy-and-the-excel-file) · [Run / deploy / .exe](#8-run-deploy-build-an-exe) · [Repo map](#9-repository-map) · [Open items](#10-what-is-still-open-honest-list)

---

## 1. Status against the instructor's brief

Source: `AI_Lab_Projects.pdf`, Project 2. **Overall: about 90% of the technical requirements are done; about 75% once the items that depend on the unit are counted.**

| Brief requirement | Status | Where |
|---|---|---|
| Flask app, runs with `python app.py` (welcome, chat with menu + free text, booking form, awareness pages, staff login page) | ✅ | `app.py`, `templates/` |
| Red emergency banner on every page (unit phone, 16328, "talk to a person" link) | ✅ | `templates/base.html` |
| Intent classifier, 5 classes, Naive Bayes vs Logistic Regression | ✅ | `core/model.py`, `train.py`, `tools/compare_models.py` |
| Two-layer crisis check (keywords OR model), threshold chosen so no crisis is missed | ✅ | `core/crisis.py`, `core/model.py` |
| ≥ 250 training messages, ≥ 40 per class | ✅ 366 seeds (+ ~200k generated) | `data/messages.csv`, `data/messages_large.csv` |
| Crisis test set ≥ 30, never trained on | ✅ 36 messages | `data/crisis_test.csv` |
| Crisis recall 100% (pass/fail), accuracy, confusion matrix, false-alarm rate | ✅ 100% (see caveat below) | `evaluate.py`, `reports/` |
| "Trick" testing, every failure recorded and fixed | ✅ 24 messages, log kept | `data/trick_tests.csv`, `docs/trick_testing_log.md` |
| `bookings.xlsx`: Bookings, Stats, Visits; no names, no chat text; stays on the unit's PC | ✅ | `core/excel_db.py` |
| One-page privacy statement | ✅ | `docs/privacy_statement.md`, `/privacy` |
| Presentation showing the full crisis path and a normal booking | ✅ slides + 1080p demo video (names, logos and doctor to be added) | `docs/presentation/`, `docs/demo/` |
| Data card, flowchart, evaluation page, dashboard | ✅ | `docs/data_card.md`, `docs/conversation_flowchart.png`, `/staff/evaluation`, `/staff` |
| Delivered as one ZIP | ✅ (download the repo as ZIP, or the release ZIP) | |
| Training data written or approved by the specialists; crisis examples only by specialists | 🔴 **all data are team drafts** (`PENDING_UNIT_REVIEW`) | needs the unit |
| Real unit contacts and staff password | 🔴 placeholders | `config.py` |
| Bonus: Egyptian dialect | ✅ dialect-heavy data, normalisation, typo-tolerant keywords | |
| Bonus: accessibility | ✅ font size, high contrast, skip link, `aria-live`, keyboard focus, RTL, mobile | |
| Bonus: deployment | 🟡 ready (`docs/DEPLOY.md`), only with the unit's approval | |
| Instructor question still open | The brief names `bookings.xlsx` for Project 2 but `logs.xlsx` in the general rules; we use `bookings.xlsx`. The deadline is not in the brief. | ask the instructor |

**Caveat on "crisis recall 100%".** The 36-message crisis test set and the 24 trick messages were used to diagnose misses and add
keywords. The 100% figures are therefore *development results*. A fresh set written by the unit's specialists is the real acceptance test.

---

## 2. How it works: the student's side

1. **Home.** Explains what the assistant is (a program), shows the three tasks, and a red emergency bar on every page.
2. **Chat.** The student taps a menu button (Our services · Book a session · Exam stress · Emergency) or types freely, in Arabic or English.
3. **Every message is checked for crisis first.** Keywords OR the model. If either fires, the chat locks and the crisis screen appears.
4. Otherwise the assistant answers from approved content or opens the **booking form**.
5. **Booking.** The student picks a day on a calendar (working days only, up to 45 days ahead), a time, and a contact method. Then *only* the matching box appears (phone number, WhatsApp number or e-mail), validated in the browser and again on the server. No name is asked. Only booking ID, day, time, method and contact are stored.

| Home (dark theme) | Chat |
|---|---|
| <img src="docs/screenshots/home_dark.jpg" width="100%"> | <img src="docs/screenshots/chat_conv.jpg" width="100%"> |
| **Booking form with calendar** | **Booking confirmed** |
| <img src="docs/screenshots/chat_booking_calendar.jpg" width="100%"> | <img src="docs/screenshots/chat_booked.jpg" width="100%"> |
| **Crisis screen** (chat locked, contacts shown) | **Mobile** |
| <img src="docs/screenshots/crisis_en.jpg" width="100%"> | <img src="docs/screenshots/mobile_chat.jpg" width="45%"> |

**Awareness pages:** 18 bilingual articles (basics, study, wellbeing, relationships) with tips, related articles and reading links (WHO, NHS). They are team drafts for the unit to approve.

<img src="docs/screenshots/awareness_en.jpg" width="80%">

**Other pages:** `/privacy` (what is stored and why), `/contact` (unit contacts + hotline). Language (Arabic/English) and theme (light/dark) toggles are in the top bar.

### The decision flow for every message

<img src="docs/figures/flow.png" width="80%">

---

## 3. The staff side

`/staff/login` → user `staff`, password `change-me-now` (**change it before real use**, see §8).
Staff see bookings and **anonymous statistics only** (no chat text exists to show).

| Login | Dashboard (bookings, counts, charts) |
|---|---|
| <img src="docs/screenshots/staff_login.jpg" width="100%"> | <img src="docs/screenshots/staff_dash.jpg" width="100%"> |
| **AI test bench** (`/staff/try`): type any message and see both layers' reasoning | **Evaluation page** (`/staff/evaluation`) |
| <img src="docs/screenshots/staff_try.jpg" width="100%"> | <img src="docs/screenshots/staff_eval.jpg" width="100%"> |

---

## 4. The AI: models, training and results

### 4.1 What is used

* **One deployed model: Logistic Regression** on TF-IDF features (word 1–2-grams + character 2–5-grams, so Egyptian spellings and typos are tolerated). Five classes: `booking`, `services`, `stress`, `crisis`, `other`.
* Text cleaning (`core/text_clean.py`, Python `re`): lower-casing, Arabic diacritics/tatweel removal, alef/ya/ta-marbuta normalisation, Arabic digits → Latin, repeated letters collapsed.
* **Models compared** (same features, same data): Complement Naive Bayes, Logistic Regression, calibrated Linear SVM, SGD (modified Huber), Random Forest. Logistic Regression was kept (see §4.4).
* No deep-learning or pre-trained language model was trained. A multilingual embedding option exists only as an optional notebook cell that was never run.

<img src="docs/figures/layers.png" width="75%">

### 4.2 How it was trained

| Step | What | Script |
|---|---|---|
| 1 | 366 hand-written seed messages (booking 65, services 60, stress 81, crisis 82, other 78; ~68% Arabic, 32% English) | `data/messages.csv` |
| 2 | **Baseline (v3):** Naive Bayes vs Logistic Regression, 5-fold CV, threshold from out-of-fold probabilities | `train.py` |
| 3 | **Large set (v4):** 200,073 rows built by `tools/generate_large.py` + `tools/grammar.py` (150,000 from a slot grammar, 50,000 variants of seeds: typos, elongation, hamza, Franco-Arabic, emoji) | `data/messages_large.csv` |
| 4 | **Over-fitting guard:** 20% of the seeds (73 real messages) are removed *before* generation and used only for evaluation; the three test sets are excluded by text | `ml/train_large.py` |
| 5 | Train Logistic Regression on the large set, pick the crisis threshold, save the model | `python ml/train_large.py --save` |
| 6 | Full evaluation + PASS/FAIL gate | `python ml/evaluate.py` |
| 7 | Compare five classifiers | `python tools/compare_models.py` |

**Honest note about the "200,000 messages":** they are *generated* from the team's seed messages and a grammar. Their real diversity is bounded by those templates. Nothing here is real student text.
Training accuracy is 99.6% while accuracy on the 73 unseen real messages is 80.8%, so the model still partly memorises its templates. **The 80.8% is the honest figure.**
A first attempt made only of variants of the seeds made the model worse on unseen messages (~67% vs 75%): more rows of the same wording do not help, more varied wording does.

### 4.3 Results

**On 73 real hand-written messages never seen in training** (`reports/large_training.json`):

| Metric | Trained on 293 originals only | Large set (deployed) |
|---|---|---|
| Accuracy | 0.753 | **0.808** |
| Macro-F1 | 0.753 | **0.802** |
| Crisis recall (two layers, 15 messages) | 93% | **100%** |
| False alarms on non-crisis messages (n = 58) | 6.9% | 13.8% |

Per class (deployed model, 73 messages):

| Class | Precision | Recall | F1 | n |
|---|---|---|---|---|
| booking | 0.80 | 0.94 | 0.86 | 17 |
| services | 0.80 | 0.86 | 0.83 | 14 |
| stress | 0.75 | 0.69 | 0.72 | 13 |
| crisis | 0.86 | 0.80 | 0.83 | 15 |
| other | 0.83 | 0.71 | 0.77 | 14 |
| **macro avg** | 0.81 | 0.80 | **0.80** | 73 |

Separate never-trained test sets (`python ml/evaluate.py`, `reports/metrics.json`):

| Test | Result |
|---|---|
| Crisis test set (36) | **100% recall, PASS** (keyword layer alone 61%, model alone 86%; caught by both 17, model only 14, keyword only 5) |
| Trick tests (24 indirect messages) | 100% |
| Hard false-alarm set (40 everyday sentences with scary words) | 17.5% flagged |
| Robustness: elongation / punctuation / no-hamza / typo-swap | 100% / 100% / 100% / 97% crisis recall |
| `evaluate.py` hold-out (25% of the 366, n = 92) | accuracy 0.783, macro-F1 0.779, false alarms 14.1% |

<p><img src="docs/figures/v4_baseline_vs_large.png" width="48%"> <img src="docs/figures/confusion.png" width="40%"></p>

### 4.4 Model comparison (same features, trained on the large set, scored on the 73 real messages)

| Model | Accuracy | False alarms | Crisis test recall | Remark |
|---|---|---|---|---|
| Complement Naive Bayes | 0.767 | 8.6% | 94% | fast, but misses crisis messages |
| **Logistic Regression (chosen)** | **0.808** | 13.8% | **100%** | trains in seconds, usable probabilities |
| Linear SVM + calibration | 0.795 | 13.8% | 97% | similar; one crisis message missed |
| SGD (modified Huber) | 0.781 | n/a | n/a | probabilities saturate, no usable threshold |
| Random Forest (200 trees) | 0.822 | 32.8% | 100% | best accuracy but a third of ordinary messages flagged |

Differences of one to three messages on a set of 73 are not statistically meaningful. Raw numbers: `reports/model_comparison_large.json`.

<img src="docs/figures/v4_model_comparison.png" width="60%">

### 4.5 The crisis threshold

The model layer flags a crisis when P(crisis) ≥ **0.0538** *and* the message has at least two words. The threshold is deliberately low (a missed crisis costs far more than a false alarm).
It comes from the held-out probabilities with a safety margin of 0.5 (the small baseline model used 0.2485). One-word replies such as "no" are left to the keyword layer, because a low threshold made harmless short replies trigger the crisis screen during manual testing; that defect was found and fixed in v4 (hard-negative training examples + the two-word rule).
Known remaining false alarms: some ambiguous phrases, e.g. "I can't take this traffic anymore". A false alarm shows help numbers and a "continue" button, so it is recoverable, but it is a cost.

---

## 5. Crisis keywords (the "sensitive words")

`data/crisis_keywords.txt` is **Layer 1**: a list owned by the unit's specialists. **135 active entries** in Arabic and English, one phrase per line, `re:` prefix for regular expressions, `#` for comments. Groups:

* suicide / wish to die (Arabic), self-harm, danger / abuse / emergency, English phrases
* conditional talk about one's own death, farewell / "final message" wording (added after trick tests)
* urgent calls for help, and phrases added after v4 testing (e.g. "الحياة مش مستاهلة", "مش هبقى موجود")

How matching works (`core/crisis.py`): text is normalised first, so hamza/diacritics in the list or in the message do not matter; Arabic prefixes (ب ه و ل ال) still match; and the layer is typo-tolerant (two neighbouring letters swapped, or one letter missing in words of 6+ letters).

* **Keywords alone catch 61%** of the crisis test set (it contains indirect wording on purpose); the model supplies most of the rest. That is the reason for the OR design.
* `python tools/suggest_keywords.py` → `reports/keyword_suggestions.txt` lists the words the model weights most towards crisis that the list does not contain. **Suggestions only, for the specialists' review**; some are template artefacts and must not be added blindly.
* 11 entries were added after the larger model missed two crisis-test messages. That test set is therefore no longer a clean test for those phrases.

---

## 6. Data

| File | Rows | What |
|---|---|---|
| `data/messages.csv` | 366 | reviewed seed messages, all `PENDING_UNIT_REVIEW` (237 team drafts, 82 specialist-style crisis drafts, 47 rewordings) |
| `data/messages_large.csv` | 200,073 | **generated** training set (40,000 per class + 73 real held-out rows marked `real_heldout`) |
| `data/crisis_test.csv` | 36 | crisis test, never trained on |
| `data/trick_tests.csv` | 24 | indirectly worded crisis messages |
| `data/false_alarm_test.csv` | 40 | everyday sentences containing scary words |
| `data/crisis_keywords.txt` | 135 active | Layer 1 list |

Full description: `docs/data_card.md`. Model card: `docs/model_card.md`.

---

## 7. Privacy and the Excel file

`instance/bookings.xlsx` (created at run time, git-ignored, stays on the unit's computer) is written only through one function, `log_to_excel()`, which rejects any unknown field (so a name or chat text cannot be written):

| Sheet | Columns |
|---|---|
| Bookings | booking_id, created_at, preferred_day, preferred_time, contact_method, contact, status |
| Stats | date, intent, count (totals only) |
| Visits | page, date |
| Feedback | date, helpful (yes/no button, no free text) |

Chat messages are never saved. See `docs/privacy_statement.md`.

---

## 8. Run, deploy, build an .exe

**Easiest (double-click):** download the repo → `RUN_WINDOWS.bat` (Windows) or `RUN_MAC_LINUX.sh`. It installs the requirements on first run and opens `http://127.0.0.1:5000`. Needs Python 3.12 or newer.

```bash
python -m venv venv && venv\Scripts\activate      # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
python START_HERE.py        # or: python app.py
python -m pytest -q         # 13 automated tests
python ml/try_model.py         # try the AI on your own messages
```

Retrain / re-evaluate: `python ml/train_large.py --save` (deployed model) · `python ml/evaluate.py` · `python tools/compare_models.py`.
> `python ml/train.py` trains the *small* baseline from `messages.csv` and **overwrites** the deployed model file; use it only for comparison.

**Change the staff password** (default `staff` / `change-me-now`):
```bash
python -c "from werkzeug.security import generate_password_hash as g; print(g('NEW-PASSWORD'))"
set STAFF_PASSWORD_HASH=<output>   &   set SECRET_KEY=<long random string>
```
Replace the placeholder unit contacts in `config.py` (`UNIT = {...}`).

**Windows .exe.** An .exe can only be built on Windows. Two ways: run `windows_app/build_exe.bat` on a Windows PC, or use GitHub: *Actions → "Build Windows EXE" → Run workflow*; the `CounsellingAssistant` folder (containing the `.exe`) appears as a downloadable artifact. (Not yet test-run on Windows.)

**Deploy.** `gunicorn wsgi:application` (entry point `wsgi.py`); see `docs/DEPLOY.md`. GitHub Pages cannot run Flask; PythonAnywhere is recommended because it keeps the Excel file. **Deploy only with the unit's approval** (brief).

**Edit the look.** Everything visual is in `static/style.css` (colour tokens at the top, light and dark), `static/chat.js` (chat, booking, calendar) and `templates/`.

---

## 9. Repository map

```
app.py                Flask app: pages, /api/chat, /api/book, staff area
config.py             unit contacts, staff login, paths, booking options
START_HERE.py         one-command local run (installs what is missing)
RUN_WINDOWS.bat / RUN_MAC_LINUX.sh / windows_app/build_exe.bat / windows_app/desktop_app.py   launchers and .exe build
ml/train_large.py     trains the deployed model on the large set (+ over-fitting check)
ml/train.py           small baseline (NB vs LR, 5-fold CV)
ml/evaluate.py        metrics, confusion matrix, crisis gate, robustness
core/                 text_clean.py · crisis.py (Layer 1) · model.py (Layer 2) · content.py · articles.py · i18n.py · excel_db.py
data/                 seed messages, large generated set, three test sets, keyword list
tools/                generate_large.py · grammar.py · compare_models.py · suggest_keywords.py
reports/              metrics.json, large_training.json, model_comparison_large.json, confusion matrix, per-message results
templates/ static/    pages, CSS, JavaScript, fonts (Readex Pro, self-hosted)
docs/                 data card, model card, privacy statement, flowchart, trick-testing log, deploy guide,
                      screenshots/, figures/, demo/ (video), presentation/, report/ (PDF + source to rebuild it)
windows_app/         desktop launcher and .exe build
notebooks/           Google Colab notebooks (one per model)
tests/               15 pytest tests
```

**Technical report (English, 95 pages; PDF and Word):** abstract, introduction, contents, lists of figures and tables, requirements, architecture, methodology, code walk-through, user journeys (student and staff) with real transcripts, the crisis keywords, results, testing, limitations, deployment, references. Rebuild: `pip install reportlab arabic-reshaper python-bidi matplotlib pillow python-pptx` then `python docs/report/source/build_report.py` (names, doctor and logos: `docs/report/source/team.json`, `logos/`) and `python docs/report/source/build_slides.py` for the slides.

---

## 10. What is still open (honest list)

* **Specialist approval.** All training messages, crisis examples, keywords, replies and articles are team drafts. The brief requires the unit to write or approve them (crisis examples only by specialists).
* **A fresh crisis test set from the specialists** for final acceptance (the current one was used for diagnosis).
* **Real unit contacts and the staff password** (placeholders now).
* **English coverage is thinner** than Arabic (about one third of the data); some English service questions fall back to the menu.
* The generated 200k set has limited real diversity; real, specialist-reviewed messages would help more than more templates.
* Awareness links (WHO, NHS) were not verified from the build server; check them before submitting.
* Not tested on physical phones, with a screen reader, or with real students. The `.exe` and the `.bat` launcher are untested on Windows.
* Team names, logos and the doctor's name are placeholders in the report and slides (`docs/report/source/team.json`, `docs/report/source/logos/`).
* The 6-person "v2" ideas (dialogue during a crisis, agent, severity levels) are future work and out of scope: the brief says the chat stops in a crisis.

*Disclaimer: this is a student project. It is not a medical device and does not replace the unit's specialists.*


## Security hardening

The app sends security headers on every response (CSP, X-Frame-Options DENY, nosniff, no-referrer, Permissions-Policy; HSTS when `COOKIE_SECURE=1`), marks `/staff*` as no-store, and locks staff login for 15 minutes after 5 wrong passwords (HTTP 429). `python tools/security_check.py` runs 29 black-box checks (access control, information disclosure, headers, CSRF, brute force, injection, path traversal) and writes `reports/security_assessment.json`. `pytest` runs 15 tests. Before real use, set `SECRET_KEY`, `STAFF_PASSWORD_HASH` and `COOKIE_SECURE=1`.
