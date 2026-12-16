#!/usr/bin/env python3
"""Builds Presentation.pptx (python build_slides.py).  Names / doctor come from team.json,
logos from logos/*.png (dashed placeholders are drawn until they exist). Needs: pip install python-pptx pillow"""
import json, os
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
def P(*a):   # figures/screenshots live in docs/, crisis keywords in data/ of the repo
    if a and a[0].split("/")[0] in ("figures", "screenshots"): return os.path.join(REPO, "docs", *a)
    if a and a[0].split("/")[0] == "data": return os.path.join(REPO, *a)
    return os.path.join(HERE, *a)
TEAM = json.load(open(P("team.json"), encoding="utf-8"))

TEAL = RGBColor(0x11, 0x70, 0x5F); DARK = RGBColor(0x2B, 0x21, 0x18); CREAM = RGBColor(0xFA, 0xF6, 0xEE)
RED = RGBColor(0xB3, 0x26, 0x1E); AMB = RGBColor(0xD9, 0x8E, 0x04); GREY = RGBColor(0x6B, 0x72, 0x80)
LT = RGBColor(0xE3, 0xF1, 0xEE); WHITE = RGBColor(0xFF, 0xFF, 0xFF); PINK = RGBColor(0xFB, 0xE9, 0xE7); LINE = RGBColor(0xD8, 0xD2, 0xC4)
FONT = "Calibri"

prs = Presentation(); prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SW, SH = 13.333, 7.5

def bg(slide, color=CREAM):
    f = slide.background.fill; f.solid(); f.fore_color.rgb = color

BLOCKS = {}; CUR = [None]
def blk():
    CUR[0] = []
def reg(slide, shp):
    if CUR[0] is not None and slide.slide_id in BLOCKS and BLOCKS[slide.slide_id][-1] is CUR[0]:
        CUR[0].append(shp.shape_id)
    return shp
def rect(slide, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE, lw=1.0, radius=None):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h)); reg(slide, s)
    if fill is None: s.fill.background()
    else: s.fill.solid(); s.fill.fore_color.rgb = fill
    if line is None: s.line.fill.background()
    else: s.line.color.rgb = line; s.line.width = Pt(lw)
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE: s.adjustments[0] = radius
    s.shadow.inherit = False
    return s

def text(slide, x, y, w, h, t, size=18, bold=False, color=DARK, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, italic=False, spacing=None):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); reg(slide, tb); tf = tb.text_frame
    tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.04); tf.margin_top = tf.margin_bottom = Inches(0.02)
    lines = t if isinstance(t, list) else [t]
    for i, ln in enumerate(lines):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        if spacing: para.space_after = Pt(spacing)
        runs = ln if isinstance(ln, list) else [(ln, bold, color)]
        for r in runs:
            txt, b, c = (r + (None, None))[:3] if isinstance(r, tuple) else (r, bold, color)
            run = para.add_run(); run.text = txt; f = run.font
            f.size = Pt(size); f.bold = bool(b if b is not None else bold); f.color.rgb = c or color; f.name = FONT; f.italic = italic
    return tb

def bullets(slide, x, y, w, items, size=18, gap=8, color=DARK, h=4.5):
    start_block(slide)
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); reg(slide, tb); tf = tb.text_frame; tf.word_wrap = True
    for i, it in enumerate(items):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); para.space_after = Pt(gap)
        head, rest = it if isinstance(it, tuple) else (None, it)
        r0 = para.add_run(); r0.text = "• "; r0.font.size = Pt(size); r0.font.color.rgb = TEAL; r0.font.bold = True; r0.font.name = FONT
        if head:
            r1 = para.add_run(); r1.text = head + " "; r1.font.bold = True; r1.font.size = Pt(size); r1.font.color.rgb = color; r1.font.name = FONT
        r2 = para.add_run(); r2.text = rest; r2.font.size = Pt(size); r2.font.color.rgb = color; r2.font.name = FONT
    return tb

def pic(slide, path, x, y, w=None, h=None, border=True):
    iw, ih = Image.open(path).size
    if w and h:
        r = min(w / iw, h / ih); w, h = iw * r, ih * r
    elif w: h = w * ih / iw
    else: w = h * iw / ih
    start_block(slide)
    p = slide.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h)); reg(slide, p)
    if border: p.line.color.rgb = LINE; p.line.width = Pt(1)
    return p, w, h

