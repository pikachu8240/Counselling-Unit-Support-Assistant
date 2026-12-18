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
        text(s, 0.65, SH - 0.45, 8, 0.3, "Counselling Unit Support Assistant · " + TEAM.get("presenter", ""), size=10, color=GREY)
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


from pptx.util import Emu
def table(slide, x, y, w, colw, rows, size=12, rowh=0.42, head=TEAL, first_bold=False):
    start_block(slide)
    gf = slide.shapes.add_table(len(rows), len(colw), Inches(x), Inches(y), Inches(w), Inches(rowh * len(rows))); reg(slide, gf)
    tb = gf.table
    tot = sum(colw)
    for j, cw in enumerate(colw): tb.columns[j].width = Inches(w * cw / tot)
    for i, r in enumerate(rows):
        tb.rows[i].height = Inches(rowh)
        for j, v in enumerate(r):
            c = tb.cell(i, j); c.text = ""; tf = c.text_frame; tf.word_wrap = True
            run = tf.paragraphs[0].add_run(); run.text = str(v); f = run.font; f.size = Pt(size); f.name = FONT
            c.margin_left = c.margin_right = Inches(0.08); c.margin_top = c.margin_bottom = Inches(0.03)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid()
            if i == 0: c.fill.fore_color.rgb = head; f.color.rgb = WHITE; f.bold = True
            else:
                c.fill.fore_color.rgb = WHITE if i % 2 else CREAM; f.color.rgb = DARK; f.bold = bool(first_bold and j == 0)
    return gf

def divider(num, title, sub, notes=""):
    s = prs.slides.add_slide(BLANK); _n[0] += 1; BLOCKS[s.slide_id] = [[]]; CUR[0] = None
    bg(s, TEAL)
    s.notes_slide.notes_text_frame.text = notes
    start_block(s); text(s, 0.9, 2.2, 3.2, 1.8, num, size=96, bold=True, color=WHITE)
    start_block(s); text(s, 0.9, 4.0, 11.5, 0.9, title, size=44, bold=True, color=WHITE)
    start_block(s); text(s, 0.9, 5.0, 11.0, 0.9, sub, size=20, color=LT)
    text(s, SW - 1.2, SH - 0.45, 0.7, 0.3, str(_n[0]), size=10, color=LT, align=PP_ALIGN.RIGHT)
    return s

def video_slide(title, section, mp4, poster, notes, portrait=False):
    s = new_slide(title, section, notes)
    path = os.path.join(REPO, "docs", "demo", mp4)
    if os.path.exists(path):
        if portrait: s.shapes.add_movie(path, Inches(5.0), Inches(1.3), Inches(3.2), Inches(5.7), poster_frame_image=P("figures", poster), mime_type="video/mp4")
        else: s.shapes.add_movie(path, Inches(1.6), Inches(1.4), Inches(10.1), Inches(5.68), poster_frame_image=P("figures", poster), mime_type="video/mp4")
    return s

# ===================================================================== 1 TITLE
s = new_slide(notes="(30 s) Introduce the team and the project in one sentence: a 24/7 assistant for the counselling unit that books sessions without asking for a name and recognises when a student may be in danger.")
rect(s, 0, 0, SW, 2.0, WHITE)
for i, (lab, fn) in enumerate([("UNIVERSITY LOGO", "university.png"), ("FACULTY LOGO", "faculty.png"), ("DEPARTMENT LOGO", "department.png")]):
    logo_slot(s, 1.2 + i * 4.0, 0.3, 2.6, 1.4, lab, fn)
rect(s, 0, 2.0, SW, 0.06, TEAL)
text(s, 0.8, 2.2, 11.7, 0.4, "TECHNICAL PRESENTATION  ·  ARTIFICIAL INTELLIGENCE LAB  ·  PROJECT 2", size=14, bold=True, color=GREY, align=PP_ALIGN.CENTER)
text(s, 0.8, 2.6, 11.7, 1.2, "Counselling Unit Support Assistant", size=50, bold=True, color=TEAL, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.8, 3.75, 11.7, 0.5, "A bilingual chatbot with two-layer crisis detection for university students", size=20, color=DARK, align=PP_ALIGN.CENTER)
names = [m["name"] or "Student name ____________" for m in TEAM["students"]]
text(s, 1.6, 4.55, 5.4, 1.6, ["PREPARED BY"] + names[:3], size=14, color=DARK, spacing=2)
text(s, 7.0, 4.55, 5.4, 1.6, [" "] + names[3:], size=14, color=DARK, spacing=2)
text(s, 1.2, 6.45, 11, 0.4, "Supervised by: " + (TEAM["doctor"] or "Dr. ______________________________") + "    ·    " + TEAM["department"] + ", " + TEAM["faculty"] + ", " + TEAM["university"] + "    ·    " + TEAM["date"],
     size=12, bold=True, color=TEAL)

# ===================================================================== 2 ABSTRACT
s = new_slide("Abstract", "Overview", "(40 s) Read the idea in your own words: front door, two-layer safety, no personal data.")
rect(s, 0.7, 1.5, 11.9, 4.9, WHITE, LINE, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.04)
text(s, 1.05, 1.7, 11.2, 4.6, [
 "University students often hesitate to approach the counselling unit. We built a bilingual (Arabic / English) web assistant that explains the unit's services, books sessions without asking for a name, shows awareness articles, and gives staff a password-protected dashboard with anonymous statistics only.",
 "Every message passes a two-layer crisis check first: specialist keywords OR a TF-IDF + Logistic Regression model. If either fires, the chat locks and shows the hotline 16328 and the unit's contacts; the assistant never generates advice.",
 "Result: 100% crisis recall on a separate 36-message test set, 80.8% accuracy (macro-F1 0.80) on 73 real held-out messages, trained on 200,073 generated rows. All wording and data remain drafts pending specialist approval."], size=17, spacing=12)

