# Application guide: how the website works

**What it is.** A Flask web application that runs on one computer (the unit's PC, a laptop, or a host). A student opens the site, chats, reads articles and books a counselling session without giving a name. A staff member signs in to see bookings and statistics.

## Run it
```
python START_HERE.py            # installs what is missing and opens http://127.0.0.1:5000
python app.py                   # same, manually (after pip install -r requirements.txt)
```
Staff area: `/staff/login`, user `staff`, password `change-me-now` (change it: set `STAFF_PASSWORD_HASH` and `SECRET_KEY`, and `COOKIE_SECURE=1` on HTTPS).

## What happens to one chat message
1. Browser sends it to `POST /api/chat` (CSRF token in the header).
2. `core/text_clean.py` normalises Arabic/English text.
3. **Crisis check first** (`core/crisis.py`): keyword layer (`data/crisis_keywords.txt`, 135 entries) OR model probability >= 0.0538 (messages of 2+ words). If it fires, the chat locks and the crisis screen is shown (16328, unit phone, ambulance 123, "Talk to a person").
4. Otherwise the intent model (`core/model.py`, `models/intent_model.joblib`) predicts booking / services / stress / other. Confidence below 40% shows the menu.
5. An approved reply is selected from `core/content.py` / `core/articles.py`. No text is ever generated.
6. Booking: `POST /api/book` validates day, time, method and contact (phone `01[0125]xxxxxxxx` or e-mail) again on the server, max 3 per session, writes one row to `bookings.xlsx` and returns a booking ID like `BK-261210-3998`.

## Pages
Home, Chat, Awareness (18 articles), Contact, Privacy, Staff login, Staff dashboard, AI test bench, Evaluation.

## Files that matter
| File | Role |
|---|---|
| `app.py` | routes, sessions, CSRF, security headers, staff login lock-out |
| `config.py` | unit contacts, working days, booking times, paths, staff login |
| `core/excel_db.py` | the only writer of `bookings.xlsx` (sheets Bookings, Stats, Visits, Feedback); no names or chat text |
| `templates/`, `static/` | pages, Sage design (light/dark, Arabic RTL), `chat.js` |
| `ml/train_large.py`, `evaluate.py`, `tools/` | train, evaluate, compare models, security check |
| `tests/test_app.py` | 15 automated tests (`python -m pytest -q`) |

## What is stored
Only booking ID, date, method, contact typed for the booking, status, and aggregate counts. Never names, chat text or IP addresses.

## Deployment
See `docs/DEPLOY.md` and Chapter 15 of the report. Not published yet: a public pilot needs the unit's approval. GitHub Pages cannot run Flask.

## Recording the site
`tools/record_demo/README.txt`.