def start_block(slide):
    if slide.slide_id in BLOCKS and _n[0] > 0:
        b = []; BLOCKS[slide.slide_id].append(b); CUR[0] = b
_n = [0]
def new_slide(title=None, section=None, notes=""):
    s = prs.slides.add_slide(BLANK); bg(s); _n[0] += 1; BLOCKS[s.slide_id] = [[]]; CUR[0] = None
    if title:
        rect(s, 0, 0, 0.22, SH, TEAL)
        text(s, 0.65, 0.38, 11.6, 0.9, title, size=32, bold=True, color=TEAL, anchor=MSO_ANCHOR.MIDDLE)
        if section: text(s, 0.67, 0.2, 6, 0.3, section.upper(), size=11, bold=True, color=GREY)
        text(s, 0.65, SH - 0.45, 8, 0.3, "Counselling Unit Support Assistant · AI Lab Project 2", size=10, color=GREY)
        text(s, SW - 1.2, SH - 0.45, 0.7, 0.3, str(_n[0]), size=10, color=GREY, align=PP_ALIGN.RIGHT)
    s.notes_slide.notes_text_frame.text = notes
    return s

def card(slide, x, y, w, h, title, body, accent=TEAL, fill=WHITE, tsize=17, bsize=14):
    start_block(slide)
    rect(slide, x, y, w, h, fill, LINE, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    rect(slide, x, y + 0.12, 0.07, h - 0.24, accent)
    text(slide, x + 0.22, y + 0.1, w - 0.35, 0.45, title, size=tsize, bold=True, color=accent)
    text(slide, x + 0.22, y + 0.55, w - 0.35, h - 0.6, body, size=bsize, color=DARK)

def stat(slide, x, y, w, h, big, small, color=TEAL):
    start_block(slide)
    rect(slide, x, y, w, h, WHITE, LINE, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
    text(slide, x, y + 0.12, w, h * 0.55, big, size=38, bold=True, color=color, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(slide, x + 0.1, y + h * 0.58, w - 0.2, h * 0.4, small, size=12, color=GREY, align=PP_ALIGN.CENTER)

def logo_slot(slide, x, y, w, h, label, fn):
    path = P("logos", fn)
    if os.path.exists(path):
        pic(slide, path, x, y, w, h, border=False)
    else:
        r = rect(slide, x, y, w, h, None, GREY, MSO_SHAPE.ROUNDED_RECTANGLE, lw=1.25, radius=0.08)
        r.line.dash_style = 4
        text(slide, x, y + h / 2 - 0.3, w, 0.35, label, size=12, bold=True, color=GREY, align=PP_ALIGN.CENTER)
        text(slide, x, y + h / 2 + 0.02, w, 0.3, "(logos/%s)" % fn, size=9, color=GREY, align=PP_ALIGN.CENTER)

FIG = lambda n: P("figures", n); SHOT = lambda n: P("screenshots", n)

# ===================================================================== 1 TITLE
s = new_slide(notes="(30 s) Introduce the team and the project. One sentence: a 24/7 assistant for the counselling unit that books sessions without asking for a name and recognises when a student may be in danger.")
rect(s, 0, 0, SW, 2.0, WHITE)
for i, (lab, fn) in enumerate([("UNIVERSITY LOGO", "university.png"), ("FACULTY LOGO", "faculty.png"), ("DEPARTMENT LOGO", "department.png")]):
    logo_slot(s, 1.2 + i * 4.0, 0.3, 2.6, 1.4, lab, fn)
rect(s, 0, 2.0, SW, 0.06, TEAL)
text(s, 0.8, 2.3, 11.7, 0.4, "TECHNICAL PRESENTATION  ·  ARTIFICIAL INTELLIGENCE LAB  ·  PROJECT 2", size=14, bold=True, color=GREY, align=PP_ALIGN.CENTER)
text(s, 0.8, 2.75, 11.7, 1.3, "Counselling Unit Support Assistant", size=50, bold=True, color=TEAL, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.8, 4.0, 11.7, 0.6, "A bilingual chatbot with two-layer crisis detection for university students", size=22, color=DARK, align=PP_ALIGN.CENTER)
names = [m["name"] or "Student name ____________" for m in TEAM["students"]]
text(s, 1.2, 5.0, 5.6, 1.6, ["PREPARED BY"] + names[:3], size=13, color=DARK, spacing=2)
text(s, 6.9, 5.0, 5.4, 1.6, [" "] + names[3:], size=13, color=DARK, spacing=2)
text(s, 1.2, 6.65, 11, 0.4, "Supervised by: " + (TEAM["doctor"] or "Dr. ______________________________") + "    ·    " + TEAM["university"] + "    ·    " + TEAM["date"],
     size=13, bold=True, color=TEAL)


# ===================================================================== ABSTRACT
s = new_slide("Abstract", "Overview", "(40 s) Read the idea in your own words: front door, two-layer safety, no personal data.")
rect(s, 0.7, 1.5, 11.9, 4.9, WHITE, LINE, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.04)
text(s, 1.05, 1.7, 11.2, 4.6, [
 "University students often hesitate to approach the counselling unit. We built a bilingual (Arabic / English) web assistant that explains the unit's services, books sessions without asking for a name, shows awareness articles, and gives staff a password-protected dashboard with anonymous statistics only.",
 "Every message passes a two-layer crisis check first: specialist keywords OR a TF-IDF + Logistic Regression model. If either fires, the chat locks and shows the hotline 16328 and the unit's contacts; the assistant never generates advice.",
 "Result: 100% crisis recall on a separate 36-message test set, 80.8% accuracy (macro-F1 0.80) on 73 real held-out messages, trained on 200,073 generated rows. All wording and data remain drafts pending specialist approval."], size=17, spacing=12)

# ===================================================================== 2 PROBLEM
s = new_slide("Why students do not reach the counselling unit", "The problem",
              "(45 s) Four barriers. Stress that the system is a front door, not a therapist. Safety is the central risk: some messages signal danger, and missing one is far worse than a false alarm.")
items = [("Do not know", "what the unit offers or how to book"), ("Embarrassed", "to phone or walk in and give a name"),
         ("Closed", "outside working hours; the need often comes at night"), ("Some messages are urgent", "and must reach a real person immediately")]
for i, (h, b) in enumerate(items):
    x = 0.7 + i * 3.1
    start_block(s)
    rect(s, x, 1.7, 2.85, 2.6, WHITE, LINE, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    text(s, x, 1.85, 2.85, 0.8, str(i + 1), size=40, bold=True, color=RED if i == 3 else TEAL, align=PP_ALIGN.CENTER)
    text(s, x + 0.15, 2.7, 2.55, 0.5, h, size=17, bold=True, align=PP_ALIGN.CENTER, color=RED if i == 3 else DARK)
    text(s, x + 0.15, 3.2, 2.55, 1.0, b, size=13, color=GREY, align=PP_ALIGN.CENTER)
rect(s, 0.7, 4.8, 11.9, 1.6, LT, None, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
text(s, 1.0, 4.95, 11.3, 0.5, "Design rule that shapes everything", size=16, bold=True, color=TEAL)
text(s, 1.0, 5.45, 11.3, 0.9, "A missed crisis costs far more than a false alarm.  The assistant is always a program, never gives advice, and only shows replies reviewed in advance by specialists.", size=17)

# ===================================================================== 3 SOLUTION
s = new_slide("Our solution: a 24/7 front door for the unit", "The product",
              "(45 s) Walk through the four capabilities. Mention Arabic/English, light/dark, mobile. Then go to the demo screenshots.")
caps = [("Explains services", "Approved answers about hours, place, cost and confidentiality", TEAL),
        ("Books a session", "Day, time, contact method. No name is ever requested", TEAL),
        ("Awareness articles", "18 bilingual articles on stress, sleep, studying, relationships", TEAL),
        ("Safety first", "Every message is checked for crisis; chat locks and shows 16328 and unit contacts", RED)]
for i, (h, b, c) in enumerate(caps):
    card(s, 0.7 + (i % 2) * 3.55, 1.6 + (i // 2) * 2.35, 3.35, 2.15, h, b, c, bsize=14)
pic(s, SHOT("home_en.jpg"), 8.2, 1.5, w=4.5)
text(s, 0.7, 6.4, 7.0, 0.5, "Bilingual (Arabic RTL / English)  ·  Light & dark  ·  Mobile friendly", size=14, bold=True, color=GREY)

# ===================================================================== 4 DEMO CHAT
s = new_slide("The student experience", "Demo",
              "(45 s) Live demo if possible: ask a question, then book. Point out the red banner on every page and the privacy note on the booking form.")
pic(s, SHOT("chat_conv.jpg"), 0.6, 1.6, h=4.4)
pic(s, SHOT("chat_booking_filled.jpg"), 5.35, 1.6, h=4.4)
bullets(s, 10.2, 1.7, 2.9, [("Menu + free text:", "students choose or just type."), ("Booking in the chat:", "day, time, contact only."),
                            ("Booking ID", "returned; no account needed."), ("Approved replies", "with a helpfulness rating.")], size=14, gap=10)

# ===================================================================== 5 ARCHITECTURE
s = new_slide("System architecture", "Design", "(45 s) Flask server renders pages and exposes a small JSON API. The model is loaded once in memory. Red boxes are the safety layers. The only storage is one Excel file with no names or chat text.")
pic(s, FIG("architecture.png"), 0.7, 1.45, w=8.3)
card(s, 9.3, 1.5, 3.4, 1.6, "Stack", "Python · Flask · scikit-learn · pandas / openpyxl · HTML, CSS, JS", TEAL, bsize=14)
card(s, 9.3, 3.25, 3.4, 1.6, "Tested", "13 automated tests (pytest) + ML evaluation gate", TEAL, bsize=14)
card(s, 9.3, 5.0, 3.4, 1.55, "Storage", "One Excel file: bookings, counts, visits, feedback", AMB, bsize=14)

# ===================================================================== 6 FLOW
s = new_slide("Every message goes through the crisis check first", "How it works",
              "(45 s) This is the key design decision. Normalise, crisis check, only then intent. While a crisis is open the normal conversation cannot run.")
pic(s, FIG("flow.png"), 2.1, 1.45, w=9.1)
bullets(s, 0.9, 5.15, 11.5, [("Normalise:", "unify Arabic letters, strip diacritics and repeated letters."),
                            ("Crisis screen:", "chat locks until the student says they are safe; hotline 16328, unit phone, ambulance 123."),
                            ("Low confidence:", "the assistant shows the menu instead of guessing.")], size=15, gap=6)

# ===================================================================== 7 DATA
s = new_slide("Data: 200,073 training rows, 5 balanced classes", "Methodology",
              "(45 s) Be honest: the messages are team drafts marked PENDING_UNIT_REVIEW; the unit's specialists must approve them. No real student messages were used. Test sets are never trained on.")
pic(s, FIG("class_dist.png"), 0.7, 1.5, w=6.6, border=False)
text(s, 0.7, 4.95, 6.6, 0.3, "Chart: the 366 hand-written seed messages (before expansion to 200k)", size=11, color=GREY, italic=True)
card(s, 7.7, 1.5, 5.0, 1.45, "Crisis test set: 36", "Never trained on. Pass / fail gate: recall must be 100%.", RED, bsize=14)
card(s, 7.7, 3.1, 5.0, 1.45, "Trick tests: 24", "Indirect wording, e.g. farewell phrases.", AMB, bsize=14)
card(s, 7.7, 4.7, 5.0, 1.45, "False-alarm set: 40", "Harmless messages with alarming words.", TEAL, bsize=14)
text(s, 0.7, 5.35, 6.6, 1.3, ["366 hand-written seeds + slot-grammar templates + variants = 200,073 rows (40,000 per class)", "73 real held-out messages never trained on · data is generated, pending specialist review"], size=14, color=GREY, spacing=4)

# ===================================================================== 8 MODEL
s = new_slide("The model: TF-IDF + Logistic Regression", "Methodology",
              "(60 s) Explain simply: words AND character n-grams so dialect and typos are tolerated. We compared Naive Bayes and Logistic Regression with 5-fold cross-validation and chose Logistic Regression for the better macro-F1.")
steps = [("Clean text", "normalise Arabic / English"), ("TF-IDF", "words 1-2 + characters 2-5"), ("Classifier", "Logistic Regression"), ("5 probabilities", "booking · services · stress · crisis · other")]
for i, (h, b) in enumerate(steps):
    x = 0.7 + i * 3.1
    start_block(s)
    rect(s, x, 1.55, 2.75, 1.35, TEAL if i == 2 else WHITE, LINE, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.1)
    text(s, x, 1.65, 2.75, 0.5, h, size=17, bold=True, color=WHITE if i == 2 else TEAL, align=PP_ALIGN.CENTER)
    text(s, x + 0.1, 2.2, 2.55, 0.6, b, size=12, color=WHITE if i == 2 else GREY, align=PP_ALIGN.CENTER)
    if i < 3: text(s, x + 2.72, 1.9, 0.4, 0.5, "›", size=30, bold=True, color=GREY, align=PP_ALIGN.CENTER)
pic(s, FIG("models.png"), 0.7, 3.2, w=5.9, border=False)
bullets(s, 7.0, 3.35, 5.8, [("Why character n-grams?", "dialect spelling and typos still match."),
                            ("Why Logistic Regression?", "5 models compared on the 200k set: best balance of accuracy (0.808), probabilities and crisis recall."),
                            ("Why a classifier, not a chatbot model?", "replies must be predictable and reviewed; the model only chooses among approved replies.")], size=15, gap=9)


# ===================================================================== MODEL COMPARISON
s = new_slide("Five models compared on the 200k set", "Methodology", "(45 s) We trained five classifiers on the same data and evaluated on the same 73 held-out real messages. Logistic Regression was chosen: strong accuracy, usable probabilities for the threshold, 100% crisis recall. Random Forest is slightly more accurate but raises false alarms to 33%.")
pic(s, FIG("v4_model_comparison.png"), 0.7, 1.5, w=7.4, border=False)
pic(s, FIG("v4_baseline_vs_large.png"), 8.3, 1.5, w=4.5, border=False)
bullets(s, 8.3, 4.6, 4.6, [("Chosen:", "Logistic Regression, acc 0.808, crisis test 100%."), ("Rejected:", "Random Forest (33% false alarms), SGD (saturated probabilities).")], size=13, gap=6, h=1.8)

# ===================================================================== 9 TWO LAYERS
s = new_slide("Two-layer crisis detection", "Safety",
              "(60 s) Layer 1: specialist keywords with typo tolerance. Layer 2: the model catches indirect wording. Either one is enough. The threshold is chosen from cross-validation so the model alone stays at least 90 percent sensitive.")
card(s, 0.7, 1.55, 3.7, 1.9, "Layer 1: keywords", "135 specialist-owned phrases (Arabic + English), typo-tolerant. Transparent and exact.", AMB, bsize=14)
card(s, 0.7, 3.6, 3.7, 1.9, "Layer 2: model", "P(crisis) ≥ 0.0538 flags the message even with no keyword. Generalises to new wording.", TEAL, bsize=14)
rect(s, 0.7, 5.65, 3.7, 0.9, RED, None, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.12)
text(s, 0.7, 5.65, 3.7, 0.9, "Keyword OR model  →  crisis", size=17, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
pic(s, FIG("layers.png"), 4.8, 1.5, w=4.1, border=False)
pic(s, FIG("threshold.png"), 8.9, 1.5, w=4.1, border=False)
text(s, 8.9, 3.85, 4.1, 0.3, "(left: final model on test set; right: baseline v3 sweep)", size=10, color=GREY, italic=True)
text(s, 4.8, 4.2, 8.2, 2.4, ["Neither layer is enough alone: keywords catch 61%, the model 86%, together 100% of the 36-message crisis test set.",
                              "Threshold rule: the more sensitive of (A) no crisis missed by the two layers and (B) the model alone catches at least 90%, with a safety margin, capped at 0.35."], size=14, color=DARK, spacing=8)

# ===================================================================== 10 RESULTS
s = new_slide("Results", "Evaluation",
              "(60 s) Lead with crisis recall 100 percent on the 36-message test set and 24 of 24 trick tests. Be honest about the caveat: those sets also guided fixes, so a fresh specialist-written set is the real acceptance test. Accuracy 80.8 percent on 73 real held-out messages; training rows are generated.")
stat(s, 0.7, 1.5, 2.9, 1.7, "100%", "crisis recall, 36-message test set", RED)
stat(s, 3.75, 1.5, 2.9, 1.7, "24 / 24", "indirect (trick) messages caught", RED)
stat(s, 0.7, 3.35, 2.9, 1.7, "80.8%", "accuracy on 73 real held-out messages", TEAL)
stat(s, 3.75, 3.35, 2.9, 1.7, "0.802", "macro-F1 on held-out messages", TEAL)
stat(s, 0.7, 5.2, 2.9, 1.5, "13.8%", "false alarms on ordinary messages", AMB)
stat(s, 3.75, 5.2, 2.9, 1.5, "13 / 13", "automated tests pass", TEAL)
pic(s, FIG("confusion.png"), 7.0, 1.45, h=4.0, border=False)
text(s, 7.0, 5.5, 5.8, 1.3, ["Errors lean toward “crisis” on purpose.", "Crisis test set: no misses (100%)."], size=13, color=GREY, spacing=4)


# ===================================================================== DEMO VIDEO
s = new_slide("Live demo (1080p video)", "Demo", "(2 min) Play the video: home, chat, booking with calendar and validation, crisis screen, awareness, staff dashboard, AI test bench, evaluation. Or run the site live with python START_HERE.py.")
if os.path.exists(os.path.join(REPO, "docs", "demo", "Demo_1080p.mp4")):
    mv = s.shapes.add_movie(os.path.join(REPO, "docs", "demo", "Demo_1080p.mp4"), Inches(1.6), Inches(1.4), Inches(10.1), Inches(5.68), poster_frame_image=P("figures", "video_poster.jpg"), mime_type="video/mp4")

# ===================================================================== 11 CRISIS SCREEN
s = new_slide("What a student sees in a crisis", "Safety",
              "(45 s) The chat locks. Large hotline number, unit phone and WhatsApp, ambulance, urgent booking. A button returns to the chat when the student says they are safe. No advice is generated.")
pic(s, SHOT("crisis_en.jpg"), 0.7, 1.4, h=5.3)
bullets(s, 6.3, 1.7, 6.4, [("Chat locks.", "Normal replies stop until the student says they are safe."), ("Hotline 16328", "is the largest element; then unit phone, WhatsApp and ambulance 123."),
                           ("Urgent booking", "is one click away."), ("Never generated.", "Wording is pre-written and reviewed by specialists."),
                           ("Aggregate only:", "staff see how often the screen appeared, never who or why.")], size=16, gap=11)

# ===================================================================== 12 PRIVACY + STAFF
s = new_slide("Privacy by design and the staff dashboard", "Privacy",
              "(60 s) Privacy is enforced in code: log_to_excel refuses any field outside the schema, and a test checks the Excel file contains no chat text. Staff see bookings and counts, and can inspect any decision on the AI test bench.")
card(s, 0.7, 1.5, 3.9, 2.3, "We keep", "Booking ID, day, time, contact method and contact · daily counts per intent · page visits · yes/no feedback", TEAL, bsize=14)
card(s, 0.7, 3.95, 3.9, 2.3, "We never keep", "Names · chat text · IP address · any link between a chat and a booking", RED, bsize=14)
pic(s, SHOT("staff_dash.jpg"), 4.85, 1.45, h=4.9)
pic(s, SHOT("staff_try.jpg"), 9.15, 1.45, w=3.75)
text(s, 9.15, 5.35, 3.75, 1.0, "AI test bench: shows keyword hits, class probabilities and which layer decided.", size=12, color=GREY)

# ===================================================================== 13 TESTING / LESSONS
s = new_slide("Testing, failures found, and honest limits", "Quality",
              "(60 s) Round 1 failed the gate at 97 percent and missed five trick messages; we logged each failure and fixed it. Main lesson: the threshold rule. State the limits clearly: drafts pending approval, small data, English coverage thinner, placeholders for contacts.")
card(s, 0.7, 1.5, 6.0, 2.45, "Failures we found and fixed", "Round 1: crisis recall 97% (FAIL), 5 trick messages missed, 30–40% false alarms. Fixes: new keywords, a rule for “if I died…”, 35 harmless-hyperbole examples, and a better threshold rule.", AMB, bsize=14)
card(s, 0.7, 4.1, 6.0, 2.4, "Test coverage", "13 pytest tests: banner on every page, crisis in both languages, booking validation, CSRF, privacy schema, staff login. Browser tests in AR / EN, light / dark, mobile.", TEAL, bsize=14)
card(s, 7.0, 1.5, 5.7, 5.0, "Limits (we state them clearly)", "", RED)
bullets(s, 7.25, 2.15, 5.3, ["Data and wording are team drafts, pending specialist approval.", "Training data is generated (200k), only 73 real held-out messages.", "100% results are development results: the test sets also guided fixes.",
                             "English coverage thinner than Arabic.", "Contacts and staff password are placeholders.", "A real pilot needs the unit’s approval."], size=14, gap=7, h=4.2)

# ===================================================================== 14 NEXT STEPS
s = new_slide("Next steps and deployment", "Future",
              "(45 s) Deployment: GitHub Pages cannot host Flask; PythonAnywhere is recommended; only after the unit approves. Future: specialist review, severity levels with supportive dialogue (needs approval), better models.")
steps = [("1", "Specialist review", "Approve data, keywords, replies, articles; write a fresh crisis test set"), ("2", "Real details", "Unit contacts, strong staff password, HTTPS"),
         ("3", "Improve model", "600+ messages, Franco-Arabic, near-miss examples, Arabic pre-trained encoder"), ("4", "Pilot", "PythonAnywhere or the unit’s own PC, with the unit’s approval")]
for i, (n, h, b) in enumerate(steps):
    x = 0.7 + i * 3.1
    start_block(s)
    rect(s, x, 1.6, 2.85, 3.4, WHITE, LINE, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    c = rect(s, x + 1.05, 1.8, 0.75, 0.75, TEAL, None, MSO_SHAPE.OVAL)
    text(s, x + 1.05, 1.8, 0.75, 0.75, n, size=24, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + 0.1, 2.7, 2.65, 0.5, h, size=17, bold=True, align=PP_ALIGN.CENTER)
    text(s, x + 0.2, 3.25, 2.45, 1.6, b, size=13, color=GREY, align=PP_ALIGN.CENTER)
rect(s, 0.7, 5.4, 11.9, 1.0, LT, None, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.12)
text(s, 1.0, 5.4, 11.3, 1.0, "GitHub Pages cannot run Flask (static files only). GitHub keeps the code; a Python host runs the app.", size=16, color=DARK, anchor=MSO_ANCHOR.MIDDLE)

# ===================================================================== 15 THANK YOU
s = new_slide(notes="Close: summarise in one sentence and invite questions. Keep 30 s for a live demo of the crisis screen if time allows.")
rect(s, 0, 0, SW, SH, TEAL)
text(s, 0.8, 2.1, 11.7, 1.2, "Thank you", size=60, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
text(s, 0.8, 3.4, 11.7, 0.8, "Questions?", size=30, color=WHITE, align=PP_ALIGN.CENTER)
text(s, 0.8, 4.7, 11.7, 0.5, "Counselling Unit Support Assistant  ·  github.com/pikachu8240/Counselling-Unit-Support-Assistant", size=14, color=LT, align=PP_ALIGN.CENTER)
text(s, 0.8, 5.2, 11.7, 0.5, "Not a therapist. A front door to real people.", size=16, bold=True, color=WHITE, align=PP_ALIGN.CENTER)


from lxml import etree
NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
def timing_xml(blocks):
    cid = [2]
    def nid(): cid[0] += 1; return cid[0]
    groups = ""
    for b in blocks:
        if not b: continue
        effs = ""
        for k, sp in enumerate(dict.fromkeys(b)):
            node = "clickEffect" if k == 0 else "withEffect"
            effs += ('<p:par><p:cTn id="%d" presetID="10" presetClass="entr" presetSubtype="0" fill="hold" nodeType="%s"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
                     '<p:set><p:cBhvr><p:cTn id="%d" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn><p:tgtEl><p:spTgt spid="%d"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>'
                     '<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="%d" dur="500"/><p:tgtEl><p:spTgt spid="%d"/></p:tgtEl></p:cBhvr></p:animEffect></p:childTnLst></p:cTn></p:par>') % (nid(), node, nid(), sp, nid(), sp)
        groups += ('<p:par><p:cTn id="%d" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst><p:par><p:cTn id="%d" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>%s</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>') % (nid(), nid(), effs)
    return ('<p:timing xmlns:p="%s"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>%s</p:childTnLst></p:cTn>'
            '<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>') % (NS, groups)
for sl in prs.slides:
    el = sl._element
    el.append(etree.fromstring('<p:transition xmlns:p="%s" spd="med"><p:fade/></p:transition>' % NS))
    bl = BLOCKS.get(sl.slide_id, [])
    if any(bl): el.append(etree.fromstring(timing_xml(bl)))

prs.save(os.path.join(REPO, "docs", "presentation", "Presentation.pptx")); print("wrote Presentation.pptx,", _n[0], "slides")