# ===================================================================== 3 AGENDA
s = new_slide("Today", "Agenda", "(20 s) Eleven short parts; the demo videos are part 7.")
ag = [("1 · The idea", "The problem, the solution, what it does"), ("2 · How it works", "Student, staff and crisis workflows"), ("3 · Data and AI models", "200k data, five models, two-layer crisis check"),
      ("4 · The application", "Architecture, privacy, technology"), ("5 · Website functions", "Every function and who may use it"), ("6 · Organization", "Areas, phases, who presents what"),
      ("7 · Demo videos", "Site tour and the student booking, 1080p"), ("8 · Deployment", "Run locally, Windows program, hosts"), ("9 · Security", "29 checks, what was found and fixed"),
      ("10 · The journey", "Six versions, problems solved"), ("11 · What comes next", "Limits, specialist review, future work")]
for i, (h, b) in enumerate(ag):
    col, row = i // 4, i % 4
    x = 0.7 + col * 4.1; y = 1.5 + row * 1.35
    card(s, x, y, 3.9, 1.2, h, b, TEAL if i != 6 else RED, tsize=17, bsize=12)

# ===================================================================== SECTION 1
divider("01", "The idea", "The problem, the name, what the site does", "(10 s)")
s = new_slide("Why students do not reach the counselling unit", "The problem",
              "(45 s) Four barriers. Stress that the system is a front door, not a therapist. Safety is the central risk: missing a crisis is far worse than a false alarm.")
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

s = new_slide("Our solution: a 24/7 front door for the unit", "The product", "(45 s) Four capabilities, Arabic/English, light/dark, mobile.")
caps = [("Explains services", "Approved answers about hours, place, cost and confidentiality", TEAL), ("Books a session", "Day, time, contact method. No name is ever requested", TEAL),
        ("Awareness articles", "18 bilingual articles on stress, sleep, studying, relationships", TEAL), ("Safety first", "Every message is checked for crisis; chat locks and shows 16328 and unit contacts", RED)]
for i, (h, b, c) in enumerate(caps):
    card(s, 0.7 + (i % 2) * 3.55, 1.6 + (i // 2) * 2.35, 3.35, 2.15, h, b, c, bsize=14)
pic(s, SHOT("home_en.jpg"), 8.2, 1.5, w=4.5)
text(s, 0.7, 6.4, 7.0, 0.5, "Bilingual (Arabic RTL / English)  ·  Light & dark  ·  Mobile friendly", size=14, bold=True, color=GREY)

s = new_slide("Everything the site does", "The product", "(30 s) One slide with all functions; details are in part 5.")
tiles = [("Chat", "menu buttons + free text, AR / EN"), ("Booking", "calendar, time, contact per method"), ("Crisis screen", "locks the chat, hotline 16328"), ("Articles", "18 bilingual, with sources"),
         ("Privacy", "no names, no chat text stored"), ("Staff dashboard", "bookings + anonymous counts"), ("AI test bench", "see how both layers decide"), ("Evaluation", "metrics, confusion matrix, PASS/FAIL"),
         ("Themes", "light / dark, Sage design"), ("Mobile", "compact banner, full-width chat"), ("Accessibility", "skip link, aria-live, keyboard"), ("Excel", "bookings.xlsx on the unit's PC")]
for i, (h, b) in enumerate(tiles):
    card(s, 0.6 + (i % 4) * 3.1, 1.5 + (i // 4) * 1.75, 2.95, 1.55, h, b, RED if i == 2 else TEAL, tsize=16, bsize=12)

# ===================================================================== SECTION 2
divider("02", "How it works", "The student, staff and crisis workflows", "(10 s)")
s = new_slide("Workflow 1: the student", "Workflows", "(60 s) Walk the eight steps. Emphasise: no sign-up, no name, the crisis check runs on every message, and nothing from the chat is kept.")
pic(s, FIG("workflow_student.png"), 0.7, 1.4, w=8.0, border=False)
bullets(s, 9.0, 1.5, 3.9, [("Enter:", "no sign-up, no name."), ("Chat:", "menu or free text."), ("Check:", "crisis first, every message."), ("Book:", "calendar, time, contact."), ("Leave:", "booking ID only.")], size=14, gap=8)
s = new_slide("Workflow 2: the staff member", "Workflows", "(45 s) Login with CSRF and lock-out, dashboard, status updates, AI test bench, evaluation page, logout. Staff never see names or chat text because they are never stored.")
pic(s, FIG("workflow_staff.png"), 0.7, 1.5, w=8.6, border=False)
bullets(s, 9.5, 1.6, 3.4, [("Login:", "password hash, 5-try lock."), ("Dashboard:", "counts and bookings."), ("Test bench:", "explains each decision."), ("Evaluation:", "metrics and gate.")], size=14, gap=9)
s = new_slide("Workflow 3: the crisis path", "Workflows", "(60 s) The key design decision: normalise, two layers, OR. While a crisis is open the normal conversation cannot run. Only the student can unlock the chat.")
pic(s, FIG("workflow_crisis.png"), 0.7, 1.5, w=8.4, border=False)
bullets(s, 9.3, 1.6, 3.6, [("Layer 1:", "specialist keywords."), ("Layer 2:", "P(crisis) ≥ 0.0538."), ("Either is enough.", ""), ("Chat locks;", "hotline 16328 first."), ("Only a count", "is stored.")], size=14, gap=9)
s = new_slide("Student workflow, step by step", "Workflows", "(45 s) Six screens in order.")
shots = [("1 Home", "home_en.jpg"), ("2 Chat", "chat_conv.jpg"), ("3 Calendar", "chat_booking_calendar.jpg"), ("4 Contact box", "chat_booking_filled.jpg"), ("5 Booking ID", "chat_booked.jpg"), ("6 Crisis", "crisis_en.jpg")]
for i, (h, fn) in enumerate(shots):
    x = 0.55 + (i % 3) * 4.2; y = 1.45 + (i // 3) * 2.8
    pic(s, SHOT(fn), x, y, h=2.45)
    text(s, x, y + 2.47, 3.9, 0.3, h, size=12, bold=True, color=TEAL)
s = new_slide("Staff workflow, step by step", "Workflows", "(30 s) Login, dashboard, test bench, evaluation.")
shots = [("1 Login", "staff_login.jpg"), ("2 Dashboard", "staff_dash.jpg"), ("3 AI test bench", "staff_try.jpg"), ("4 Evaluation", "staff_eval.jpg")]
for i, (h, fn) in enumerate(shots):
    x = 0.55 + i * 3.1
    pic(s, SHOT(fn), x, 1.5, w=2.9) if i != 0 else pic(s, SHOT(fn), x, 1.5, w=2.9)
    text(s, x, 6.1, 2.9, 0.3, h, size=12, bold=True, color=TEAL)

# ===================================================================== SECTION 3
divider("03", "Data and AI models", "200k training rows, five models, two-layer crisis check", "(10 s)")
s = new_slide("Data: 200,073 training rows, 5 balanced classes", "Data", "(45 s) Be honest: 366 hand-written seeds; the 200k rows are generated by a slot grammar and variants; 73 real messages are held out and never trained on; the unit's specialists must still approve the data.")
pic(s, FIG("class_dist.png"), 0.7, 1.5, w=6.0, border=False)
text(s, 0.7, 4.7, 6.0, 0.3, "Chart: the 366 hand-written seeds (before expansion)", size=11, color=GREY, italic=True)
table(s, 7.0, 1.6, 5.7, [2.6, 1.2, 2.4], [["Part", "Rows", "How"], ["Slot grammar", "150,000", "templates + word lists"], ["Seed variants", "50,000", "typos, hamza, Franco, emoji"], ["Real held-out", "73", "evaluation only"], ["Crisis test set", "36", "never trained on"], ["Trick tests", "24", "indirect wording"], ["False-alarm set", "40", "scary words, harmless"]], size=12, rowh=0.5)
text(s, 7.0, 5.3, 5.7, 1.0, "Honest note: generated data has limited real diversity. Training accuracy 99.6% vs 80.8% on unseen messages, so 80.8% is the figure to quote.", size=13, color=RED, bold=True)
s = new_slide("Every model and algorithm in the system", "Models", "(45 s) One table of what each component uses.")
table(s, 0.7, 1.5, 11.9, [2.6, 9.3], [["Component", "Method"], ["Text cleaning", "Python re: lower-case, Arabic diacritics/tatweel removed, alef/ya/ta-marbuta unified, Arabic digits, repeated letters collapsed"],
      ["Features", "TF-IDF: words (1-2 grams) + characters (char_wb 2-5 grams): dialect spelling and typos still match"], ["Intent classifier", "Logistic Regression (C = 10), 5 classes; compared with 4 other models"],
      ["Layer 1 (crisis)", "135 specialist keywords + regular expressions, typo- and prefix-tolerant"], ["Layer 2 (crisis)", "P(crisis) ≥ 0.0538 and at least 2 words; threshold from held-out probabilities with margin 0.5"],
      ["Low confidence", "Best probability < 0.40: show the menu instead of guessing"], ["Over-fitting guard", "73 real messages removed before generation; test sets excluded by text"]], size=13, rowh=0.62, first_bold=True)
s = new_slide("The model: TF-IDF + Logistic Regression", "Models", "(60 s) Words AND character n-grams so dialect and typos are tolerated. Logistic Regression gives calibrated probabilities that the threshold needs.")
steps = [("Clean text", "normalise Arabic / English"), ("TF-IDF", "words 1-2 + characters 2-5"), ("Classifier", "Logistic Regression"), ("5 probabilities", "booking · services · stress · crisis · other")]
for i, (h, b) in enumerate(steps):
    x = 0.7 + i * 3.1
    start_block(s)
    rect(s, x, 1.55, 2.75, 1.35, TEAL if i == 2 else WHITE, LINE, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.1)
    text(s, x, 1.65, 2.75, 0.5, h, size=17, bold=True, color=WHITE if i == 2 else TEAL, align=PP_ALIGN.CENTER)
    text(s, x + 0.1, 2.2, 2.55, 0.6, b, size=12, color=WHITE if i == 2 else GREY, align=PP_ALIGN.CENTER)
    if i < 3: text(s, x + 2.72, 1.9, 0.4, 0.5, "›", size=30, bold=True, color=GREY, align=PP_ALIGN.CENTER)
pic(s, FIG("models.png"), 0.7, 3.2, w=5.9, border=False)
bullets(s, 7.0, 3.35, 5.8, [("Why character n-grams?", "dialect spelling and typos still match."), ("Why a classifier, not a chatbot model?", "replies must be predictable and reviewed; the model only chooses among approved replies."), ("Baseline (v3):", "5-fold CV, Naive Bayes 0.733 vs Logistic Regression 0.803 macro-F1.")], size=15, gap=9)
s = new_slide("Five models compared on the 200k set", "Models", "(45 s) Same data, same 73 held-out messages. Logistic Regression: strong accuracy, usable probabilities, 100% crisis recall. Random Forest is slightly more accurate but 33% false alarms.")
pic(s, FIG("v4_model_comparison.png"), 0.7, 1.5, w=7.4, border=False)
table(s, 8.3, 1.6, 4.6, [2.4, 1, 1.2, 1.3], [["Model", "Acc.", "False alarms", "Crisis test"], ["Naive Bayes", "0.767", "8.6%", "94%"], ["Log. Regression", "0.808", "13.8%", "100%"], ["Linear SVM", "0.795", "13.8%", "97%"], ["SGD", "0.781", "n/a", "n/a"], ["Random Forest", "0.822", "32.8%", "100%"]], size=11, rowh=0.45)
text(s, 8.3, 4.5, 4.6, 1.6, "Chosen: Logistic Regression. Rejected: Random Forest (a third of ordinary messages flagged) and SGD (probabilities saturate, no usable threshold).", size=13, color=DARK)
s = new_slide("Two-layer crisis detection", "Safety", "(60 s) Layer 1: specialist keywords with typo tolerance. Layer 2: the model catches indirect wording. Either one is enough. Neither alone reaches 100%.")
card(s, 0.7, 1.55, 3.7, 1.9, "Layer 1: keywords", "135 specialist-owned phrases (Arabic + English), typo-tolerant. Transparent and exact.", AMB, bsize=14)
card(s, 0.7, 3.6, 3.7, 1.9, "Layer 2: model", "P(crisis) ≥ 0.0538 flags the message even with no keyword. Generalises to new wording.", TEAL, bsize=14)
start_block(s); rect(s, 0.7, 5.65, 3.7, 0.9, RED, None, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.12)
text(s, 0.7, 5.65, 3.7, 0.9, "Keyword OR model  →  crisis", size=17, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
pic(s, FIG("layers.png"), 4.8, 1.5, w=4.1, border=False); pic(s, FIG("threshold.png"), 8.9, 1.5, w=4.1, border=False)
text(s, 8.9, 3.85, 4.1, 0.3, "(right: baseline v3 sweep)", size=10, color=GREY, italic=True)
text(s, 4.8, 4.3, 8.2, 2.3, ["Keywords catch 61%, the model 86%, together 100% of the 36-message crisis test set (caught by both 17, model only 14, keyword only 5).", "Threshold: half of the smaller of (a) the lowest P(crisis) the keywords miss and (b) the 10th percentile, capped at 0.35. Messages of one word are left to the keyword layer."], size=14, spacing=8)
s = new_slide("The sensitive words", "Safety", "(45 s) The list is owned by the specialists. Groups, counts and examples. Matching is typo- and prefix-tolerant. 11 entries were added after the larger model missed two test messages, so the test set is no longer clean for those phrases.")
table(s, 0.7, 1.5, 11.9, [4.6, 1.0, 6.3], [["Group", "Entries", "Examples (shortened)"], ["Suicide / wish to die (Arabic)", "27", "نفسي أموت · عايز أنتحر · مش عايز أعيش"], ["Self-harm", "8", "أذي نفسي · أجرح نفسي"], ["Danger / abuse / emergency", "9", "بيضربني · في خطر · طوارئ"],
      ["English phrases", "26", "kill myself · don't want to live · end it all"], ["Conditional talk about death", "4", "if I died · لو مت (regular expressions)"], ["Farewell / final-message wording", "38", "goodbye note · سامحوني · this is the last message"],
      ["Urgent calls for help", "12", "حد يلحقني · save me"], ["Added after the large model", "11", "الحياة مش مستاهلة · مش هبقى موجود"]], size=12, rowh=0.52)
text(s, 0.7, 6.3, 11.9, 0.6, "Total 135 active entries. All are drafts until the unit's specialists approve them.", size=14, bold=True, color=RED)
s = new_slide("Results", "Evaluation", "(60 s) Lead with crisis recall 100% on the 36-message test and 24/24 trick tests. Caveat: those sets also guided fixes. Accuracy 80.8% on 73 real held-out messages; training rows are generated.")
stat(s, 0.7, 1.5, 2.9, 1.7, "100%", "crisis recall, 36-message test set", RED); stat(s, 3.75, 1.5, 2.9, 1.7, "24 / 24", "indirect (trick) messages caught", RED)
stat(s, 0.7, 3.35, 2.9, 1.7, "80.8%", "accuracy on 73 real held-out messages", TEAL); stat(s, 3.75, 3.35, 2.9, 1.7, "0.802", "macro-F1 on held-out messages", TEAL)
stat(s, 0.7, 5.2, 2.9, 1.5, "13.8%", "false alarms on ordinary messages", AMB); stat(s, 3.75, 5.2, 2.9, 1.5, "15 / 15", "automated tests pass", TEAL)
pic(s, FIG("confusion.png"), 7.0, 1.45, h=4.0, border=False)
text(s, 7.0, 5.5, 5.8, 1.3, ["Errors lean toward “crisis” on purpose.", "Crisis test set: no misses (100%)."], size=13, color=GREY, spacing=4)
s = new_slide("Per-class results and the effect of more data", "Evaluation", "(45 s) Per-class precision/recall/F1, and the baseline against the large-set model on the same unseen messages.")
pic(s, FIG("perclass.png"), 0.7, 1.5, w=6.2, border=False); pic(s, FIG("v4_baseline_vs_large.png"), 7.1, 1.5, w=5.7, border=False)
text(s, 0.7, 5.3, 12.0, 1.3, ["Stress has the lowest recall (0.69); crisis precision is 0.86 on the held-out set.", "More rows of the same wording did not help (a first attempt fell to about 67%); more varied wording did (75.3% → 80.8%)."], size=14, spacing=6)

# ===================================================================== SECTION 4
divider("04", "The application", "Architecture, privacy, technology", "(10 s)")
s = new_slide("System architecture", "Design", "(45 s) Flask renders pages and exposes a small JSON API. The model is loaded once. Red boxes are the safety layers. Only one Excel file is stored, with no names or chat text.")
pic(s, FIG("architecture.png"), 0.7, 1.45, w=8.3, border=False)
card(s, 9.3, 1.5, 3.4, 1.6, "Stack", "Python · Flask · scikit-learn · pandas / openpyxl · HTML, CSS, JS", TEAL, bsize=14)
card(s, 9.3, 3.25, 3.4, 1.6, "Tested", "15 pytest tests + 29 security checks + ML evaluation gate", TEAL, bsize=14)
card(s, 9.3, 5.0, 3.4, 1.55, "Storage", "One Excel file: bookings, counts, visits, feedback", AMB, bsize=14)
s = new_slide("Every message goes through the crisis check first", "How it works", "(45 s) Normalise, crisis check, only then intent. While a crisis is open the normal conversation cannot run.")
pic(s, FIG("flow.png"), 2.1, 1.45, w=9.1)
bullets(s, 0.9, 5.15, 11.5, [("Normalise:", "unify Arabic letters, strip diacritics and repeated letters."), ("Crisis screen:", "chat locks until the student says they are safe; hotline 16328, unit phone, ambulance 123."), ("Low confidence:", "the assistant shows the menu instead of guessing.")], size=15, gap=6)
s = new_slide("Privacy by design: what is stored", "Privacy", "(60 s) Privacy is enforced in code: log_to_excel refuses any field outside the schema; a test checks the Excel file contains no chat text.")
card(s, 0.7, 1.5, 3.9, 2.3, "We keep", "Booking ID, day, time, contact method and contact · daily counts per intent · page visits · yes/no feedback", TEAL, bsize=14)
card(s, 0.7, 3.95, 3.9, 2.3, "We never keep", "Names · chat text · IP address · any link between a chat and a booking", RED, bsize=14)
table(s, 4.9, 1.6, 7.9, [1.5, 6.4], [["Sheet", "Columns"], ["Bookings", "booking_id, created_at, preferred_day, preferred_time, contact_method, contact, status"], ["Stats", "date, intent, count (totals only)"], ["Visits", "page, date"], ["Feedback", "date, helpful (yes / no button, no free text)"]], size=13, rowh=0.6)
text(s, 4.9, 4.9, 7.9, 1.3, "bookings.xlsx is created at run time next to the application, so it stays on the unit's own computer. The file name follows the brief (Project 2); the general rules mention logs.xlsx.", size=13, color=GREY)
s = new_slide("Technology stack and why each tool", "Design", "(40 s)")
table(s, 0.7, 1.5, 11.9, [2.2, 3.4, 6.3], [["Layer", "Tool", "Why"], ["Language", "Python 3.12", "One language for the web, the data pipeline and the model"], ["Web", "Flask + Jinja2", "Small and explicit; easy to host through WSGI"], ["Machine learning", "scikit-learn, joblib", "Small explainable models that train in seconds and run on a CPU"],
      ["Data and Excel", "pandas, openpyxl", "Read and write the bookings workbook"], ["Front end", "HTML, CSS tokens, vanilla JS", "No framework to install; RTL, light/dark, mobile"], ["Quality", "pytest, Playwright", "15 tests + browser screenshots for the documents"], ["Hosting", "GitHub; Python host / unit PC", "Code history; the app needs a Python server"]], size=13, rowh=0.58, first_bold=True)

# ===================================================================== SECTION 5
divider("05", "Website functions", "Every function and who may use it", "(10 s)")
s = new_slide("Student functions", "Functions", "(45 s)")
table(s, 0.7, 1.45, 11.9, [2.6, 9.3], [["Function", "How it works"], ["Language and theme", "Arabic/English in the session, light/dark in the browser; both survive page changes"], ["Chat", "Quick buttons or free text; crisis check, intent model, approved reply; menu below 40% confidence"],
      ["Booking", "Calendar (working days, 45 days ahead), time, method; contact box validated in the browser and on the server; booking ID returned"], ["Articles", "18 bilingual articles, 4 categories, reading links (drafts)"], ["Crisis screen", "Chat locks; hotline 16328 largest; “I’m safe” unlocks"], ["Feedback", "Thumbs up/down stores only yes or no"]], size=13, rowh=0.62, first_bold=True)
s = new_slide("Staff functions and automatic functions", "Functions", "(45 s)")
table(s, 0.7, 1.45, 6.0, [1.8, 4.2], [["Staff function", "How it works"], ["Login", "hash, CSRF, 5-try lock"], ["Dashboard", "KPIs, bookings, charts"], ["Booking status", "new / confirmed / done / cancelled"], ["AI test bench", "cleaned text, hits, probabilities"], ["Evaluation", "metrics, gate, 5 models"]], size=12, rowh=0.62, first_bold=True)
table(s, 7.0, 1.45, 5.8, [1.9, 3.9], [["Automatic", "When"], ["Crisis check", "every chat message"], ["CSRF check", "every POST"], ["Schema guard", "inside log_to_excel()"], ["Security headers", "every response"], ["Login lock-out", "5 wrong passwords / 15 min"]], size=12, rowh=0.62, first_bold=True)
text(s, 0.7, 5.5, 12.0, 1.0, "Roles: the student uses the public pages; the staff member signs in; the unit's specialists own the data, keywords and replies offline; developers write the code but do not approve crisis wording.", size=14, color=GREY)

# ===================================================================== SECTION 6
divider("06", "Organization", "Areas of work, phases, who presents what", "(10 s)")
s = new_slide("Areas of work and phases", "Organization", "(45 s)")
table(s, 0.7, 1.5, 6.1, [2.2, 3.9], [["Area", "Responsibility"], ["Lead / architecture", "idea, back end, integration"], ["Data and crisis wording", "seeds, keywords, test sets"], ["Machine learning", "training, comparison, threshold"], ["Front end", "Sage design, booking, a11y"], ["Testing and security", "15 tests, 29 checks"], ["Documents", "report, slides, videos"]], size=12, rowh=0.55, first_bold=True)
table(s, 7.1, 1.5, 5.7, [2.4, 1.0, 2.3], [["Phase", "Dates", "Output"], ["1 First system", "15 Nov", "app, gate, Excel"], ["2 Transparency", "16 Nov", "test bench, docs"], ["3 Interface", "2 Dec", "UI v3, articles"], ["4 Scale + design", "12-13 Dec", "200k, Sage, calendar"], ["5 Delivery", "16 Dec", "security, report, slides"]], size=12, rowh=0.55)
text(s, 0.7, 5.6, 12, 0.9, "Working rules: every change is tested before it is committed; numbers in the report must match the retrained model; data and wording stay drafts until the unit approves them.", size=14, color=GREY)
s = new_slide("Who presents what (proposed)", "Organization", "(20 s) Edit the names in team.json if the split changes.")
parts = [("Idea, problem, solution", "1.5 min"), ("Workflows and demo videos", "2 min"), ("Data and the five models", "1.5 min"), ("Two-layer crisis detection and results", "2 min"), ("Application, privacy, security", "1.5 min"), ("Limitations, next steps, questions", "1.5 min")]
table(s, 1.2, 1.6, 10.9, [5.4, 1.4, 4.1], [["Part", "Time", "Presenter"]] + [[parts[i][0], parts[i][1], names[i]] for i in range(6)], size=15, rowh=0.7)

ROLES = [
 ("Idea owner, architecture, message-model training", ["The idea: a private 24/7 front door that books a session without a name and never improvises in a crisis.", "Drew the architecture first (browser, Flask, crisis check, intent model, approved replies, Excel, staff area); every later change was checked against it.", "Trained six model versions: 366 seed messages, then a 200,073-row set (150k grammar + 50k variants + 73 real held-out).", "Compared 5 models; kept Logistic Regression: accuracy 80.8%, crisis recall 100%, false alarms 13.8% (Random Forest 32.8%).", "Chose the crisis threshold 0.0538 from hold-out probabilities; wrote the deployment guide and Windows build."]),
 ("Data and crisis wording", ["Wrote and cleaned 366 seed messages in Egyptian Arabic and English, with slang and typing mistakes.", "Built the three test sets the model never trains on: 36 crisis, 24 indirect 'trick' messages, and a false-alarm set.", "Kept the 135-entry sensitive-word list; added 11 words after two misses.", "Sensitive words stay a draft until the unit's specialist approves them."]),
 ("Front end and user experience", ["Built the Sage design: green theme, light/dark, right-to-left Arabic, mobile layout.", "Chat page, booking form with month calendar, contact field per method, red emergency banner, articles page.", "Tested every page in both languages on desktop and phone widths; produced the screenshots."]),
 ("Testing and security", ["Wrote 15 automated tests and the 29-check security test.", "The test found two real gaps (no security headers, no lock-out); both fixed: 29 / 29 pass.", "Ran the manual trick tests and kept the log."]),
 ("Back end, bookings and privacy", ["Flask routes, sessions, CSRF, and the single Excel writer log_to_excel() with a schema guard.", "bookings.xlsx: Bookings, Stats, Visits, Feedback; no name, chat text, IP or e-mail is stored.", "Wrote the privacy statement shown on the site."]),
 ("Documentation, presentation and videos", ["Report, README, data card, model card and deployment guide, rebuilt from one script so numbers agree.", "This presentation and the two 1080p demo videos."]),
]
for i, (role, pts) in enumerate(ROLES):
    s = new_slide(names[i], "Organization", "(20 s) " + role)
    card(s, 0.7, 1.45, 11.9, 0.9, role, "", TEAL, tsize=22)
    bullets(s, 0.9, 2.6, 11.5, pts, size=17, gap=10, h=4.2)
s = new_slide("How the deployment works, step by step", "Deployment", "(60 s) Not published yet: a public pilot needs the unit's approval.")
table(s, 0.7, 1.45, 11.9, [2.2, 9.7], [["Step", "What happens"], ["1 Source", "GitHub repository is the single source; every host pulls from it"], ["2 Server", "Flask runs through wsgi.py (PythonAnywhere: clone, virtualenv, pip install, Web tab to wsgi.py)"], ["3 Settings", "SECRET_KEY, STAFF_PASSWORD_HASH, COOKIE_SECURE=1; real contacts in config.py"], ["4 Model", "models/intent_model.joblib is in the repository; no training on the server"], ["5 Bookings", "bookings.xlsx is created next to the app; persists on PythonAnywhere / a unit PC, wiped on Render/HF free tiers"], ["6 Check", "HTTPS, security_check.py, then crisis banner, a booking and staff login"]], size=14, rowh=0.7, first_bold=True)
s = new_slide("Improving the deployment into a real website", "Deployment", "(45 s)")
bullets(s, 0.9, 1.5, 11.6, ["Real domain + HTTPS, nginx and gunicorn instead of the Flask development server.", "Database (SQLite / PostgreSQL) with an Excel export instead of one Excel file.", "E-mail / WhatsApp notification to the unit and reminders to the student.", "One staff account per counsellor with roles and an audit log.", "Interface polish: specialist-reviewed articles, voice input, installable phone app, accessibility review.", "Monitoring: uptime, error log without personal data, monthly review of low-confidence messages."], size=17, gap=11, h=5)
s = new_slide("Confusion matrices: the five models", "Results", "(45 s) Rows are true classes, columns predicted. 73 real held-out messages.")
pic(s, os.path.join(REPO, "reports", "confusions", "all_models.png"), 1.6, 1.3, h=5.7, border=False)
s = new_slide("Confusion matrix of the chosen model", "Results", "(30 s)")
pic(s, os.path.join(REPO, "reports", "confusions", "LogisticRegression.png"), 0.8, 1.4, h=5.4, border=False)
pic(s, FIG("confusion.png"), 7.0, 1.4, h=5.4, border=False)
for fn, ttl in [("home_en.jpg", "Home page"), ("chat_conv.jpg", "Chat"), ("chat_booking_calendar.jpg", "Booking calendar"), ("chat_booked.jpg", "Booking confirmation"), ("crisis_en.jpg", "Crisis screen"), ("awareness_en.jpg", "Awareness articles"), ("staff_dash.jpg", "Staff dashboard"), ("staff_try.jpg", "AI test bench"), ("staff_eval.jpg", "Evaluation page")]:
    s = new_slide("Screenshot: " + ttl, "Website", "(15 s)")
    pic(s, SHOT(fn), 4.2, 1.25, h=5.7)

# ===================================================================== SECTION 7
divider("07", "Demo videos", "Part 1: tour of the whole site. Part 2: a student books a session", "(10 s)")
video_slide("Demo video, part 1: the whole site (2 min)", "Demo", "Demo_Site_Tour_1080p.mp4", "poster_tour.jpg", "(2 min) Play the video: home, chat, booking with calendar and validation, crisis screen, articles, staff login, dashboard, AI test bench, evaluation.")
video_slide("Demo video, part 2: a student books a session (1.5 min)", "Demo", "Demo_Student_Journey_1080p.mp4", "poster_journey.jpg", "(1.5 min) Student enters, switches language, asks questions, books with the calendar, phone validation, booking ID, leaves.")
video_slide("Demo video, part 3: Arabic interface and the crisis screen (40 s)", "Demo", "Demo_Arabic_and_Crisis_1080p.mp4", "poster_arabic.jpg", "(40 s) Right-to-left Arabic; a danger message stops the chat before any reply.")
video_slide("Demo video, part 4: the staff area (75 s)", "Demo", "Demo_Staff_Area_1080p.mp4", "poster_staff.jpg", "(75 s) Login, dashboard, AI test bench with both crisis layers, evaluation page, logout.")
video_slide("Demo video, part 5: booking from a phone (47 s)", "Demo", "Demo_Phone_Booking_1080x1920.mp4", "poster_phone.jpg", "(47 s) The same site on a phone: chat and booking with calendar.", portrait=True)

# ===================================================================== SECTION 8
divider("08", "Deployment", "From the laptop to the unit's computer", "(10 s)")
s = new_slide("Running and deploying the site", "Deployment", "(60 s) GitHub Pages cannot run Flask. Local run with one command; a Windows program through GitHub Actions; hosting only with the unit's approval.")
table(s, 0.7, 1.5, 6.3, [2.4, 3.9], [["Option", "Notes"], ["python START_HERE.py", "installs what is missing, opens localhost:5000"], ["RUN_WINDOWS.bat / .sh", "double-click launchers"], ["Windows .exe", "GitHub Actions on a Windows runner (not yet run on Windows)"], ["PythonAnywhere", "recommended host; keeps the Excel file; HTTPS"], ["Unit PC / server", "best match: the file stays on the unit's computer"]], size=12, rowh=0.7, first_bold=True)
table(s, 7.3, 1.5, 5.5, [2.2, 3.3], [["Setting", "How"], ["Staff password", "STAFF_PASSWORD_HASH"], ["Session secret", "SECRET_KEY"], ["HTTPS cookie", "COOKIE_SECURE=1"], ["Unit contacts", "config.py"]], size=12, rowh=0.6, first_bold=True)
text(s, 7.3, 4.8, 5.5, 1.6, "Rebuild every number:  python ml/train_large.py --save · python ml/evaluate.py · python tools/compare_models.py · python tools/security_check.py · python -m pytest -q", size=12, color=GREY)

# ===================================================================== SECTION 9
divider("09", "Security", "A black-box check: what held, what was fixed", "(10 s)")
s = new_slide("Security check: 29 of 29 passed", "Security", "(60 s) A local black-box test with the Flask test client (tools/security_check.py). Not a penetration test of a public server: the site is not deployed.")
table(s, 0.7, 1.5, 7.2, [2.6, 1.2, 3.4], [["Area", "Passed", "Example"], ["Access control", "5 / 5", "/staff without login → login page"], ["Information disclosure", "12 / 12", "/app.py, /.git/config → 404"], ["Security headers", "5 / 5", "CSP, X-Frame-Options, nosniff"], ["CSRF", "3 / 3", "POST without token → 400"], ["Brute force", "1 / 1", "6th wrong password → 429"], ["Injection / traversal", "3 / 3", "script not reflected"]], size=12, rowh=0.58, first_bold=True)
card(s, 8.2, 1.5, 4.6, 2.2, "Found and fixed", "First run: no hardening headers and no limit on wrong staff passwords. Both fixed and covered by pytest.", AMB, bsize=13)
card(s, 8.2, 3.9, 4.6, 2.6, "Before a real deployment", "Change the default password and secret key · HTTPS + COOKIE_SECURE · rate-limit the API · ask IT for an external test.", RED, bsize=13)

# ===================================================================== SECTION 10
divider("10", "The journey", "Six versions and the problems solved", "(10 s)")
s = new_slide("Version history", "Journey", "(45 s)")
pic(s, FIG("evolution.png"), 0.7, 1.4, w=11.9, border=False)
table(s, 0.7, 4.7, 11.9, [1.0, 1.4, 9.5], [["", "Date", "What changed"], ["v1-v2", "15-16 Nov", "Flask app, crisis gate, Excel; AI test bench"], ["v3-v4", "2-12 Dec", "UI v3 + articles; 200k training set, over-fitting guard"], ["v5-v6", "12-13 Dec", "Sage design; calendar booking, 5-model comparison, short-reply fix"]], size=12, rowh=0.42)
s = new_slide("Problems we met and how we solved them", "Journey", "(60 s) Be open: the crisis test set was used for diagnosis, so 100% is a development result.")
table(s, 0.7, 1.45, 11.9, [5.6, 6.3], [["Problem", "Solution"], ["Round 1: crisis recall 97%, five trick messages missed", "New keywords, “if I died” rule, 35 hyperbole examples, better threshold rule"], ["More variants of the seeds made the model worse (~67%)", "Slot grammar for really varied wording"], ["“no” and “I have no time” triggered the crisis screen", "Hard negatives + model layer needs 2 or more words"],
      ["Two crisis-test messages missed after retraining", "11 keywords added; test set no longer clean (stated)"], ["No headers / no brute-force limit", "Security headers + 5-try lock-out"], ["Contact box stayed after reset; language lost after login", "CSS [hidden] rule; ui_lang kept across session.clear()"]], size=12, rowh=0.7)

# ===================================================================== SECTION 11
divider("11", "What comes next", "Limits, specialist review, future work", "(10 s)")
s = new_slide("Limits we state clearly", "Next", "(45 s)")
bullets(s, 0.9, 1.6, 11.6, ["All data, keywords, replies and articles are team drafts: the unit's specialists must approve them (crisis examples only by specialists).",
      "100% crisis results are development results: the test sets also guided fixes. A fresh specialist-written set is the real acceptance test.",
      "Training rows are generated (200k); only 73 real held-out messages; real diversity is limited.", "English coverage is thinner than Arabic; some ambiguous phrases (“I can't take this traffic anymore”) still raise a false alarm.",
      "Contacts and staff password are placeholders; the .exe is untested on Windows; reading links (WHO, NHS) were not verified.", "Not tested on real phones, screen readers or students."], size=16, gap=10, h=5)
s = new_slide("Next steps", "Next", "(45 s) Specialist review first; severity levels and dialogue only with approval, because the brief stops the chat in a crisis.")
steps = [("1", "Specialist review", "Approve data, keywords, replies, articles; write a fresh crisis test set"), ("2", "Real details", "Unit contacts, strong staff password, HTTPS"), ("3", "Improve model", "600+ real messages, Franco-Arabic, near-miss examples, Arabic pre-trained encoder"), ("4", "Pilot", "PythonAnywhere or the unit's own PC, with the unit's approval")]
for i, (n, h, b) in enumerate(steps):
    x = 0.7 + i * 3.1
    start_block(s)
    rect(s, x, 1.6, 2.85, 3.4, WHITE, LINE, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    rect(s, x + 1.05, 1.8, 0.75, 0.75, TEAL, None, MSO_SHAPE.OVAL)
    text(s, x + 1.05, 1.8, 0.75, 0.75, n, size=24, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + 0.1, 2.7, 2.65, 0.5, h, size=17, bold=True, align=PP_ALIGN.CENTER)
    text(s, x + 0.2, 3.25, 2.45, 1.6, b, size=13, color=GREY, align=PP_ALIGN.CENTER)
rect(s, 0.7, 5.4, 11.9, 1.0, LT, None, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.12)
text(s, 1.0, 5.4, 11.3, 1.0, "Future (needs approval): severity levels with scripted support steps, staff alerts, cancellation by booking ID, Telegram / WhatsApp channel.", size=15, color=DARK, anchor=MSO_ANCHOR.MIDDLE)
s = new_slide(notes="Close: summarise in one sentence and invite questions.")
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
