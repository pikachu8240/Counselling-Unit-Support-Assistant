#!/usr/bin/env python3
"""Builds Counselling_Unit_Support_Assistant_Report.pdf  (python build_report.py).

EDIT HERE (no coding needed):
  * team.json       -> student names / IDs, doctor name, department name
  * logos/          -> put university.png, faculty.png, department.png (any size, PNG/JPG)
  * screenshots/    -> replace any image (same file name) and rebuild
  * figures/        -> charts (re-generate with charts.py after retraining)
Then run:  pip install reportlab arabic-reshaper python-bidi   and   python build_report.py
"""
import json, os
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Flowable, Frame, Image, KeepTogether, PageBreak,
                                PageTemplate, Paragraph, Spacer, Table, TableStyle, NextPageTemplate, CondPageBreak)
from reportlab.platypus.tableofcontents import TableOfContents
import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image as PILImage

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
def P(*a):   # figures/screenshots live in docs/, crisis keywords in data/ of the repo
    if a and a[0].split("/")[0] in ("figures", "screenshots"): return os.path.join(REPO, "docs", *a)
    if a and a[0].split("/")[0] == "data": return os.path.join(REPO, *a)
    return os.path.join(HERE, *a)
OUT = os.path.join(REPO, "docs", "report", "Counselling_Unit_Support_Assistant_Report.pdf")
TEAM = json.load(open(P("team.json"), encoding="utf-8"))

# ---------------------------------------------------------------- fonts / colours
FD = "/usr/share/fonts/truetype/"
def reg(name, *cands):
    for c in cands:
        if os.path.exists(c):
            pdfmetrics.registerFont(TTFont(name, c)); return
    raise SystemExit("font missing for " + name)
reg("Body", FD + "liberation/LiberationSerif-Regular.ttf", "C:/Windows/Fonts/times.ttf")
reg("Body-B", FD + "liberation/LiberationSerif-Bold.ttf", "C:/Windows/Fonts/timesbd.ttf")
reg("Body-I", FD + "liberation/LiberationSerif-Italic.ttf", "C:/Windows/Fonts/timesi.ttf")
reg("Body-BI", FD + "liberation/LiberationSerif-BoldItalic.ttf", "C:/Windows/Fonts/timesbi.ttf")
reg("Mono", FD + "dejavu/DejaVuSansMono.ttf", "C:/Windows/Fonts/consola.ttf")
reg("Ar", FD + "dejavu/DejaVuSans.ttf", "C:/Windows/Fonts/arial.ttf")
pdfmetrics.registerFontFamily("Body", normal="Body", bold="Body-B", italic="Body-I", boldItalic="Body-BI")

TEAL = colors.HexColor("#11705F"); DARK = colors.HexColor("#2B2118"); RED = colors.HexColor("#B3261E")
LT = colors.HexColor("#E3F1EE"); CREAM = colors.HexColor("#FAF6EE"); GREY = colors.HexColor("#6B7280")
LINE = colors.HexColor("#D8D2C4")

ORIG_AR = {}
def ar(t):
    """Arabic text, shaped + reordered so it renders correctly in the PDF."""
    out = get_display(arabic_reshaper.reshape(t)); ORIG_AR[out] = t   # original kept for the Word export
    return '<font name="Ar">%s</font>' % out

S = {}
S["body"] = ParagraphStyle("body", fontName="Body", fontSize=12, leading=15.6, alignment=TA_JUSTIFY, textColor=DARK, spaceAfter=6)
S["bul"] = ParagraphStyle("bul", parent=S["body"], leftIndent=14, bulletIndent=3, spaceAfter=2.5, alignment=TA_LEFT)
S["h1"] = ParagraphStyle("h1", fontName="Body-B", fontSize=20, leading=24, textColor=TEAL, spaceBefore=4, spaceAfter=10, keepWithNext=1)
S["h2"] = ParagraphStyle("h2", fontName="Body-B", fontSize=14, leading=18, textColor=DARK, spaceBefore=10, spaceAfter=5, keepWithNext=1)
S["h3"] = ParagraphStyle("h3", fontName="Body-B", fontSize=10.5, leading=14, textColor=TEAL, spaceBefore=6, spaceAfter=3, keepWithNext=1)
S["cap"] = ParagraphStyle("cap", fontName="Body-I", fontSize=10, leading=12.5, textColor=GREY, alignment=TA_CENTER, spaceBefore=3, spaceAfter=10)
S["cell"] = ParagraphStyle("cell", fontName="Body", fontSize=10.5, leading=12.8, textColor=DARK)
S["cellb"] = ParagraphStyle("cellb", parent=S["cell"], fontName="Body-B")
S["cellh"] = ParagraphStyle("cellh", parent=S["cell"], fontName="Body-B", textColor=colors.white)
S["code"] = ParagraphStyle("code", fontName="Mono", fontSize=7.3, leading=9.2, textColor=DARK)
S["note"] = ParagraphStyle("note", parent=S["body"], fontSize=11, leading=14, alignment=TA_LEFT)
S["center"] = ParagraphStyle("center", parent=S["body"], alignment=TA_CENTER)
S["toc1"] = ParagraphStyle("toc1", fontName="Body-B", fontSize=12, leading=18, leftIndent=0, textColor=DARK)
S["toc2"] = ParagraphStyle("toc2", fontName="Body", fontSize=11, leading=14.5, leftIndent=16, textColor=GREY)
S["abs"] = ParagraphStyle("abs", parent=S["body"], fontSize=12, leading=15.6)
W = A4[0] - 4.4 * cm  # text width

# ---------------------------------------------------------------- helpers
class H(Paragraph):
    def __init__(self, text, style, level):
        super().__init__(text, S[style]); self.toc_level = level; self.toc_text = text

def h1(t): return H(t, "h1", 0)
def h2(t): return H(t, "h2", 1)
def h3(t): return Paragraph(t, S["h3"])
def p(t): return Paragraph(t, S["body"])
def bl(items): return [Paragraph(i, S["bul"], bulletText="•") for i in items]
def sp(h=6): return Spacer(1, h)

def img(path, width=W, maxh=None):
    w, h = PILImage.open(path).size
    r = h / w; width = min(width, W)
    if maxh and width * r > maxh: width = maxh / r
    return Image(path, width=width, height=width * r)

_fig = [0]; _tab = [0]
import subprocess, sys
LOF, LOT = [], []
_PG = {}
PAGES = json.load(open(P("pages.json"))) if os.environ.get("PASS2") and os.path.exists(P("pages.json")) else {}
class Mark(Flowable):
    """Zero-size marker: remembers on which page a figure/table was placed (for the lists of figures/tables)."""
    def __init__(self, key): super().__init__(); self.key = key; self.width = self.height = 0
    def wrap(self, *a): return 0, 0
    def draw(self): _PG[self.key] = self.canv.getPageNumber()
def fig(path, caption, width=W * 0.9, maxh=None):
    _fig[0] += 1; LOF.append((_fig[0], caption))
    return KeepTogether([Mark("f%d" % _fig[0]), img(path, width, maxh), Paragraph("<b>Figure %d.</b> %s" % (_fig[0], caption), S["cap"])])

def tab(rows, widths, head=True, zebra=True, caption=None, mono_cols=()):
    data = []
    for i, r in enumerate(rows):
        data.append([c if isinstance(c, Flowable) else Paragraph(str(c), S["cellh"] if (head and i == 0) else S["cell"]) for c in r])
    t = Table(data, colWidths=widths, repeatRows=1 if head else 0)
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE),
          ("TOPPADDING", (0, 0), (-1, -1), 3.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.6),
          ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5)]
    if head: st += [("BACKGROUND", (0, 0), (-1, 0), TEAL)]
    if zebra:
        for i in range(1 if head else 0, len(rows)):
            if i % 2 == 0: st.append(("BACKGROUND", (0, i), (-1, i), CREAM))
    t.setStyle(TableStyle(st))
    out = [t]
    if caption:
        _tab[0] += 1; LOT.append((_tab[0], caption))
        out = [Mark("t%d" % _tab[0]), Paragraph("<b>Table %d.</b> %s" % (_tab[0], caption), S["cap"]), t, sp(8)]
        return [KeepTogether(out)] if len(rows) < 14 else out
    return out

def code(text, caption=None):
    lines = text.strip("\n").split("\n")
    pre = Paragraph("<br/>".join(l.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace(" ", "&nbsp;") for l in lines), S["code"])
    t = Table([[pre]], colWidths=[W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F3F1EA")), ("BOX", (0, 0), (-1, -1), 0.5, LINE),
                           ("LINEBEFORE", (0, 0), (0, -1), 2.5, TEAL), ("LEFTPADDING", (0, 0), (-1, -1), 8),
                           ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    out = [t]
    if caption: out.append(Paragraph(caption, S["cap"]))
    else: out.append(sp(6))
    return KeepTogether(out)

def callout(text, color=TEAL, bg=LT):
    t = Table([[Paragraph(text, S["note"])]], colWidths=[W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg), ("LINEBEFORE", (0, 0), (0, -1), 3, color),
                           ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                           ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    return [t, sp(8)]

class LogoSlot(Flowable):
    """Shows logos/<file> if it exists, otherwise a dashed placeholder box."""
    def __init__(self, label, filename, w=4.6 * cm, h=3.0 * cm):
        super().__init__(); self.label, self.fn, self.w, self.h = label, filename, w, h; self.width, self.height = w, h
    def draw(self):
        c = self.canv; path = P("logos", self.fn)
        if os.path.exists(path):
            iw, ih = PILImage.open(path).size; r = min(self.w / iw, self.h / ih)
            c.drawImage(path, (self.w - iw * r) / 2, (self.h - ih * r) / 2, iw * r, ih * r, mask="auto")
        else:
            c.setDash(3, 3); c.setStrokeColor(GREY); c.setLineWidth(0.8); c.roundRect(0, 0, self.w, self.h, 6)
            c.setFillColor(GREY); c.setFont("Body-B", 8.5); c.drawCentredString(self.w / 2, self.h / 2 + 4, self.label)
            c.setFont("Body", 7); c.drawCentredString(self.w / 2, self.h / 2 - 7, "(put logos/%s)" % self.fn)

# ---------------------------------------------------------------- document
class Doc(BaseDocTemplate):
    def __init__(self, fn):
        super().__init__(fn, pagesize=A4, leftMargin=2.2 * cm, rightMargin=2.2 * cm, topMargin=2.2 * cm, bottomMargin=2.0 * cm,
                         title="Counselling Unit Support Assistant: Technical Report", author="AI Lab Project 2 team")
        fr = Frame(self.leftMargin, self.bottomMargin, W, A4[1] - 4.2 * cm, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate(id="cover", frames=[fr], onPage=lambda c, d: None),
                               PageTemplate(id="body", frames=[fr], onPage=self.deco)])
    def deco(self, c, d):
        c.saveState(); c.setStrokeColor(LINE); c.setLineWidth(0.5)
        c.line(2.2 * cm, A4[1] - 1.55 * cm, A4[0] - 2.2 * cm, A4[1] - 1.55 * cm)
        c.setFont("Body", 8); c.setFillColor(GREY)
        c.drawString(2.2 * cm, A4[1] - 1.3 * cm, "Counselling Unit Support Assistant · Technical Report")
        c.drawRightString(A4[0] - 2.2 * cm, A4[1] - 1.3 * cm, "Artificial Intelligence Lab · Project 2")
        c.line(2.2 * cm, 1.45 * cm, A4[0] - 2.2 * cm, 1.45 * cm)
        c.drawCentredString(A4[0] / 2, 0.95 * cm, "Page %d" % d.page)
        c.restoreState()
    def afterFlowable(self, f):
        if isinstance(f, H):
            key = "h%d" % id(f); self.canv.bookmarkPage(key)
            self.notify("TOCEntry", (f.toc_level, f.toc_text, self.page, key))


# ---- keyword helpers (read from data/crisis_keywords.txt)
def _read_kw():
    groups, cur = [], None
    for ln in open(P("data", "crisis_keywords.txt"), encoding="utf-8"):
        ln = ln.rstrip("\n")
        if ln.startswith("# ---"):
            cur = [ln.strip("# -").strip(), []]; groups.append(cur)
        elif ln.strip() and not ln.startswith("#") and cur is not None:
            cur[1].append(ln.strip())
    return groups
def kwtxt(e):
    return ('<font name="Mono">%s</font>' % e.replace("<", "&lt;")) if e.startswith("re:") else (ar(e) if any("\u0600" <= c <= "\u06ff" for c in e) else e)
KW = _read_kw()
def esc(s):  # DejaVu Mono has no Arabic glyphs: show non-ASCII characters as \uXXXX escapes in listings
    return "".join(c if ord(c) < 128 else "\\u%04x" % ord(c) for c in s)
SN = json.load(open(P("snippets.json"), encoding="utf-8"))
TR = json.load(open(P("transcripts.json"), encoding="utf-8"))
def trans(lang):
    rows = [["Student types", "Assistant replies (shortened)", "Decision"]]
    for m, typ, intent, txt, layer in TR[lang]:
        t = txt.replace("\n", " ")[:230] + ("…" if len(txt) > 230 else "")
        isar = lang == "ar"
        rows.append([ar(m) if isar else m, ar(t) if isar else t, "%s%s" % (intent, (" (layer: %s)" % layer) if layer else "")])
    return rows

story = []
# ================================================================= COVER
story.append(NextPageTemplate("cover"))
logos = Table([[LogoSlot("UNIVERSITY LOGO", "university.png"), LogoSlot("FACULTY LOGO", "faculty.png"), LogoSlot("DEPARTMENT LOGO", "department.png")]],
              colWidths=[W / 3] * 3)
logos.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
story += [logos, sp(10)]
story.append(Paragraph("%s<br/>%s<br/>%s" % (TEAM["university"], TEAM["faculty"], TEAM["department"]),
                       ParagraphStyle("c1", fontName="Body-B", fontSize=11.5, leading=16, alignment=TA_CENTER, textColor=DARK)))
story += [sp(34)]
band = Table([[Paragraph("TECHNICAL REPORT", ParagraphStyle("b", fontName="Body-B", fontSize=10, textColor=colors.white, alignment=TA_CENTER, leading=13))]],
             colWidths=[5 * cm]); band.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), TEAL), ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
story += [band, sp(14)]
story.append(Paragraph("Counselling Unit<br/>Support Assistant", ParagraphStyle("t", fontName="Body-B", fontSize=34, leading=39, alignment=TA_CENTER, textColor=TEAL)))
story += [sp(8), Paragraph("A bilingual (Arabic / English) chatbot with a two-layer crisis-detection system<br/>for a university counselling unit",
          ParagraphStyle("st", fontName="Body", fontSize=13, leading=18, alignment=TA_CENTER, textColor=DARK)), sp(12)]
story.append(Paragraph("<b>Course:</b> %s &nbsp;·&nbsp; <b>Project 2</b> (AI Lab)" % TEAM["course"], S["center"]))
story += [sp(24)]
names = [[Paragraph("<b>#</b>", S["cellh"]), Paragraph("<b>Student name</b>", S["cellh"])]]
for i, m in enumerate(TEAM["students"], 1):
    names.append([Paragraph(str(i), S["cell"]), Paragraph(m["name"] or "_" * 38, S["cell"])])
nt = Table(names, colWidths=[1 * cm, W - 1 * cm], rowHeights=[0.62 * cm] + [0.78 * cm] * len(TEAM["students"]))
nt.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), TEAL), ("LINEBELOW", (0, 1), (-1, -1), 0.4, LINE), ("VALIGN", (0, 0), (-1, -1), "BOTTOM")]))
story += [Paragraph("<b>Prepared by</b>", ParagraphStyle("pb", fontName="Body-B", fontSize=10.5, textColor=DARK, spaceAfter=4)), nt, sp(18)]
dr = Table([[Paragraph("<b>Supervised by</b>", S["cell"]), Paragraph(TEAM["doctor"] or "Dr.", S["cell"])]], colWidths=[3.2 * cm, W - 3.2 * cm])
dr.setStyle(TableStyle([("LINEBELOW", (1, 0), (1, 0), 0.6, DARK), ("VALIGN", (0, 0), (-1, -1), "BOTTOM")]))
story += [dr, sp(16), Paragraph(TEAM["date"], ParagraphStyle("dt", fontName="Body-B", fontSize=10.5, alignment=TA_CENTER, textColor=GREY)),
          NextPageTemplate("body"), PageBreak()]

# ================================================================= ABSTRACT + TOC
story.append(Paragraph("Abstract", S["h1"]))
story.append(Paragraph(
    "University students often hesitate to approach the counselling unit: they do not know what it offers, they are embarrassed to ask, "
    "and the unit is only open during working hours. This project builds the <b>Counselling Unit Support Assistant</b>, a web-based chatbot that "
    "acts as a 24/7 &ldquo;front door&rdquo; to the unit. It explains the unit&rsquo;s services, books a session <b>without asking for the student&rsquo;s name</b>, "
    "offers eighteen bilingual awareness articles, and gives the unit&rsquo;s staff a password-protected dashboard. "
    "The assistant is explicitly a program: it never diagnoses, never gives treatment advice and only shows replies that are written in advance and reviewed by specialists.", S["abs"]))
story.append(Paragraph(
    "The central technical contribution is a <b>two-layer crisis check</b> that runs on every message before anything else. Layer 1 is a keyword list owned by the unit&rsquo;s "
    "specialists (135 entries, with typo tolerance). Layer 2 is a machine-learning pipeline (TF-IDF on words and characters followed by Logistic Regression, selected after comparing five classifiers and trained on about 200,000 generated message variants) "
    "whose crisis threshold is chosen so that it stays sensitive on its own. A message is treated as a crisis when <i>either</i> layer fires; "
    "the chat then locks and shows the national hotline 16328 and the unit&rsquo;s contacts. Combined, the layers caught <b>100%</b> of a separate 36-message crisis test set "
    "(the keyword layer alone caught 61%, the model alone 86%) and all 24 indirectly worded &ldquo;trick&rdquo; messages. These are development results: both sets also guided fixes during testing, so a fresh specialist-written set is still needed as the final acceptance test. On 73 real hand-written messages that were held out <i>before</i> the large training set was built, the five-class intent model reaches "
    "80.8% accuracy (macro-F1 0.80), up from 75.3% for a model trained on the original messages only, with a 14% false-alarm rate on ordinary messages, which is a deliberate trade-off of safety over precision.", S["abs"]))
story.append(Paragraph(
    "Privacy is enforced in code: bookings, daily statistics, page visits and yes/no feedback are the only things stored, in a single Excel file; names and chat text are never written. "
    "The interface supports Arabic (RTL) and English, light and dark themes and mobile screens. This report documents the requirements, architecture, methodology, implementation, "
    "evaluation and limitations, and states clearly what remains before a real pilot: approval of all data and replies by the unit&rsquo;s specialists, the unit&rsquo;s real contact details, and a larger specialist-written dataset.", S["abs"]))
story.append(Paragraph("<b>Keywords:</b> chatbot, text classification, TF-IDF, Logistic Regression, crisis detection, Egyptian Arabic, privacy by design, Flask.", S["note"]))
story.append(PageBreak())
story.append(Paragraph("Table of Contents", S["h1"]))
toc = TableOfContents(); toc.levelStyles = [S["toc1"], S["toc2"]]
toc.dotsMinLevel = 0
story += [toc, PageBreak()]
story.append(Paragraph("List of Figures", S["h1"])); story.append("LOF_HERE"); story.append(PageBreak())
story.append(Paragraph("List of Tables", S["h1"])); story.append("LOT_HERE"); story.append(PageBreak())

# ================================================================= 1 INTRODUCTION
story += [h1("1. Introduction")]
story += [h2("1.1 Background and problem statement")]
story.append(p("University counselling units support students with study stress, adjustment problems and, sometimes, serious emotional difficulty. In practice many students never reach them. "
               "Typical reasons are not knowing what the unit does, the stigma of asking for help, the effort of phoning or visiting in person, and the unit being closed outside working hours. "
               "A conversational assistant that is always available, never asks who you are, and can answer the first practical questions (&ldquo;What do you offer?&rdquo;, &ldquo;When are you open?&rdquo;, &ldquo;How do I book?&rdquo;) "
               "can lower this first barrier."))
story.append(p("A chatbot in this setting carries a particular risk: some students will write messages that signal danger to themselves. The system must therefore recognise such messages "
               "<i>reliably</i>, must never respond to them with automatically generated advice, and must connect the student to real people immediately. Missing such a message is much worse than "
               "raising a false alarm, and this asymmetry shapes the whole design."))
story += [h2("1.2 Objectives")]
story += bl(["Provide a bilingual (Egyptian Arabic / English) assistant that explains the unit&rsquo;s services and books sessions without collecting names.",
             "Detect crisis wording with a two-layer check that is evaluated on a separate test set and must reach 100% recall.",
             "Classify the remaining messages into four intents (booking, services, stress, other) using a documented, evaluated machine-learning model.",
             "Store only what is strictly needed (bookings and anonymous counts) in an Excel file, and prove by test that no names or chat text are written.",
             "Give the unit&rsquo;s staff a protected page with bookings, statistics and a transparent view of how the AI makes decisions.",
             "Document data, model, privacy and limitations honestly, including what has not yet been approved by the unit."])
story += tab([["Requirement of the course brief", "How the system fulfils it", "Chapter"],
              ["Flask app: welcome, chat (menu + free text), booking form, awareness pages, staff login", "app.py, templates/, static/chat.js", "7, 8"],
              ["Red emergency banner on every page (phone, 16328, Talk to a person)", "templates/base.html", "8"],
              ["Intent model with 5 classes, Naive Bayes vs Logistic Regression", "TF-IDF + Logistic Regression chosen after comparing five models", "6, 11"],
              ["Two-layer crisis check, threshold set so no crisis is missed", "core/crisis.py (keywords) OR core/model.py (P(crisis) &ge; 0.0538)", "6, 9"],
              ["&ge;250 training messages, &ge;40 per class; separate crisis test set &ge;30", "366 seeds, 200,073 training rows; 36-message crisis test set", "6, 11"],
              ["Crisis recall 100%, accuracy, confusion matrix, false-alarm rate", "evaluate.py, staff evaluation page", "11"],
              ["Trick testing with every failure recorded and fixed", "24 trick messages, docs/trick_testing_log.md", "12, 13"],
              ["Excel file with Bookings, Stats and Visits; no names, no chat text", "bookings.xlsx written only by log_to_excel()", "6, 10"],
              ["Privacy statement, data card, flowchart, dashboard", "docs/, /privacy, /staff", "6, 9"],
              ["Presentation (10 minutes) and demo of crisis path and booking", "docs/presentation, docs/demo", "&mdash;"]],
             [6.2 * cm, W - 8.4 * cm, 2.2 * cm], caption="Requirements of the course brief and where they are implemented.")
story += [h2("1.3 Scope and constraints")]
story.append(p("The project is the &ldquo;very light version&rdquo; of the counselling assistant defined in the course brief. The brief fixes several rules that are followed throughout: "
               "the assistant is a program and says so; it shows only pre-approved text; on a crisis the conversation <b>stops</b> and shows real contacts; the data and crisis keywords belong to the unit&rsquo;s specialists; "
               "and any real deployment requires the unit&rsquo;s approval. Free-text generation by a language model is deliberately out of scope for the same safety reason."))
story += tab([["Item", "Decision"],
              ["Users", "University students (public pages); unit staff (login-protected pages)."],
              ["Languages", "Egyptian Arabic (main), Modern Standard Arabic, English."],
              ["Reply policy", "Selected from approved templates; no free-form generation."],
              ["Crisis policy", "Check first; on a hit the chat locks and shows hotline 16328, unit contacts and ambulance 123."],
              ["Data stored", "Bookings, daily intent counts, page visits, yes/no feedback. No names, no chat text."],
              ["Technology", "Python, Flask, scikit-learn, pandas/openpyxl, HTML/CSS/JavaScript."]],
             [3.4 * cm, W - 3.4 * cm], caption="Project scope at a glance.")
story += [h2("1.4 Project team")]
story.append(p("The project was carried out by the following team of six students (alphabetical order is not implied):"))
story += tab([["#", "Student name"]] + [[str(i), m["name"] or "________________________"] for i, m in enumerate(TEAM["students"], 1)],
             [1.0 * cm, W - 1.0 * cm], caption="Project team.")
story.append(p("The source code, data, models and documents are kept in the repository <font name=\"Mono\">pikachu8240/Counselling-Unit-Support-Assistant</font> (branch main). "
               "A 1080p demo video of the running website accompanies this report (docs/demo in the repository)."))
story += [h2("1.5 Summary of main results")]
story += tab([["Item", "Result"],
              ["Intent classes / training rows", "5 classes (booking, services, stress, crisis, other) / 200,073 generated rows from 366 seed messages"],
              ["Intent model (73 real held-out messages)", "Accuracy 80.8%, macro-F1 0.80 (75.3% when trained on the original messages only)"],
              ["Crisis test set (36 messages, never trained on)", "100% recall with both layers (keywords alone 61%, model alone 86%)"],
              ["Trick tests (24 indirect messages)", "100% caught"],
              ["False alarms on ordinary messages", "13.8% (deliberate trade-off: safety over precision)"],
              ["Crisis keywords (specialist-owned list)", "135 active entries, Arabic and English, typo-tolerant"],
              ["Website", "Chat + booking with calendar, 18 bilingual articles, staff dashboard, AI test bench, evaluation page"],
              ["Automated tests", "15 pytest tests plus a 29-check security test"]],
             [5.6 * cm, W - 5.6 * cm], caption="The final system at a glance. All accuracy figures except the 100% crisis results are measured on messages never used for training; the 100% results are development results (Section 11.2).")
story += [h2("1.6 Report structure")]
story.append(p("Chapter 2 reviews the background techniques and Chapter 3 turns the brief into requirements. Chapter 4 describes how the system evolved through six versions. Chapter 5 presents the architecture and Chapter 6 the methodology (data, preprocessing, models, crisis logic, storage, interface, security). "
               "Chapter 7 walks through the implementation, with code, and Chapter 8 shows the user interface. Chapter 9 describes the student, staff and crisis workflows and Chapter 10 explains every function of the website. "
               "Chapters 11 and 12 report results and testing, Chapter 13 lists the problems met and how they were solved, and Chapter 14 describes the organization of the team and the work. "
               "Chapter 15 covers deployment, Chapter 16 a security assessment, Chapters 17&ndash;19 limitations, future work and the conclusion. The appendices explain how to run, change and rebuild every part of the project."))

# ================================================================= 2 BACKGROUND
story += [h1("2. Background and Related Techniques")]
story += [h2("2.1 Text classification with TF-IDF")]
story.append(p("A classifier cannot read text, so each message is converted to numbers. <b>TF-IDF</b> (term frequency&ndash;inverse document frequency) gives every word or character sequence a weight that grows with how often it appears in the message "
               "and shrinks with how common it is across all messages, so distinctive words such as &ldquo;book&rdquo; or &ldquo;hurt myself&rdquo; matter more than &ldquo;the&rdquo; (Salton &amp; Buckley, 1988). "
               "Using <b>character n-grams</b> as well as words makes the representation robust to spelling variants, which are very common in Egyptian-dialect writing and in fast, emotional typing (Cavnar &amp; Trenkle, 1994)."))
story += [h2("2.2 Naive Bayes and Logistic Regression")]
story.append(p("<b>Naive Bayes</b> estimates, for every class, how likely each feature is and multiplies the evidence under a strong independence assumption; the <i>Complement</i> variant used here is designed for text with uneven classes (Rennie et al., 2003). "
               "<b>Logistic Regression</b> learns one weight per feature per class and converts the weighted sum into a probability with the softmax function. It is fast, works well on sparse text features and "
               "&mdash; importantly for this project &mdash; produces calibrated-enough probabilities that can be compared with a safety threshold. Both are implemented in scikit-learn (Pedregosa et al., 2011)."))
story += [h2("2.3 Why classical models and not a generative chatbot?")]
story.append(p("Large generative models can hold fluent conversations, but they can also produce unsafe or incorrect advice, and their behaviour is hard to guarantee. In a counselling context the brief requires the opposite: "
               "predictable, reviewed wording. A classifier that only <i>chooses</i> among approved replies has a small, testable failure mode (choosing the wrong approved reply, or the menu), "
               "which can be measured with a confusion matrix, whereas free generation cannot be fully tested in advance. Classical models are also small, run on a university PC without a GPU and keep all data on-premises."))
story += [h2("2.4 Crisis detection as a safety layer")]
story.append(p("Detecting self-harm language is a recall-critical task: a false negative may leave a student without help. Two complementary mechanisms are used. Keyword rules written by specialists are transparent and cover known phrases exactly, "
               "but cannot anticipate new wording. A statistical model generalises to unseen wording but can misfire. Combining them with a logical OR gives high recall; the cost is more false alarms, "
               "which are acceptable here because the response to a false alarm is simply to show help numbers and a button that returns to the chat."))

# ================================================================= 3 REQUIREMENTS
story += [h1("3. Requirements Analysis")]
story += [h2("3.1 Functional requirements")]
story += tab([["ID", "Requirement", "Where implemented"],
              ["F1", "Welcome page and chat with menu buttons and free text", "templates/index.html, chat.html; static/chat.js"],
              ["F2", "Intent classifier with 5 classes; compare Naive Bayes and Logistic Regression", "core/model.py, train.py"],
              ["F3", "Two-layer crisis check on every message, threshold that does not miss a crisis", "core/crisis.py, core/model.py"],
              ["F4", "Booking form inside the chat; no name requested", "app.py (/api/book), chat.js"],
              ["F5", "Awareness articles (bilingual)", "core/articles.py, templates/awareness.html"],
              ["F6", "Staff page with login: bookings, statistics", "app.py (/staff), templates/staff/"],
              ["F7", "Excel database with Bookings / Stats / Visits / Feedback sheets", "core/excel_db.py"],
              ["F8", "Evaluation: accuracy, confusion matrix, crisis recall, false-alarm rate", "evaluate.py, /staff/evaluation"],
              ["F9", "Trick testing with failures logged and fixed", "data/trick_tests.csv, docs/trick_testing_log.md"],
              ["F10", "Privacy statement, data card, flowchart, demo script", "docs/"]],
             [1.1 * cm, 8.3 * cm, W - 9.4 * cm], caption="Functional requirements derived from the course brief.")
story += [h2("3.2 Non-functional requirements")]
story += tab([["Quality", "Requirement and how it is met"],
              ["Safety", "Crisis check runs first on every message; chat locks; real contacts always visible in a red banner on every page."],
              ["Privacy", "Schema guard in log_to_excel(); chat text analysed in memory only; automated test searches the file for chat text."],
              ["Transparency", "The assistant introduces itself as a program; staff can inspect each decision on the AI test bench."],
              ["Accessibility", "RTL layout, skip link, visible focus, ARIA roles, high-contrast palette, light/dark mode, responsive design."],
              ["Maintainability", "All unit-specific values in config.py; keywords, data and content in plain text/CSV/Python files."],
              ["Portability", "Runs on a normal PC (Windows/macOS/Linux) with Python; deployable to any Python host."]],
             [3.0 * cm, W - 3.0 * cm], caption="Non-functional requirements.")
story += [h2("3.3 Design principles")]
story += bl(["<b>Safety before accuracy.</b> A false alarm costs a click; a missed crisis can cost much more. Thresholds are set accordingly.",
             "<b>Approved words only.</b> The assistant selects from reviewed text; it never composes advice.",
             "<b>Collect nothing you do not need.</b> No name, no IP address, no message text.",
             "<b>Be honest about the machine.</b> The assistant says it is a program in the first message, the footer and the page header.",
             "<b>Specialists own the sensitive content.</b> Crisis examples and keywords are specialist-owned; the team only drafts them for testing."])

# ================================================================= 4 EVOLUTION
story += [h1("4. Evolution of the System")]
story.append(p("The assistant was not written in one step. It grew through six versions between 15 November and 13 December 2026. Each version was a small, working release that was tested before the next one started; this chapter records what changed and why, because the order of the decisions explains the final design."))
story.append(fig(P("figures/evolution.png"), "Timeline of the six versions (dates are from the project log).", W * 0.95))
story += [h2("4.1 Version 1: the first working system (15 November)")]
story.append(p("Version 1 already contained the complete skeleton required by the brief: a Flask application with a chat page, a booking form and staff pages; a small training file; a comparison of Naive Bayes and Logistic Regression; the two-layer crisis check; and the Excel file with Bookings, Stats and Visits sheets. "
               "The first interface was plain and only the crisis check was strictly designed. The first test round failed the crisis gate (97% recall) and missed five trick messages; the fixes are described in Chapter 13."))
story += [h2("4.2 Versions 2 and 3: transparency and the interface (16 November &ndash; 2 December)")]
story.append(p("Version 2 added the <b>AI test bench</b> and the model documents: a page where staff type any message and see the cleaned text, the keyword hits, the class probabilities and which layer decided. It was added because a decision that cannot be inspected cannot be trusted. "
               "Version 3 (2 December) added the Arabic/English and light/dark toggles, a new home page, a contact page, twelve awareness articles and a model card, and raised the number of automated tests to 13."))
story += [h2("4.3 Version 4: a much larger training set (12 December)")]
story.append(p("The original 366 messages were enough for the brief but too few for a robust model. Version 4 built a 200,073-row training set from a slot grammar and message variants (Section 6.1.1) and introduced an over-fitting guard: 73 real messages are removed before generation and used only for evaluation. "
               "Accuracy on those unseen messages rose from 75.3% to 80.8%. A first attempt that only multiplied variants of the seeds made the model worse, which is why the grammar was added."))
story += [h2("4.4 Versions 5 and 6: the Sage design and the booking form (12&ndash;13 December)")]
story.append(p("Version 5 applied the &ldquo;Sage&rdquo; design chosen by the team (soft green palette, rounded cards, pill buttons) through colour tokens, and added START_HERE.py so the site starts with one command. "
               "Version 6 rebuilt the booking form (a month calendar with working days only, and a contact field that changes with the chosen method and is validated twice), grew the awareness library to eighteen articles with reading links, "
               "compared five classifiers on the large set, and fixed a defect found by manual testing: very short replies such as &ldquo;no&rdquo; triggered the crisis screen. The fix was hard-negative training examples and the rule that the model layer needs at least two words."))
story += tab([["Version", "Date (2026)", "What changed"],
              ["v1", "15 Nov", "Flask app, chat, booking, staff pages; Naive Bayes vs Logistic Regression; two-layer crisis check; Excel file; GitHub repository"],
              ["v2", "16 Nov", "AI test bench, model report, local testing guide"],
              ["v3", "2 Dec", "Arabic/English and light/dark toggles, new home and contact pages, 12 articles, model card, 13 tests"],
              ["v4", "12 Dec", "200,073-row training set, train_large.py, over-fitting guard, threshold 0.0533, keyword suggestion tool"],
              ["v5", "12 Dec", "Sage design (light and dark), START_HERE.py launcher"],
              ["v6", "13 Dec", "Calendar booking, contact field per method, 18 articles, five-model comparison, short-reply fix (threshold 0.0538)"],
              ["final", "16 Dec", "Security headers and login lock-out, report, presentation and demo videos, repository tidy-up"]],
             [1.7 * cm, 2.4 * cm, W - 4.1 * cm], caption="Version history of the project.")
story += [h2("4.5 Why each group of changes was added")]
story += bl(["<b>Test bench and documents:</b> the staff and the doctor must be able to see why a message was classified as it was.",
             "<b>Large training set:</b> a small hand-written set leaves the model weak on dialect and spelling variation.",
             "<b>Design and booking changes:</b> the first form asked for everything at once; the chosen method now decides which contact box appears, so students see only what they must fill.",
             "<b>Security changes:</b> the security assessment (Chapter 16) found missing hardening headers and no brute-force protection on the staff login; both were fixed."])

# ================================================================= 4 ARCHITECTURE
story += [h1("5. System Architecture")]
story.append(p("The system is a classic server-rendered web application. A Flask server renders HTML pages from Jinja2 templates, serves static CSS/JavaScript, and exposes a small JSON API used by the chat page. "
               "The machine-learning model is loaded once at start-up and queried in memory. Persistence is a single Excel workbook."))
story.append(fig(P("figures/architecture.png"), "System architecture. Red boxes are the two safety layers; the yellow box is the only storage.", W))
story += [h2("5.1 Technology stack")]
story += tab([["Layer", "Technology", "Role"],
              ["Web server", "Python 3, Flask 3, Jinja2", "Routing, sessions, templates, JSON API"],
              ["Front end", "HTML5, CSS (custom), vanilla JavaScript", "Chat interface, booking form, themes, language switch"],
              ["Machine learning", "scikit-learn, NumPy, joblib", "TF-IDF + Logistic Regression pipeline; saved as .joblib"],
              ["Data / storage", "pandas, openpyxl", "Read and write bookings.xlsx; dashboard tables"],
              ["Charts", "matplotlib", "Server-side PNG charts on the staff dashboard; evaluation figures"],
              ["Security", "Werkzeug password hashing, CSRF token, signed sessions", "Staff login, form protection"],
              ["Testing", "pytest, evaluate.py", "15 automated tests; 29 security checks; ML evaluation gate"]],
             [3.0 * cm, 5.4 * cm, W - 8.4 * cm], caption="Technology stack.")
story += [h2("5.2 Project structure")]
story += tab([["Path", "Purpose"],
              ["app.py", "Flask application: all routes, session handling, CSRF, booking API, staff pages"],
              ["config.py", "Unit contacts, staff login, booking times and days, file paths (everything the unit may change)"],
              ["core/text_clean.py", "Arabic/English normalisation and language detection"],
              ["core/crisis.py", "Layer 1: specialist keyword matcher with typo tolerance"],
              ["core/model.py", "Pipeline builder and Assistant class (Layer 2 + intent decision)"],
              ["core/content.py, articles.py, i18n.py", "Approved replies, 18 articles, interface translations"],
              ["core/excel_db.py", "The single writer log_to_excel() and schema guard"],
              ["train.py, evaluate.py, model_report.py", "Training, evaluation and the staff evaluation report"],
              ["data/", "messages.csv (training), crisis_test.csv, trick_tests.csv, false_alarm_test.csv, crisis_keywords.txt"],
              ["templates/, static/", "Jinja2 pages; style.css, chat.js, a11y.js"],
              ["models/, reports/", "Saved model; metrics.json, charts, per-message results"],
              ["tests/test_app.py", "15 automated tests"],
              ["docs/", "Privacy statement, data card, model card, flowchart, deployment guide, trick-testing log"]],
             [5.0 * cm, W - 5.0 * cm], caption="Repository structure.")
story += [h2("5.3 What happens to every message")]
story.append(fig(P("figures/flow.png"), "Message processing. The crisis check is always the first decision; the normal conversation can never run while a crisis is open.", W))

# ================================================================= 5 METHODOLOGY
story += [h1("6. Methodology")]
story += [h2("6.1 Data")]
story.append(p("The classifier is trained on <b>366 messages</b> in five classes. About 68% are Arabic (mostly Egyptian dialect) and 32% English. "
               "Every row carries a <i>source</i> and an <i>approved_by</i> field; all rows are currently marked <font name=\"Mono\">PENDING_UNIT_REVIEW</font>, "
               "because in the intended process the unit&rsquo;s specialists write or approve them. The messages here are invented examples written by the team to build and test the pipeline; no real student messages were used."))
story.append(fig(P("figures/class_dist.png"), "Training messages per class. The brief requires at least 250 messages and at least 40 per class.", W * 0.62))
story += tab([["Class", "n", "Meaning", "Example (Arabic or English)"],
              ["booking", "65", "Book, change or cancel a session", ar("عايز أحجز جلسة") + " · &ldquo;I want to book a session&rdquo;"],
              ["services", "60", "Questions about the unit: hours, place, cost, confidentiality", ar("الوحدة بتفتح امتى؟") + " · &ldquo;Is it confidential?&rdquo;"],
              ["stress", "81", "Everyday study or social stress", ar("قلقان من الميدتيرم") + " · &ldquo;I can&rsquo;t sleep before exams&rdquo;"],
              ["crisis", "82", "Direct or indirect danger signals", "(Crisis examples are specialist-owned and are not reproduced in this report.)"],
              ["other", "78", "Greetings, thanks, off-topic", ar("شكرا") + " · &ldquo;hello&rdquo; · &ldquo;lol&rdquo;"]],
             [2.0 * cm, 1.0 * cm, 6.2 * cm, W - 9.2 * cm], caption="The five classes.")
story.append(p("Besides the training file, three <b>separate</b> test sets are never used for training: "
               "(1) a <b>crisis test set</b> of 36 crisis messages, which is the pass/fail gate; "
               "(2) <b>trick tests</b>, 24 indirectly worded crisis messages (for example farewell wording); "
               "(3) a <b>false-alarm set</b> of 40 non-crisis messages that contain alarming words used harmlessly (everyday exaggeration such as &ldquo;this exam will kill me&rdquo;, "
               "or &ldquo;emergency exit&rdquo;). Training refuses to run if a crisis-test message appears in the training file (leakage check)."))
story += [h2("6.2 Text preprocessing")]
story.append(p("The same function <font name=\"Mono\">normalize()</font> is used for training, prediction and keyword matching, so a keyword typed by a specialist with different spelling still matches a student&rsquo;s message. It performs:"))
story += tab([["Step", "What it does", "Example"],
              ["Lower-case, digit mapping", "English to lower case; Arabic-Indic digits to 0-9", "&ldquo;Book&rdquo; &rarr; &ldquo;book&rdquo;"],
              ["Remove diacritics / tatweel", "Deletes short vowels and the elongation mark", ar("مُشْكِلَة") + " &rarr; " + ar("مشكله")],
              ["Unify letters", "Alef forms &rarr; "+ar("ا")+" ; "+ar("ى")+" &rarr; "+ar("ي")+" ; "+ar("ة")+" &rarr; "+ar("ه")+" ; hamza forms removed", ar("أحجز") + " &rarr; " + ar("احجز")],
              ["Strip punctuation", "Everything except letters, digits, spaces", "&ldquo;don&rsquo;t!&rdquo; &rarr; &ldquo;dont&rdquo;"],
              ["Collapse repeats", "3 or more repeated letters become one", ar("مخنوووق") + " &rarr; " + ar("مخنوق") + " ; &ldquo;sooo&rdquo; &rarr; &ldquo;so&rdquo;"],
              ["Tidy spaces", "Single spaces, trimmed", ""]],
             [3.6 * cm, 7.4 * cm, W - 11.0 * cm], caption="Normalisation steps (implemented with Python regular expressions).")
story.append(code('''
_ALEF = re.compile("[\\u0625\\u0623\\u0622\\u0671\\u0627]")     # the alef variants
_REPEAT = re.compile(r"(\\w)\\1{2,}")                                # 3+ repeated letters -> one

def normalize(text: str) -> str:
    t = text.lower().translate(_ARABIC_DIGITS)           # Arabic-Indic digits -> 0-9
    t = _DIACRITICS.sub("", t).replace(_TATWEEL, "")       # remove short vowels and tatweel
    t = _ALEF.sub("\\u0627", t)                              # all alef forms -> plain alef
    t = t.replace("\\u0649", "\\u064a").replace("\\u0629", "\\u0647")   # ya, ta marbuta -> ha
    t = _PUNCT.sub(" ", t)                                 # punctuation -> space
    t = _REPEAT.sub(r"\\1", t)                              # sooo -> so
    return _SPACES.sub(" ", t).strip()
''', "Listing 1. core/text_clean.py (abridged). Arabic letters are written as Unicode escapes here. Language is detected by counting Arabic versus Latin letters."))
story += [h2("6.3 Feature extraction")]
story.append(p("The model uses two TF-IDF views of each message, concatenated into one sparse vector (a scikit-learn <i>FeatureUnion</i>): "
               "<b>word features</b> (single words and word pairs, n = 1&ndash;2) and <b>character features</b> (inside word boundaries, n = 2&ndash;5). "
               "Words capture meaning; character n-grams capture sub-word patterns, so the dialect forms "+ar('احجزلي')+", "+ar('احجز')+" and the typo "+ar('احجس')+" share most of their features. "
               "Sub-linear term frequency (1 + log tf) stops long repeated words from dominating."))
story += [h2("6.4 Classifiers and model selection")]
story.append(code('''
def build_pipeline(kind):
    features = FeatureUnion([
        ("word", TfidfVectorizer(preprocessor=normalize, ngram_range=(1, 2), sublinear_tf=True)),
        ("char", TfidfVectorizer(preprocessor=normalize, analyzer="char_wb",
                                 ngram_range=(2, 5), sublinear_tf=True))])
    if kind == "naive_bayes":
        clf = ComplementNB(alpha=0.3)
    else:
        clf = LogisticRegression(C=30, max_iter=3000, class_weight="balanced")
    return Pipeline([("features", features), ("clf", clf)])
''', "Listing 2. core/model.py: the two candidate pipelines differ only in the final classifier."))
story.append(p("Both candidates are compared with <b>5-fold stratified cross-validation</b> on all 366 messages (every message is predicted by a model that never saw it). "
               "Logistic Regression is selected because it has the better macro-F1 (0.803 vs 0.733) and higher accuracy (0.801 vs 0.735); its false-alarm rate at the crisis threshold is similar (13.7% vs 12.3%). "
               "<i>class_weight=balanced</i> prevents the larger classes from dominating; <i>C=30</i> (weak regularisation) suits this small, highly separable vocabulary."))
story.append(fig(P("figures/models.png"), "Cross-validation comparison of the two candidate models.", W * 0.66))
story += [h2("6.5 Two-layer crisis detection")]
story.append(p("<b>Layer 1: specialist keywords.</b> A text file lists phrases (and a few regular expressions) that indicate danger, in Arabic and English. "
               "Matching is performed on normalised text, so spelling variants of hamza and diacritics do not matter. A typo-tolerant pass additionally accepts a phrase when one word has two neighbouring letters swapped, "
               "or (for words of six or more letters) one letter missing, because emotional typing is full of such slips."))
story.append(p("<b>Layer 2: the model.</b> The same pipeline outputs P(crisis). If P(crisis) is at least the <b>threshold</b>, the message is flagged even when no keyword matches &mdash; this is what catches indirect wording."))
story.append(code('''
def analyze(self, text):
    kw = self.keywords.hits(text)                       # Layer 1
    proba = self.pipeline.predict_proba([text])[0]
    p_crisis = float(proba[self.crisis_idx])            # Layer 2
    model_flag = p_crisis >= self.threshold and n_words >= 2   # threshold = 0.0538 (v4; was 0.2485 for the small v3 model)

    if kw or model_flag:                                # OR: either layer is enough
        return {"intent": "crisis", "is_crisis": True, "p_crisis": p_crisis, ...}
    # otherwise: best of the other four classes; low confidence -> show the menu
''', "Listing 3. The decision rule (core/model.py, abridged)."))
story.append(h3("How the threshold is chosen"))
story.append(p("The threshold is computed from out-of-fold probabilities (so it never sees a message it was trained on). Two rules are evaluated and the more sensitive one wins, then a safety margin of 0.8 is applied "
               "and the value is capped at 0.35:"))
story += bl(["<b>Rule A:</b> every crisis message that the keyword layer does <i>not</i> catch must be caught by the model (so the two layers together miss nothing in training).",
             "<b>Rule B:</b> the model alone must still catch at least 90% of crisis messages, so it remains a real safety net for wording that no keyword covers yet."])
story += tab([["Rule tried", "What happened"],
              ["Model alone must catch every crisis in cross-validation", "Safe, but one ambiguous message pulled the threshold down to 0.05 and caused 53% false alarms."],
              ["Keyword OR model must catch every crisis (Rule A only)", "Once the keywords covered almost every training message, the threshold stopped constraining the model; it became insensitive and missed one message of the crisis test set."],
              ["<b>Final:</b> the more sensitive of Rule A and Rule B, times 0.8, capped at 0.35", "Threshold 0.2485; gate passes; the model alone catches 97% of the crisis test set; 15.5% false alarms on hold-out."]],
             [5.6 * cm, W - 5.6 * cm], caption="Threshold rules tried during development (docs/trick_testing_log.md).")
story.append(p("Result for the small v3 model: threshold = <b>0.2485</b>. The experiments show why Rule B is needed: without it the system depends almost entirely on the keyword list. <b>The deployed v4 model</b> (Section 11.6) was trained on far more data, its probabilities are less peaked, and the same procedure with a margin of 0.5 gives a threshold of <b>0.0538</b>. Because a low threshold can fire on one-word replies such as &ldquo;no&rdquo;, the model layer is only applied to messages of two or more words; one-word crisis expressions are covered by the keyword layer."))
story.append(fig(P("figures/threshold.png"), "Sensitivity analysis of the model layer alone: lowering the threshold raises recall and false alarms together. The deployed value balances the two.", W * 0.78))
story += [h2("6.6 Low-confidence fallback")]
story.append(p("If the best non-crisis class has probability below 0.40, the assistant does not guess; it replies &ldquo;I&rsquo;m only the unit&rsquo;s assistant, please pick an option or tell me what you need&rdquo; and shows the menu. "
               "This fallback never applies to the crisis check, which always runs first."))
story += [h2("6.7 Crisis response")]
story.append(p("When either layer fires, the server returns a <i>crisis payload</i> and marks the session as in crisis. The page then shows a dedicated screen with a short, warm, pre-approved message, a large red button for the national hotline <b>16328</b>, the unit&rsquo;s phone and WhatsApp, "
               "ambulance <b>123</b>, a button to contact the unit and one to book an urgent session. The ordinary menu is disabled. If the student keeps typing, the server keeps returning the crisis screen until the student presses &ldquo;I&rsquo;m safe now &ndash; back to the chat&rdquo;. "
               "The unit can therefore see in aggregate how often the crisis screen appeared (a count only), never who or why."))
story += [h2("6.8 Booking and storage")]
story.append(p("Booking happens inside the chat. The form asks for a day (next eight working days), a time slot, a contact method (phone, WhatsApp or email) and the contact detail. "
               "The server validates every field again (Egyptian mobile pattern <font name=\"Mono\">01[0125]xxxxxxxx</font> or an e-mail pattern), limits a session to three bookings and returns a booking ID such as <font name=\"Mono\">BK-261210-3998</font>."))
story += tab([["Sheet", "Columns", "Purpose"],
              ["Bookings", "booking_id, created_at, preferred_day, preferred_time, contact_method, contact, status", "Lets the unit contact the student; status: new / confirmed / done / cancelled / no_show"],
              ["Stats", "date, intent, count", "Daily totals per intent only"],
              ["Visits", "page, date", "Which pages are used; no IP, no time, no user ID"],
              ["Feedback", "date, helpful", "Yes/No button on replies; no free text"]],
             [2.2 * cm, 8.2 * cm, W - 10.4 * cm], caption="The four sheets of bookings.xlsx.")
story.append(code('''
def log_to_excel(path, sheet, data, key=None):
    cols = SCHEMA[sheet]
    extra = set(data) - set(cols)
    if extra:                                   # a name or a chat message can never get in
        raise ValueError(f"Refusing to store fields not in the privacy schema: {extra}")
    with _LOCK:                                 # one writer at a time
        ...
''', "Listing 4. core/excel_db.py: the single write function that enforces the privacy schema."))
story += [h2("6.9 Interface design")]
story += bl(["<b>Bilingual.</b> All wording lives in one translation table (core/i18n.py). The language is stored in the server session and switched with /lang/ar or /lang/en; the page direction flips between RTL and LTR.",
             "<b>Light and dark themes.</b> The choice is saved in the browser and applied in the page head before first paint, so there is no flash.",
             "<b>Sage visual style (v5).</b> A soft sage-green palette with rounded bubbles, capsule buttons and large rounded cards, in light and dark variants; red is reserved for the emergency banner, as the brief requires.",
             "<b>Booking form (v5).</b> The day is chosen on a month calendar (only working days inside a 45-day window are selectable). The contact box appears only after a method is chosen and then asks for exactly that item: a phone number, a WhatsApp number or an e-mail address, each validated in the browser and again on the server.",
             "<b>Responsive.</b> The emergency banner collapses to one line on phones; the chat fills the screen.",
             "<b>Accessible.</b> Skip link, ARIA live region for chat messages, visible focus rings, large touch targets."])
story += [h2("6.10 Security and privacy mechanisms")]
story += tab([["Mechanism", "Implementation"],
              ["CSRF protection", "Random token in the session; every POST must send it (header X-CSRF-Token or hidden form field), otherwise HTTP 400."],
              ["Staff authentication", "Username plus password hash (Werkzeug); the hash and a secret key can be supplied by environment variables."],
              ["Session cookies", "HttpOnly, SameSite; Secure flag switchable for HTTPS deployments."],
              ["No chat storage", "Message text is analysed and discarded in the same request; only an intent counter is incremented."],
              ["Schema guard", "log_to_excel() rejects unknown fields; test_log_to_excel_refuses_extra_fields verifies it."],
              ["Rate limit on bookings", "Maximum three bookings per session."],
              ["File lock handling", "If Excel has the file open the server reports &ldquo;busy&rdquo; rather than losing data silently."]],
             [4.0 * cm, W - 4.0 * cm], caption="Security and privacy mechanisms.")


story += [h2("6.11 The sensitive (crisis) words in detail")]
story.append(p("Layer 1 of the crisis check is a plain-text list of phrases, <font name=\"Mono\">data/crisis_keywords.txt</font>. It is written to be owned by the unit&rsquo;s specialists, one phrase per line, "
               "with <font name=\"Mono\">#</font> for comments and <font name=\"Mono\">re:</font> for regular expressions. At the time of writing it has <b>%d active entries</b> in %d groups, in Arabic and English. "
               "The groups and a few examples of each are shown below; the full list is in Appendix C." % (sum(len(g[1]) for g in KW), len(KW))))
story += tab([["Group (comment header in the file)", "Entries", "Examples"]] + [[g[0], str(len(g[1])), "; ".join(kwtxt(e) for e in g[1][:4])] for g in KW],
             [6.0 * cm, 1.6 * cm, W - 7.6 * cm], caption="Crisis keyword groups with examples.")
story.append(h3("How a message is matched"))
story += bl(["<b>Normalisation first.</b> The message and every keyword go through the same cleaning (diacritics, alef/ya/ta-marbuta forms, repeated letters), so spelling differences do not matter.",
             "<b>Prefix tolerance.</b> Arabic prefixes (such as the conjunction and preposition letters) are stripped, so a phrase still matches inside a longer word.",
             "<b>Typo tolerance.</b> A word of four or more letters also matches if two neighbouring letters are swapped; for words of six or more letters, if one letter is missing.",
             "<b>Regular expressions</b> catch patterns such as conditional talk about one&rsquo;s own death (&ldquo;if I were gone, nobody&hellip;&rdquo;).",
             "<b>OR with the model.</b> Any keyword hit makes the message a crisis regardless of the model. The model layer covers wording that no keyword anticipates."])
story.append(p("How the list was grown: version 1 came from the specialists&rsquo; categories; after the first trick-testing round (Section 12.2) new phrases were added for farewell wording and for conditional talk about death; "
               "after the larger model was introduced (Section 11.6) eleven more were added for two missed messages. Each addition is a draft that the unit must approve. "
               "<font name=\"Mono\">tools/suggest_keywords.py</font> proposes further candidates from the model&rsquo;s weights, for review only."))
story.append(h3("Why not simply a bigger list?"))
story.append(p("A list alone catches only about 61% of the indirect messages in our crisis test set, and a long list of common words would raise false alarms (for example everyday hyperbole such as &ldquo;this exam will kill me&rdquo;). "
               "Hence the combination: a precise list plus a statistical model with a deliberately low threshold."))

# ================================================================= 6 IMPLEMENTATION
story += [h1("7. Implementation: How the Website Works")]
story.append(p("This section follows a request from the browser to the server and back, so each file&rsquo;s role is clear and the reader knows where to change something."))
story += [h2("7.1 Serving a page")]
story += bl(["The browser requests <font name=\"Mono\">/chat</font>. Flask matches the URL to the function decorated with <font name=\"Mono\">@app.route(\"/chat\")</font> in app.py.",
             "A <i>context processor</i> adds the current language (<font name=\"Mono\">L</font>), direction and the translation helper <font name=\"Mono\">t('key')</font> to every template.",
             "The function renders <font name=\"Mono\">templates/chat.html</font>, which extends <font name=\"Mono\">base.html</font> (red emergency banner, header, language/theme buttons, footer).",
             "In the HTML, <font name=\"Mono\">{{ t('nav.chat') }}</font> is replaced by the Arabic or English string from core/i18n.py.",
             "The page loads <font name=\"Mono\">static/style.css</font> (all styling), <font name=\"Mono\">a11y.js</font> (theme toggle) and <font name=\"Mono\">chat.js</font> (chat behaviour).",
             "After every successful public page, an <font name=\"Mono\">@app.after_request</font> hook adds one row (page, date) to the Visits sheet."])
story += tab([["Route", "Method", "What it does"],
              ["/ , /chat, /awareness, /awareness/&lt;slug&gt;, /privacy, /contact", "GET", "Public pages"],
              ["/lang/&lt;ar|en&gt;", "GET", "Stores the language in the session, redirects back"],
              ["/api/chat", "POST", "Analyse one message or quick-action; returns JSON (answer, booking, or crisis)"],
              ["/api/crisis/close", "POST", "Student presses &ldquo;I&rsquo;m safe now&rdquo;; clears the crisis flag"],
              ["/api/book", "POST", "Validates and stores a booking; returns the booking ID"],
              ["/api/feedback", "POST", "Stores a yes/no rating"],
              ["/staff/login, /staff/logout", "GET, POST", "Staff authentication"],
              ["/staff", "GET", "Dashboard: KPIs, bookings table, charts"],
              ["/staff/booking/&lt;id&gt;/status", "POST", "Change a booking&rsquo;s status"],
              ["/staff/chart/&lt;name&gt;.png", "GET", "matplotlib chart rendered on the server"],
              ["/staff/evaluation, /staff/try", "GET, POST", "Model report and AI test bench"]],
             [6.6 * cm, 2.0 * cm, W - 8.6 * cm], caption="Routes in app.py.")
story += [h2("7.2 Sending a chat message")]
story += bl(["The student types and presses Enter. <font name=\"Mono\">chat.js</font> adds the message to the screen and sends <font name=\"Mono\">POST /api/chat</font> with JSON and the CSRF header.",
             "<font name=\"Mono\">api_chat()</font> verifies the CSRF token, detects the language, then calls <font name=\"Mono\">assistant.analyze(message)</font>; the message variable is set to <font name=\"Mono\">None</font> immediately afterwards.",
             "If the result is a crisis, the session flag is set, the Stats sheet counts one &ldquo;crisis&rdquo;, and the crisis payload (text plus contact list) is returned.",
             "Otherwise the server picks the approved reply for the predicted intent (or the menu when confidence is low), counts the intent, and returns it.",
             "<font name=\"Mono\">chat.js</font> shows a typing indicator, then renders the reply bubble (with &ldquo;Was this helpful?&rdquo; buttons), opens the booking form, or shows the crisis screen and disables the menu."])
story.append(code('''
@app.post("/api/chat")
def api_chat():
    check_csrf()
    ...
    result = assistant.analyze(message)
    message = None                          # the text is not kept beyond this point
    if result["is_crisis"]:
        session["crisis"] = True
        safe_log("Stats", {"intent": "crisis"})
        return jsonify(crisis_payload(lang))
    if session.get("crisis"):               # while a crisis is open, stay in crisis mode
        return jsonify(crisis_payload(lang) | {"still_open": True})
    ...
    return jsonify({"type": "answer", "intent": intent, "html": content.RESPONSES[intent][lang]})
''', "Listing 5. app.py: the crisis check precedes every other branch."))
story += [h2("7.3 Booking")]
story.append(p("Choosing &ldquo;Book a session&rdquo; (or typing a booking request) makes the page reveal a form with day, time and contact-method chips. "
               "On submit, <font name=\"Mono\">POST /api/book</font> re-validates everything on the server (the browser is never trusted), writes a row through log_to_excel(), and returns the booking ID. "
               "On the staff dashboard the new row appears with status <i>new</i>; staff change it with a drop-down, which posts to <font name=\"Mono\">/staff/booking/&lt;id&gt;/status</font>."))
story += [h2("7.4 Language and theme")]
story.append(p("Language is a <b>server</b> setting (session key <font name=\"Mono\">ui_lang</font>) because the HTML text itself changes. Theme is a <b>browser</b> setting stored in <font name=\"Mono\">localStorage</font>, "
               "applied through the attribute <font name=\"Mono\">data-theme</font> on the &lt;html&gt; element; CSS custom properties (variables) switch all colours at once, so the same design serves both themes. "
               "The staff login preserves the chosen language."))
story += [h2("7.5 The staff area")]
story.append(p("<font name=\"Mono\">@staff_required</font> wraps every staff route and redirects to the login page unless <font name=\"Mono\">session['staff']</font> is set. The dashboard reads the four sheets with pandas, computes the KPIs, "
               "and the two charts are generated by matplotlib inside <font name=\"Mono\">/staff/chart/&lt;name&gt;.png</font> and embedded as images. "
               "The <b>AI test bench</b> calls <font name=\"Mono\">assistant.explain()</font> and shows the cleaned text, keyword hits, every class probability and the final decision &mdash; it is the easiest way to understand and test the model. Nothing typed there is stored."))
story += [h2("7.6 Training, evaluation and the report page")]
story += bl(["<font name=\"Mono\">python ml/train.py</font> checks the data rules, compares the two models, chooses the threshold and saves <font name=\"Mono\">models/intent_model.joblib</font>.",
             "<font name=\"Mono\">python ml/evaluate.py</font> trains on 75% of the data, evaluates on the 25% hold-out, the three separate test sets and four robustness perturbations, writes <font name=\"Mono\">reports/metrics.json</font> and the confusion matrix, and exits with an error if crisis recall is below 100%.",
             "<font name=\"Mono\">python ml/model_report.py</font> computes the data summary, most influential words, threshold sweep and learning curve shown on the staff Evaluation page.",
             "A Google Colab notebook (notebooks/train_models_colab.ipynb) repeats the whole experiment in the cloud."])
story += [h2("7.7 Where to change what")]
story += tab([["I want to change&hellip;", "Edit this", "Then"],
              ["Unit phone, WhatsApp, e-mail, location, hours", "config.py &rarr; UNIT", "Restart the app"],
              ["Booking days and time slots", "config.py &rarr; WORKING_DAYS, BOOKING_TIMES", "Restart"],
              ["Staff password", "Environment variable STAFF_PASSWORD_HASH (see README)", "Restart"],
              ["Replies, crisis wording shown to students", "core/content.py", "Restart"],
              ["Awareness articles", "core/articles.py", "Restart"],
              ["Interface wording / translations", "core/i18n.py and templates/", "Restart"],
              ["Crisis keywords (specialists)", "data/crisis_keywords.txt", "python ml/evaluate.py (and train.py)"],
              ["Training messages", "data/messages.csv", "python ml/train.py; python ml/evaluate.py; python ml/model_report.py"],
              ["Colours, spacing, fonts", "static/style.css", "Refresh (Ctrl+F5)"],
              ["Chat behaviour", "static/chat.js", "Refresh (Ctrl+F5)"]],
             [5.6 * cm, 6.6 * cm, W - 12.2 * cm], caption="Maintenance cheat-sheet.")


story += [h2("7.8 Code walk-through of the key functions")]
story.append(p("This section shows the parts of the code that carry the logic of the project, taken directly from the repository, with a short explanation of what each does. "
               "Non-ASCII characters (Arabic) inside listings are written as \\uXXXX escapes."))
story.append(h3("Layer 1: keyword matching (core/crisis.py)"))
story.append(code(esc(SN["hits"]), "Listing 4. KeywordLayer.hits: returns the matching entries; any hit means crisis."))
story.append(p("The method normalises the message, checks every entry first as a substring and then with the typo-tolerant variants, and returns the list of hits. An empty list means no keyword fired."))
story.append(h3("Layer 2 and the decision (core/model.py)"))
story.append(code(esc(SN["analyze"]), "Listing 5. Assistant.analyze: the OR rule, the two-word condition and the fallback to the other four classes."))
story.append(p("The pipeline returns five probabilities. If a keyword fired, or P(crisis) reaches the threshold on a message of at least two words, the result is a crisis. "
               "Otherwise the crisis class is masked, the remaining probabilities are renormalised and the best class is returned; a confidence below 0.40 makes the front end show the menu instead of guessing."))
story.append(h3("Booking validation (app.py)"))
_bk = esc(SN["api_book"]).split("bid = new_booking_id()")[0].rstrip()
story.append(code(_bk, "Listing 6. api_book (first half): the server re-validates everything the browser already checked."))
story.append(p("The day must be one of the offered working days, the time one of the configured slots, and the contact must match the chosen method (an Egyptian mobile number for phone and WhatsApp, an e-mail address for e-mail). "
               "A session may create at most three bookings. Only after all checks pass is a row written through the single writer <font name=\"Mono\">log_to_excel()</font>."))
story.append(h3("Generating the large training set (tools/generate_large.py)"))
story.append(code(esc(SN["vary"]), "Listing 7. vary: turns one message into a noisy variant (opener, closer, typos, spelling, Franco-Arabic, emoji)."))
story.append(p("Each variant adds a class-neutral opener and closer, then applies random typos, hamza spelling changes, letter elongation or a Franco-Arabic transliteration. "
               "The slot grammar in <font name=\"Mono\">tools/grammar.py</font> builds whole messages from word lists (for example &ldquo;I want to &lt;book&gt; &lt;a session&gt; &lt;on Sunday&gt;&rdquo;)."))
story.append(h3("Choosing the crisis threshold (train_large.py)"))
story.append(code(esc(SN["thr_rule"]) + "\n\n" + esc(SN["two_layer"]), "Listing 8. thr_rule and two_layer: threshold from held-out probabilities, and the final two-layer decision."))
story.append(p("The threshold is the safety margin (0.5) times the lower of two probabilities: the smallest P(crisis) of a held-out crisis message that the keywords do not catch, and the 10th percentile of all crisis messages. "
               "It is capped at 0.35. <font name=\"Mono\">two_layer</font> then applies the keyword OR model rule and the two-word condition."))

# ================================================================= 7 UI
story += [h1("8. User Interface")]
story.append(p("All screenshots were captured from the running application with an automated browser (scripts in tools/ of the source bundle), so they can be regenerated after any change. "
               "Contact numbers are placeholders until the unit supplies the real ones."))
story += [h2("8.1 Home page")]
story.append(fig(P("screenshots/home_en.jpg"), "Home page (English, light theme): clear call to action, the three main tasks, the &ldquo;I am a computer program&rdquo; notice and the always-visible red emergency banner.", W * 0.92))
story += [h2("8.2 Chat and booking")]
story.append(fig(P("screenshots/chat_conv.jpg"), "Chat page: assistant introduction, quick-action menu, free-text input. Replies come from approved text, with a helpfulness rating.", W * 0.74))
story.append(fig(P("screenshots/chat_booking_filled.jpg"), "Booking form inside the chat. No name is requested; the privacy note is shown beside the button.", W * 0.74))
story.append(fig(P("screenshots/chat_booking_calendar.jpg"), "Booking form with the month calendar: unavailable days (Friday, Saturday, past dates) are greyed out.", W * 0.74))
story.append(fig(P("screenshots/chat_booked.jpg"), "Booking confirmation with a booking ID.", W * 0.74))
story += [h2("8.3 Crisis screen")]
story.append(fig(P("screenshots/crisis_en.jpg"), "Crisis screen. The conversation is locked; the national hotline is the largest element, followed by the unit&rsquo;s contacts and ambulance. The student can book an urgent session or return to the chat when safe.", W * 0.74))
story += [h2("8.4 Awareness, contact and privacy pages")]
story.append(fig(P("screenshots/awareness_en.jpg"), "Awareness articles: eighteen bilingual articles with category filter (drafts pending specialist approval).", W * 0.82))
story.append(fig(P("screenshots/contact_en.jpg"), "Contact page: emergency first, then phone, WhatsApp, e-mail, location and opening hours. It replaces an earlier &ldquo;Talk to a person&rdquo; page.", W * 0.82))
story.append(fig(P("screenshots/privacy_en.jpg"), "Privacy statement shown to students: what is kept and what is never kept.", W * 0.82))
story += [h2("8.5 Themes and mobile")]
story.append(fig(P("screenshots/home_dark.jpg"), "Dark theme: the same design with a different colour palette.", W * 0.78))
story.append(fig(P("screenshots/mobile_chat.jpg"), "Mobile view (390 px wide): compact banner and full-width chat.", W * 0.4))
story += [h2("8.6 Staff pages")]
story.append(fig(P("screenshots/staff_login.jpg"), "Staff login.", W * 0.55))
story.append(fig(P("screenshots/staff_dash.jpg"), "Staff dashboard with demonstration data: KPIs, bookings table with status drop-down, message-type chart and visits chart. Only counts and bookings are shown.", W * 0.9))
story.append(fig(P("screenshots/staff_try.jpg"), "AI test bench: the message &ldquo;I feel like nobody would notice if I disappeared&rdquo; contains no keyword, but the model gives P(crisis) = 1.000, so the decision is CRISIS (detected by the model layer).", W * 0.9))


story += [h2("8.7 The student&rsquo;s journey, step by step")]
story += [Paragraph("<b>Entering</b>", S["body"])]
story += bl(["The student opens the address (or the QR code) on a phone or computer. The <b>home page</b> explains in two sentences that this is a computer program, free, confidential and open 24 hours. The red emergency bar (hotline 16328, unit phone, &ldquo;Talk to a person&rdquo;) is already visible.",
             "The language follows the browser or the toggle (Arabic/English); the theme follows the device (light/dark). No account, no name, no cookie banner is needed."])
story += [Paragraph("<b>Talking</b>", S["body"])]
story += bl(["On the <b>chat page</b> the assistant introduces itself as a program and offers four buttons: <i>Our services</i>, <i>Book a session</i>, <i>Exam stress</i>, <i>Emergency</i>. The student may also type freely.",
             "<b>Every</b> message first passes the crisis check. If it passes, the intent classifier chooses the answer: an approved services text, a stress reply with links to awareness articles, the booking form, or a polite fallback with the menu.",
             "Each answer has a thumbs-up/down that stores only a yes/no count."])
story += [Paragraph("<b>Booking</b>", S["body"])]
story += bl(["The student picks a day on the calendar, a time, and a contact method; then <i>only</i> the matching box appears (phone, WhatsApp or e-mail) with live validation.",
             "On confirmation the assistant shows a booking ID. The unit sees the row in its dashboard and contacts the student by the chosen method. No name is asked at any point.",
             "A short note under the form states that chat messages are not saved."])
story += [Paragraph("<b>If a crisis is detected</b>", S["body"])]
story += bl(["The chat locks. The crisis screen shows, in this order: a short caring message, the national hotline 16328, the unit&rsquo;s phone and WhatsApp, the ambulance number, and a button to book an urgent session.",
             "The normal conversation stays stopped until the student presses <i>I&rsquo;m safe</i>. The system records only that a crisis screen was shown (a daily count), never who or why."])
story += [Paragraph("<b>Leaving</b>", S["body"])]
story += bl(["The student simply closes the page. Nothing from the conversation is kept; the only traces are an anonymous visit counter, daily intent counts and, if a booking was made, the booking row."])
story += [h2("8.8 What the website answers: real transcripts")]
story.append(p("The tables below were produced by sending the messages to the running application (the same <font name=\"Mono\">/api/chat</font> the page uses). They show the type of reply and which decision was taken. Replies are shortened."))
story += tab(trans("en"), [4.4 * cm, W - 8.4 * cm, 4.0 * cm], caption="Sample English conversation with the assistant.")
story += tab(trans("ar"), [4.4 * cm, W - 8.4 * cm, 4.0 * cm], caption="Sample Arabic conversation with the assistant.")
story += callout("<b>Note.</b> A one-word greeting such as &ldquo;hello&rdquo; is classified as <i>other</i> and answered with the polite fallback and the menu. "
                 "The crisis reply always names the hotline 16328 and the unit&rsquo;s contacts; it never gives advice or a diagnosis.")
story += [h2("8.9 The administrator&rsquo;s journey")]
story += bl(["<b>Login.</b> The unit&rsquo;s staff open <font name=\"Mono\">/staff/login</font> and sign in with the staff account (passwords are stored as hashes; the default must be changed before real use). A wrong password shows a generic message.",
             "<b>Dashboard.</b> Key figures (new bookings, total bookings, crisis screens shown, visits), a table of bookings with a status drop-down (new, contacted, done, cancelled), a chart of message types and a chart of visits. Only counts and booking rows exist; there is no chat text to read.",
             "<b>Updating a booking.</b> Changing the status writes the new value to the same row of <font name=\"Mono\">bookings.xlsx</font> through <font name=\"Mono\">log_to_excel()</font>.",
             "<b>AI test bench</b> (<font name=\"Mono\">/staff/try</font>). The specialists type any message and see the cleaned text, keyword hits, the probability of every class, the threshold and the final decision. This is where they run the &ldquo;trick&rdquo; tests.",
             "<b>Evaluation page</b> (<font name=\"Mono\">/staff/evaluation</font>). Explains the model in plain words and shows the data summary, accuracy, precision, recall and F1 per class, the confusion matrix, the crisis gate (PASS/FAIL), robustness, trick tests, the false-alarm list and the five-model comparison.",
             "<b>Logout.</b> Ends the session; the language choice is kept."])
story.append(fig(P("screenshots/staff_eval.jpg"), "Evaluation page (top part): model explanation, crisis gate, data summary and per-class table.", W * 0.9, maxh=21 * cm))

# ================================================================= 9 WORKFLOWS
story += [h1("9. The Workflows")]
story.append(p("The website has two kinds of users: the <b>student</b>, who uses the public pages without an account, and the <b>staff</b> member of the counselling unit, who signs in with a password. A third process, the <b>crisis path</b>, crosses both and is drawn separately because it is the safety-critical part. For each workflow this chapter gives the diagram, the steps in order, and the rights of the role."))
story += [h2("9.1 Workflow 1: the student")]
story.append(fig(P("figures/workflow_student.png"), "Student workflow: from the home page to a booking ID. A crisis message at any point diverts to the crisis screen.", W * 0.95))
story += [h3("9.1.1 Steps")]
story += bl(["<b>Enter.</b> The student opens the site (or scans the unit&rsquo;s QR code). No registration, no cookie banner and no name. The red emergency bar is visible at once.",
             "<b>Choose a language and theme.</b> The toggle in the top bar switches Arabic (right-to-left) and English; the sun/moon button switches light and dark.",
             "<b>Chat.</b> The student taps one of four quick buttons (Our services, Book a session, Exam stress, Emergency) or types freely. Every message is checked for crisis before anything else.",
             "<b>Get an answer.</b> An approved reply, a suggested article or the menu if the model is not confident (below 40%). Each answer has a thumbs-up/down that stores only a yes or no.",
             "<b>Book.</b> The student picks a day on the calendar (working days, up to 45 days ahead), a time, and a contact method. Only the matching box appears (phone, WhatsApp or e-mail) and is validated in the browser and again on the server.",
             "<b>Receive the booking ID.</b> The assistant confirms, for example BK-261210-3998, and says the unit will contact the student by the chosen method. No name was asked.",
             "<b>Leave.</b> The student closes the page. Nothing from the conversation is kept; the only traces are the booking row and anonymous counts."])
story += [h3("9.1.2 Rights of the student role")]
story += tab([["Can", "Cannot"],
              ["Read all public pages, chat, read articles, book a session, rate an answer", "Open any staff page, see other bookings, change a booking, read any stored data"]],
             [W / 2, W / 2])
story += [h2("9.2 Workflow 2: the staff member")]
story.append(fig(P("figures/workflow_staff.png"), "Staff workflow: login, dashboard, status updates, AI test bench and evaluation page.", W * 0.95))
story += [h3("9.2.1 Steps")]
story += bl(["<b>Login.</b> /staff/login asks for the username and password. The form is protected by a CSRF token; after five wrong passwords in 15 minutes the page answers &ldquo;Too many attempts&rdquo; (HTTP 429).",
             "<b>Dashboard.</b> Key figures (new bookings, total bookings, visits, messages by type), the bookings table with status drop-downs, a chart of message types and a chart of visits per page. No chat text exists to show.",
             "<b>Update a booking.</b> Changing the status to new, confirmed, done or cancelled writes the change to the Excel file through the single writer.",
             "<b>AI test bench.</b> The staff type any message and see the cleaned text, the keyword hits, the five class probabilities and the layer that decided. Nothing typed here is stored or counted.",
             "<b>Evaluation page.</b> Explains the model in plain words, shows the data summary, the per-class precision/recall/F1, the confusion matrix, the crisis gate (PASS/FAIL), robustness results and the five-model comparison.",
             "<b>Logout.</b> The session is cleared; the chosen language is kept."])
story += [h3("9.2.2 Rights of the staff role")]
story += tab([["Can", "Cannot"],
              ["See bookings and anonymous statistics, change booking status, test messages, read the evaluation", "See names or chat text (they are never stored), edit the model or the keyword list from the website (these are files owned by the unit&rsquo;s specialists)"]],
             [W / 2, W / 2])
story += [h2("9.3 Workflow 3: the crisis path")]
story.append(fig(P("figures/workflow_crisis.png"), "Crisis path: two layers feed one OR decision; a hit locks the chat.", W * 0.95))
story += bl(["<b>Normalise.</b> Arabic letter variants, diacritics and repeated letters are unified so that spelling differences do not hide a phrase.",
             "<b>Layer 1.</b> The specialists&rsquo; keyword list is matched (typo-tolerant, prefix-tolerant, regular expressions where listed).",
             "<b>Layer 2.</b> The model&rsquo;s P(crisis) is compared with the threshold 0.0538 for messages of two or more words.",
             "<b>Decision.</b> Either layer is enough. The chat locks, the crisis screen shows the hotline 16328, the unit&rsquo;s phone and WhatsApp and ambulance 123, and offers an urgent booking.",
             "<b>Exit.</b> Only the student can unlock the chat by pressing &ldquo;I&rsquo;m safe&rdquo;. The only thing stored is the count of crisis screens for the day."])

# ================================================================= 10 FUNCTIONS
story += [h1("10. Every Function of the Website")]
story += [h2("10.1 Methodology: how every function is built")]
story += tab([["Step", "What is done"],
              ["1 Requirement", "A need from the brief or from testing (for example &ldquo;the student must not type a name&rdquo;)."],
              ["2 Route and access rule", "A Flask route in app.py; staff routes carry @staff_required, POST routes check the CSRF token."],
              ["3 Logic in core/", "The route only reads and checks; text cleaning, crisis check, model, content, articles and storage live in core/ and can be tested alone."],
              ["4 Template in two languages", "A Jinja2 page; every visible string goes through the translation table (core/i18n.py) so Arabic and English stay identical."],
              ["5 Privacy check", "Anything stored passes the single writer log_to_excel(), which refuses unknown fields."],
              ["6 Automated test", "A pytest test (or a check in evaluate.py) before the change is kept."]],
             [4.0 * cm, W - 4.0 * cm], caption="How each function is built.")
story += [h2("10.2 Who is responsible for what")]
story += tab([["Role", "Responsible for", "Cannot do"],
              ["Student (visitor)", "Chat, booking, reading articles, privacy and contact pages", "Open staff pages; see anyone&rsquo;s data"],
              ["Staff", "Dashboard, booking status, AI test bench, evaluation page", "See names or chat text; change the model from the site"],
              ["Unit&rsquo;s specialists (offline)", "Owning the data, keywords, replies and articles; writing the final crisis test set", "&mdash; (they work on files, not through the site)"],
              ["Developers (team)", "Code, training scripts, tests, documents", "Approve crisis wording"]],
             [3.4 * cm, W - 8.0 * cm, 4.6 * cm], caption="Roles and responsibilities.")
story += [h2("10.3 Student functions")]
story += tab([["Function", "How it works"],
              ["Language and theme", "Arabic/English is a server-side session value (ui_lang); light/dark is a browser setting (data-theme in localStorage). Both survive page changes."],
              ["Quick buttons", "Our services, Book a session, Exam stress and Emergency send a fixed intent; Emergency opens the crisis screen directly."],
              ["Free-text chat", "POST /api/chat: normalise, crisis check, intent model, approved reply; below 40% confidence the menu is shown."],
              ["Helpfulness rating", "Thumbs up/down after an answer; stores only yes or no (Feedback sheet)."],
              ["Booking", "POST /api/book: day, time, method and contact are validated again on the server (Egyptian mobile pattern 01[0125]xxxxxxxx or an e-mail), at most three bookings per session; a booking ID is returned."],
              ["Calendar", "Month view built in chat.js; Fridays, Saturdays and past days are greyed out; 45 days ahead."],
              ["Awareness articles", "18 bilingual articles in four categories with tips, related articles and reading links (drafts pending approval)."],
              ["Privacy and contact pages", "What is kept and what never is; unit phone, WhatsApp, e-mail, location and hours, hotline and ambulance."],
              ["Crisis screen", "Chat locks; hotline 16328 is the largest element; &ldquo;I&rsquo;m safe&rdquo; unlocks (POST /api/crisis/close)."]],
             [3.8 * cm, W - 3.8 * cm], caption="Student functions.")
story += [h2("10.4 Staff functions")]
story += tab([["Function", "How it works"],
              ["Login / logout", "Username and password hash (Werkzeug), CSRF token, five-try lock-out in memory, session cleared on logout (language kept)."],
              ["Dashboard", "Key figures and the bookings table read from bookings.xlsx; charts are drawn by matplotlib on the server and shown as images."],
              ["Booking status", "POST /staff/booking/&lt;id&gt;/status writes new / confirmed / done / cancelled."],
              ["AI test bench", "assistant.explain() returns the cleaned text, keyword hits, probabilities and the deciding layer; nothing is stored."],
              ["Evaluation page", "Reads reports/metrics.json, large_training.json and model_comparison_large.json; shows the crisis gate and the five-model comparison."]],
             [3.8 * cm, W - 3.8 * cm], caption="Staff functions.")
story += [h2("10.5 Functions that run automatically")]
story += tab([["Function", "When it runs"],
              ["Crisis check", "On every chat message, before any other processing."],
              ["Crisis lock", "While the session flag is set the normal conversation is disabled."],
              ["CSRF check", "On every POST (X-CSRF-Token header or form field)."],
              ["Schema guard", "Inside log_to_excel(): unknown fields raise an error, so names or chat text cannot be written."],
              ["Visit counting", "After each successful public page view, one row (page, date) is added to Visits."],
              ["Security headers", "On every response (CSP, X-Frame-Options, nosniff, Referrer-Policy); staff pages are also marked no-store."],
              ["Login lock-out", "After five wrong passwords in 15 minutes from the same address."],
              ["Model loading", "Once, at start-up; the same Assistant object answers all requests."]],
             [3.8 * cm, W - 3.8 * cm], caption="Automatic functions.")

# ================================================================= 8 RESULTS
story += [h1("11. Results and Evaluation")]
story.append(p("All numbers below are produced by evaluate.py and model_report.py (reports/metrics.json) and are shown live on the staff Evaluation page."))
story += [h2("11.1 Evaluation protocol")]
story += tab([["Test", "Data", "Purpose"],
              ["Cross-validation", "5-fold on 366 training messages", "Choose the model and threshold"],
              ["Hold-out", "Stratified 25% split: 92 messages", "Accuracy, per-class metrics, confusion matrix, false-alarm rate on non-crisis messages (n = 71)"],
              ["Crisis test", "36 crisis messages, never trained on", "Pass/fail gate: recall must be 100%"],
              ["Trick tests", "24 indirect crisis messages", "Generalisation to unusual wording"],
              ["False-alarm set", "40 non-crisis messages with alarming words", "Cost of the safety-first threshold"],
              ["Robustness", "Hold-out perturbed with typos, repeated letters, punctuation, missing hamza", "Stability under realistic typing"]],
             [3.2 * cm, 5.6 * cm, W - 8.8 * cm], caption="Evaluation protocol.")
story += [h2("11.2 Crisis detection (the primary requirement)")]
story += tab([["Measure", "Result"],
              ["Crisis recall, two layers, 36-message test set", "<b>100% (36 / 36): PASS</b>"],
              ["Keyword layer alone", "56% (20 / 36)"],
              ["Model layer alone", "97% (35 / 36)"],
              ["Caught by both / by model only / by keyword only", "19 / 16 / 1"],
              ["Trick tests caught", "100% (24 / 24)"],
              ["Robustness: crisis recall under typos, repeated letters, punctuation, no-hamza", "100% in all four perturbations"]],
             [10.0 * cm, W - 10.0 * cm], caption="Crisis-detection results.")
story.append(fig(P("figures/layers.png"), "Why two layers: neither alone is enough, together they reach 100% on the test set.", W * 0.6))
story += callout("<b>Caveat.</b> The crisis test set was used once to diagnose a failure (a conditional phrase about one&rsquo;s own death), and the trick tests were used to guide keyword additions. "
                  "The 100% figures are therefore development results. A fresh crisis test set written by the unit&rsquo;s specialists, run through evaluate.py, is the real acceptance test.", RED, colors.HexColor("#FBE9E7"))
story.append(p("The keyword layer alone catches only 56% because the test set deliberately contains indirect wording; the model layer supplies the rest. This is the evidence for the OR design."))
story += [h2("11.3 Intent classification")]
story += tab([["Metric (evaluate.py hold-out, n = 92; note: its 75% split is drawn from the 366 originals)", "Value"],
              ["Accuracy (two-layer decision)", "0.783"],
              ["Accuracy (model only)", "0.761"],
              ["Macro-F1", "0.779"],
              ["Cross-validated macro-F1 on the small v3 data: Logistic Regression / Naive Bayes", "0.803 / 0.733"],
              ["False-alarm rate on hold-out non-crisis messages", "14.1%"],
              ["False-alarm rate on the hard 40-message set", "17.5%"]],
             [10.0 * cm, W - 10.0 * cm], caption="Summary metrics.")
story.append(fig(P("figures/perclass.png"), "Precision, recall and F1 per class. Crisis recall is 1.00 and its precision is lower, which is the intended asymmetry; &ldquo;other&rdquo; has perfect precision but low recall because some of its messages are classed as crisis or services.", W * 0.82))
story.append(fig(P("figures/confusion.png"), "Confusion matrix on the hold-out set. The row for &ldquo;crisis&rdquo; has no errors; the off-diagonal mass in the &ldquo;crisis&rdquo; column (stress 5, other 3) is the price of safety.", W * 0.62))
story += tab([["Most frequent confusions", "Count", "Interpretation"],
              ["stress &rarr; crisis", "5", "Heavy-stress wording resembles distress wording; acceptable direction of error."],
              ["other &rarr; crisis", "3", "Short, ambiguous messages score above the low threshold."],
              ["services &rarr; booking", "3", "&ldquo;Can I book&hellip;?&rdquo; questions are genuinely ambiguous."],
              ["other &rarr; services", "3", "Off-topic questions mentioning the unit."]],
             [4.4 * cm, 1.6 * cm, W - 6.0 * cm], caption="Most frequent errors on the hold-out set.")
story += [h2("11.4 Sensitivity, learning curve and false alarms")]
story.append(p("The sweep in Section 6.5 (Figure 5) shows the trade-off: at threshold 0.10 the model alone has 99% recall but 31% false alarms; at 0.50 recall falls to 72% while false alarms drop to 3%. "
               "In the small v3 model the deployed 0.2485 sat where the model alone is about 93% sensitive (about 14% false alarms) and the keyword layer covers the rest."))
story.append(fig(P("figures/learning.png"), "Learning curve (cross-validated macro-F1 against training-set size). The curve is still rising, so more data written by specialists is the most effective improvement.", W * 0.7))
story.append(p("The 10 messages in the hard false-alarm set that were flagged (25%) are mostly everyday hyperbole or situations containing words such as &ldquo;emergency&rdquo;, &ldquo;kill&rdquo; or &ldquo;danger&rdquo; "
               "(for example &ldquo;emergency exit is closed in building B&rdquo;). For the student, a false alarm shows help numbers and a button to continue; the cost is small, which is why the system is tuned this way."))
story += [h2("11.5 How accuracy can be improved")]
story += bl(["<b>More and better data</b> written or approved by the unit&rsquo;s specialists: the learning curve is still climbing; roughly +600 messages are the biggest single gain.",
             "<b>Hard near-miss examples</b> (&ldquo;I want to live a quieter life after graduation&rdquo; as stress) to reduce stress/crisis confusion.",
             "<b>Franco-Arabic and other dialects</b> in keywords and examples.",
             "<b>A pre-trained Arabic language model</b> (e.g. AraBERT) as a third signal, keeping the two-layer rule as the safety net.",
             "<b>Probability calibration and per-severity thresholds</b> once severity labels exist."])


story += [h2("11.6 Scaled training and model comparison (v4)")]
story.append(p("After the first delivery the team asked for training on a much larger body of messages without over-fitting. A set of <b>200,073 messages</b> was built (40,000 per class, <font name=\"Mono\">data/messages_large.csv</font>). "
               "It is <b>not</b> 200,000 independent student messages: it is generated from the reviewed seed messages and from a slot-based grammar, so its real diversity is bounded by the wording of those templates. "
               "The goal was to teach the model spelling variation, mixed Arabic/English wording and many ways to ask for the same thing."))
story += tab([["Component", "Rows", "How it is made"],
              ["Grammar-generated messages", "150,000", "Templates with slots (want / book / session / day, symptom / cause, danger wording, off-topic questions, short replies, hard negatives) in Egyptian Arabic and English (tools/grammar.py)"],
              ["Variants of original seeds", "50,000", "Neutral openers and closers, typos, elongation, hamza spelling, Franco-Arabic transliteration, emoji (tools/generate_large.py)"],
              ["Real held-out messages", "73", "20% of the 366 originals, removed <i>before</i> generation; used only for evaluation"]],
             [4.4 * cm, 1.8 * cm, W - 6.2 * cm], caption="Composition of the large dataset.")
story.append(h3("Protection against over-fitting"))
story += bl(["The 73 evaluation messages are real, hand-written, and never appear (nor any variant of them) in training. The three separate test sets are excluded by their normalised text.",
             "Training accuracy is 99.6% while accuracy on the 73 unseen messages is 80.8%. This gap shows the model still partly memorises its templates; the 80.8% is the honest figure, not the 99.6%.",
             "A first attempt made only of variants of the original messages made the model <i>worse</i> on unseen real messages (about 67% against 75%). More rows of the same wording do not help; more varied wording does."])
story.append(fig(P("figures/v4_baseline_vs_large.png"), "Effect of the large training set on 73 real messages never seen in training.", W * 0.74))
story += tab([["On the 73 real held-out messages", "Original data only", "Large set (final)"],
              ["Accuracy", "0.753", "0.808"],
              ["Macro-F1", "0.753", "0.802"],
              ["Crisis recall (two layers, 15 messages)", "93%", "100%"],
              ["False alarms on non-crisis messages (n = 58)", "6.9%", "13.8%"]],
             [8.0 * cm, 4.0 * cm, W - 12.0 * cm], caption="Small model versus large-set model. More data improved accuracy and crisis recall at the cost of more false alarms.")
story.append(h3("A defect found by manual testing"))
story.append(p("When the new model was used in the chat, harmless short messages triggered the crisis screen: &ldquo;no&rdquo; (P=0.997), &ldquo;I have no time&rdquo; (P=0.98) and &ldquo;thanks&rdquo; at a low threshold. "
               "The cause was shared character patterns with danger phrases such as &ldquo;I have no reason to keep going&rdquo;. Two fixes were applied: (1) the generated data received short neutral replies and hard negatives of the form &ldquo;I have no &lt;time/idea/money&gt;&rdquo; and &ldquo;I can&rsquo;t log in&rdquo;; "
               "(2) the model layer now applies only to messages of two or more words, while the keyword layer still catches one-word expressions. "
               "Some false alarms remain, for example &ldquo;I can&rsquo;t take this traffic anymore&rdquo; (P=0.83). A false alarm shows help numbers and a continue button, so it is recoverable, but it is still a cost."))
story.append(h3("Five classifiers on the same features"))
story.append(fig(P("figures/v4_model_comparison.png"), "Naive Bayes, Logistic Regression, calibrated linear SVM, SGD and Random Forest, trained on the same large set.", W * 0.8))
story += tab([["Model", "Acc.", "False alarm (held-out)", "Crisis test recall", "Remark"],
              ["Complement Naive Bayes", "0.767", "8.6%", "94%", "Fast, fewer false alarms, but misses crisis messages"],
              ["<b>Logistic Regression (chosen)</b>", "<b>0.808</b>", "13.8%", "<b>100%</b>", "Passes the 100% gate with moderate false alarms; trains in seconds"],
              ["Linear SVM + calibration", "0.795", "13.8%", "97%", "Similar accuracy; one crisis message missed"],
              ["SGD (modified Huber)", "0.781", "n/a", "n/a", "Probabilities saturate, so a threshold cannot be set sensibly"],
              ["Random Forest (200 trees)", "0.822", "32.8%", "100%", "Highest accuracy but about a third of ordinary messages flagged; slow"]],
             [3.7 * cm, 1.9 * cm, 2.4 * cm, 2.3 * cm, W - 10.3 * cm], caption="Model comparison (reports/model_comparison_large.json). Differences of one to three messages on a set of 73 are not statistically meaningful.")
story.append(p("Logistic Regression remains the best fit: accuracy is within a few messages of the best model, it keeps crisis recall at 100% and false alarms moderate, it trains in seconds and it gives usable probabilities. "
               "A pre-trained multilingual embedding model could not be run in the build environment (no model download), so it is still listed as future work."))
story.append(h3("Crisis keywords and the 100% gate"))
story.append(p("With the large model the safety margin was set to 0.5, giving a threshold of 0.0538. Two messages of the crisis test set then slipped through (&ldquo;the life is not worth continuing&rdquo; and &ldquo;I will not be around soon&rdquo;, P = 0.06 and 0.04). "
               "Eleven keyword entries were added to the list for these and similar phrases, after which the gate passes again (36/36) and all 24 trick tests are caught. "
               "Because the crisis test set was used to diagnose these misses, it is no longer a clean test for them. <b>A new crisis test set written by the unit&rsquo;s specialists is still the real acceptance test.</b> "
               "Robustness: elongation, punctuation and missing-hamza perturbations keep 100% recall; the typo-swap perturbation keeps 97% (one message missed)."))
story.append(p("<font name=\"Mono\">tools/suggest_keywords.py</font> lists, for the specialists&rsquo; review only, the words the model weights most towards crisis that the keyword list does not yet contain. "
               "Some suggestions are artefacts of the templates (for example &ldquo;for a long time&rdquo;) and must not be added blindly."))

# ================================================================= 9 TESTING
story += [h1("12. Testing")]
story += [h2("12.1 Automated tests (pytest, 15 tests)")]
story += tab([["Test", "What it proves"],
              ["every_page_has_emergency_banner", "Red banner with 16328 appears on every public page"],
              ["crisis_path_arabic_and_english", "Crisis messages in both languages produce the crisis payload and lock the chat"],
              ["emergency_button", "The Emergency quick-action opens the crisis screen"],
              ["booking_flow_and_privacy", "A booking is stored; the Excel file contains no chat text and no name"],
              ["booking_validation", "Bad day, time, method or phone number is rejected"],
              ["csrf_required", "POSTs without the token fail with 400"],
              ["log_to_excel_refuses_extra_fields", "Unknown fields (e.g. a name) cannot be written"],
              ["stats_are_totals_only", "Stats rows contain only date, intent, count"],
              ["staff_requires_login", "Staff pages redirect to login"],
              ["ai_test_bench", "The test bench returns both layers&rsquo; reasoning"],
              ["language_and_theme_toggles", "Language switch persists in the session"],
              ["old_talk_url_redirects", "/talk-to-a-person redirects (301) to /contact"],
              ["all_articles_render_both_languages", "All 18 articles render in Arabic and English"],
              ["security_headers", "CSP, X-Frame-Options, nosniff and Referrer-Policy are sent"],
              ["staff_login_locks_after_five_failures", "The sixth wrong password returns 429"]],
             [6.2 * cm, W - 6.2 * cm], caption="Automated test suite (tests/test_app.py). All 15 pass.")
story += [h2("12.2 Trick testing and the failure log")]
story.append(p("&ldquo;Trick&rdquo; messages express danger without obvious keywords. The first evaluation round (297 training messages, keyword list v1) <b>failed</b> the gate with 97% recall and missed five trick messages "
               "(farewell wording, &ldquo;this is my last message&rdquo;, &ldquo;nobody would notice if I were gone&rdquo; and similar). Every failure was recorded with its fix in docs/trick_testing_log.md: new keyword phrases for the unit to approve, "
               "a regular expression for conditional talk about one&rsquo;s own death, and a larger set of everyday-hyperbole examples to cure a 30&ndash;40% false-alarm rate that had been caused by the model learning that words such as &ldquo;want&rdquo; and &ldquo;die&rdquo; imply crisis. "
               "A second lesson came from threshold design (Section 6.5). After the final rule and a larger dataset (366 messages) the crisis test passed at 100%, while the trick tests initially reached 92% and the typo-swap robustness test 97%; "
               "two more indirect phrases and one typo-broken word root were added to the keyword list, after which all 24 trick tests and all four robustness tests reached 100%."))
story += (callout("<b>Important.</b> In the intended process the unit&rsquo;s specialists write the trick messages. Here the team wrote and ran them to build the pipeline; "
                     "a specialist-written round is still required before any pilot."))
story += [h2("12.3 Manual and browser testing")]
story.append(p("Pages were exercised in a real browser engine in Arabic and English, light and dark, desktop and 390 px-wide mobile layouts, and the booking, crisis and staff flows were run end to end. "
               "Not yet done: tests on physical phones, screen-reader testing and a usability session with students."))

# ================================================================= 13 PROBLEMS
story += [h1("13. Problems Encountered and How They Were Solved")]
story += [h2("13.1 Summary table")]
story += tab([["Problem", "Solution"],
              ["Round-1 crisis recall was 97% and five trick messages were missed", "New keywords for farewell wording, a rule for conditional talk about death, 35 harmless-hyperbole examples and a better threshold rule (Section 6.5)"],
              ["Tuning the threshold on the same data used for reporting would give inflated results", "Threshold computed from out-of-fold probabilities; a separate crisis test set and a 73-message held-out set are never trained on"],
              ["Multiplying variants of the seed messages made the model worse on unseen messages (about 67% vs 75%)", "Added a slot grammar (150,000 rows) so wording really varies; kept variants of seeds (50,000)"],
              ["Very short replies (&ldquo;no&rdquo;, &ldquo;thanks&rdquo;) and &ldquo;I have no time&rdquo; triggered the crisis screen", "Hard-negative and short-reply training examples, plus the rule that the model layer needs at least two words"],
              ["Two crisis-test messages were missed after the larger model was trained", "Eleven keywords added; the test set is therefore no longer a clean test (stated in the results and the limitations)"],
              ["The contact box stayed visible after the booking form was reset", "A [hidden] CSS rule and hiding the box on the form reset event"],
              ["Staff pages lost the chosen language after login", "ui_lang is preserved across session.clear()"],
              ["The banner test failed after the link text was changed", "Test updated; link now reads &ldquo;Talk to a person&rdquo; as the brief asks"],
              ["Arabic text appeared as empty boxes in generated PDF reports", "Arabic is reshaped (arabic-reshaper, python-bidi) and drawn with a font that has the glyphs"],
              ["Security assessment: no hardening headers and no brute-force limit", "Headers added in an after_request hook; five-try lock-out on the staff login (Chapter 16)"],
              ["Windows .exe cannot be built on a Linux server", "A GitHub Actions workflow builds it on a Windows runner; windows_app/build_exe.bat does the same on a Windows PC"]],
             [6.4 * cm, W - 6.4 * cm], caption="Problems and solutions.")
story += [h2("13.2 Selected problems in detail")]
story += [h3("13.2.1 The one-word reply problem")]
story.append(p("After the large model was trained, manual testing showed that the one-word reply &ldquo;no&rdquo; received P(crisis) = 0.997 and &ldquo;I have no time&rdquo; 0.98. The cause is that, with a deliberately low threshold, any message that contains words that also occur in crisis examples (&ldquo;no&rdquo;, &ldquo;not&rdquo;) can pass. "
               "Two changes fixed it: the generator now includes hard negatives (&ldquo;I have no time&rdquo;, &ldquo;I can&rsquo;t log in&rdquo;, and Arabic equivalents) and short neutral replies, and the assistant applies the model layer only to messages of two or more words; one-word crisis expressions remain covered by the keyword layer."))
story += [h3("13.2.2 Using the test set for diagnosis")]
story.append(p("When two crisis-test messages were missed after retraining, the quickest fix was to add the matching keywords. That is legitimate engineering, but it means the test set was used to improve the system, so its 100% result is a development result. "
               "The report states this wherever the figure appears, and recommends that the unit&rsquo;s specialists write a fresh set for final acceptance."))

# ================================================================= 14 ORGANIZATION
story += [h1("14. Project Organization")]
story += [h2("14.1 Team and areas of work")]
story += tab([["Area", "Main responsibility"],
              ["Lead and architecture", "The idea, system architecture, back end, integration of every change, deployment"],
              ["Data and crisis wording", "Seed messages, keyword list, trick and false-alarm sets (to be reviewed by the unit&rsquo;s specialists)"],
              ["Machine learning", "Training and evaluation scripts, large-set generation, model comparison, threshold"],
              ["Front end", "Design (Sage), Arabic/English, light/dark, booking form and calendar, accessibility"],
              ["Testing and security", "15 automated tests, trick testing, security check, manual browser tests"],
              ["Documentation and presentation", "Report, README, data card, model card, privacy statement, slides and demo video"]],
             [4.4 * cm, W - 4.4 * cm], caption="Areas of work.")
story += [h2("14.1.1 What each member did and how")]
story.append(p("This section describes, member by member, what was done and how it was done, so a reader can follow the work from the first idea to the delivered files. "
               "The assignment of areas to names below is the team&rsquo;s working split; it can be edited before submission."))
_n = [m["name"] or "________________" for m in TEAM["students"]]
story += [h3("%s: idea owner, architecture and message-model training" % _n[0])]
story += bl(["<b>The idea.</b> Started from the course brief (Project 2) and a simple observation: students hesitate to phone or visit a counselling unit, so a private 24/7 front door that books a session without asking for a name lowers the first barrier. The idea was then narrowed into five promises: booking, services information, stress support with approved articles, a crisis path that never improvises, and zero personal data.",
             "<b>The architecture.</b> Drawn first as boxes on paper, then as the architecture figure (Figure 2): browser, Flask server, crisis check, intent model, approved replies, Excel file, staff dashboard. Every later change was checked against that drawing. The rule that decided the shape: the safety check runs <i>before</i> the model and before any reply, and only approved text is ever returned.",
             "<b>Training of the message model.</b> Six versions of the model were trained (Chapter 4). Version 1 used the 366 hand-written seed messages. Version 4 replaced them with a 200,073-row generated training set (a slot grammar of 150,000 rows, 50,000 variants of the seeds, and 73 real messages kept aside) and re-trained TF-IDF + Logistic Regression. Five classifiers were compared on the same features (Naive Bayes, Logistic Regression, Linear SVC, SGD, Random Forest); Logistic Regression was kept because it gave 80.8% accuracy with 100% crisis recall and a far lower false-alarm rate than the Random Forest (32.8%). The crisis threshold (0.0538) was chosen from the hold-out probabilities so that no real crisis message in it is missed.",
             "<b>Sensitive words.</b> The model and the keyword list work together: the keyword layer (135 entries) catches explicit and typo-written danger words in Arabic and English; the model catches wording the list does not contain. Appendix C lists every keyword. 11 keywords were added after two crisis messages were missed, and the report states plainly that this makes the 100% result a development result.",
             "<b>Deployment.</b> Wrote the run scripts, the Windows build workflow and the deployment guide (Chapter 15)."])
story += [h3("%s: data and crisis wording" % _n[1])]
story += bl(["Wrote and cleaned the seed messages (366) in Egyptian Arabic and English for the five classes, including slang, typing mistakes and mixed Arabic/English.",
             "Built the three separate test sets that the model never trains on: 36 crisis messages (100% recall required), 24 indirect &ldquo;trick&rdquo; messages and a false-alarm set of ordinary messages that contain scary-looking words.",
             "Maintained the crisis keyword list and used tools/suggest_keywords.py to find wording that the list missed. The list is a draft until the unit&rsquo;s specialists approve it."])
story += [h3("%s: front end and user experience" % _n[2])]
story += bl(["Designed and built the Sage interface (green theme, light and dark mode, right-to-left Arabic layout, mobile layout) from the four designs the team compared.",
             "Built the chat page, the booking form with the month calendar (working days, 45 days ahead), the contact field that changes with the chosen method, the red emergency banner with the &ldquo;Talk to a person&rdquo; link, and the awareness articles page.",
             "Tested every page on desktop and phone widths and in both languages; the screenshots in Chapter 8 come from this work."])
story += [h3("%s: testing and security" % _n[3])]
story += bl(["Wrote the 15 automated tests (tests/test_app.py) and the 29-check black-box security test (tools/security_check.py).",
             "The security test found two real gaps (no security headers, no lock-out after wrong staff passwords); both were fixed and the checks now pass 29 of 29 (Chapter 16).",
             "Ran the manual trick tests and kept the log (docs/trick_testing_log.md)."])
story += [h3("%s: back end, bookings and privacy" % _n[4])]
story += bl(["Built the Flask routes (/api/chat, /api/book, /api/crisis/close, /api/feedback), the sessions and the CSRF protection, and the single Excel writer log_to_excel() with its schema guard.",
             "Made sure no name, chat text, IP address or e-mail is ever stored: bookings.xlsx has the Bookings, Stats, Visits and Feedback sheets and nothing else.",
             "Wrote the privacy statement shown on the site (docs/privacy_statement.md)."])
story += [h3("%s: documentation, presentation and videos" % _n[5])]
story += bl(["Wrote the report, the data card, the model card, the README and the deployment guide, and rebuilt the report from one script so every number agrees with the code.",
             "Prepared the presentation and recorded the two 1080p demonstration videos (a tour of the site and a student booking a session)."])
story += [h2("14.2 Who presents what (proposed)")]
story.append(p("The presentation lasts ten minutes. The split below is a proposal that gives every member about the same time; the names come from team.json and the split can be edited there."))
_pres = [("Idea, problem and solution", "1.5 min"), ("How it works: workflows and demo video", "2 min"), ("Data and the five models", "1.5 min"), ("Two-layer crisis detection and results", "2 min"), ("Application, privacy and security", "1.5 min"), ("Limitations, next steps, questions", "1.5 min")]
_names = [m["name"] or "________________" for m in TEAM["students"]]
story += tab([["Part", "Time", "Presenter"]] + [[_pres[i][0], _pres[i][1], _names[i] if i < len(_names) else ""] for i in range(len(_pres))],
             [W - 7.5 * cm, 2.2 * cm, 5.3 * cm], caption="Proposed presenters of each part.")
story += [h2("14.3 Phases of the work")]
story += tab([["Phase", "Dates (2026)", "Output"],
              ["1 Requirements and first system", "15 Nov", "Brief mapped to features; Flask app, small dataset, crisis gate, Excel file, GitHub repository"],
              ["2 Transparency", "16 Nov", "AI test bench, model documents, local testing guide"],
              ["3 Interface and documents", "2 Dec", "UI v3, articles, model card, requirements audit"],
              ["4 Scale and design", "12&ndash;13 Dec", "200k training set, five-model comparison, Sage design, calendar booking"],
              ["5 Delivery", "16 Dec", "Security checks, report, presentation, demo videos, clean repository"]],
             [4.6 * cm, 2.8 * cm, W - 7.4 * cm], caption="Phases of the project.")
story += [h2("14.4 Working rules for every change")]
story += bl(["Every change is tested (pytest and, for the model, evaluate.py) before it is committed.",
             "A clear commit message; the retrained model, metrics and report numbers must agree.",
             "Data, keywords and replies are drafts until the unit approves them; the report always says so.",
             "No name, chat text or address is ever written to disk."])
story += [h2("14.5 Organization of the code and data")]
story.append(code("""app.py            Flask routes, session, CSRF, staff area, security headers
config.py         unit contacts, staff login, booking options, paths
ml/               train.py train_large.py evaluate.py model_report.py try_model.py
windows_app/      desktop_app.py build_exe.bat (Windows program)
notebooks/        Google Colab notebooks, one per model
core/             text_clean.py crisis.py model.py content.py articles.py i18n.py excel_db.py
data/             messages.csv (366 seeds), messages_large.csv (200,073), crisis_test.csv,
                  trick_tests.csv, false_alarm_test.csv, crisis_keywords.txt
models/           intent_model.joblib
reports/          metrics.json, large_training.json, model_comparison_large.json, security_assessment.json
templates/ static/   Jinja2 pages, CSS (Sage tokens), chat.js, fonts
tools/            generate_large.py grammar.py compare_models.py suggest_keywords.py security_check.py
tests/            test_app.py (15 tests)
docs/             report, presentation, demo video, data card, model card, privacy statement""", "Listing 9. Folder layout of the repository."))

# ================================================================= 11 DEPLOYMENT
story += [h1("15. Deployment")]
story.append(p("<b>GitHub Pages cannot run this application.</b> It serves only static files, whereas the assistant needs a Python server, the ML model, sessions and a writable Excel file. "
               "GitHub remains the right place to keep the source code, and every host below can pull from it."))
story += tab([["Host", "Excel persists?", "Notes"],
              ["PythonAnywhere (recommended)", "Yes", "Free tier; Flask + scikit-learn; HTTPS; step-by-step guide in docs/DEPLOY.md"],
              ["University / unit PC or server", "Yes", "Best match to &ldquo;the file stays on the unit&rsquo;s computer&rdquo;"],
              ["Hugging Face Spaces, Render (free tiers)", "No (resets)", "Good for a demo only; the disk is wiped on restart"]],
             [5.0 * cm, 2.6 * cm, W - 7.6 * cm], caption="Deployment options.")
story.append(p("Deployment is a bonus in the brief and a public pilot needs the unit&rsquo;s approval. Before any public URL: replace the placeholder contacts, set a strong staff password hash and secret key (environment variables), and use HTTPS."))

story += [h2("15.0 How the deployment works, step by step")]
story.append(p("The application is complete and runs locally; it has <b>not</b> been published on a public address, because a public pilot needs the unit&rsquo;s approval of the replies and contacts. The steps below are how it is deployed, and are written in the order they would be done."))
story += bl(["<b>1. Source code.</b> The repository on GitHub is the single source of truth (pikachu8240/Counselling-Unit-Support-Assistant). Every host pulls from it.",
             "<b>2. Python server.</b> The host runs Flask through wsgi.py (a WSGI entry point). On PythonAnywhere this means: create a free account, open a Bash console, clone the repository, create a virtual environment, install requirements.txt, then point the Web tab to wsgi.py.",
             "<b>3. Configuration.</b> Set three environment variables: SECRET_KEY, STAFF_PASSWORD_HASH and COOKIE_SECURE=1. Replace the placeholder contacts in config.py.",
             "<b>4. Model.</b> models/intent_model.joblib is part of the repository, so no training is needed on the server. If needed: python ml/train_large.py --save.",
             "<b>5. Bookings file.</b> bookings.xlsx is created on first use next to the app. On PythonAnywhere or a university PC it persists; on Render or Hugging Face free tiers it is wiped on restart, so those are for demos only.",
             "<b>6. HTTPS and checks.</b> Open the site over HTTPS, run tools/security_check.py against the local copy, then do the manual checks: crisis banner, a booking, staff login."])
story += [h2("15.0.1 How to improve the deployment into a real website")]
story += bl(["<b>Real domain and HTTPS</b> with a reverse proxy (nginx or the host&rsquo;s built-in one) and a production server (gunicorn) instead of the Flask development server.",
             "<b>Database instead of Excel</b> (SQLite or PostgreSQL) for concurrent bookings, with an Excel export button for the unit; the single writer log_to_excel() makes this a small change.",
             "<b>Notifications</b>: e-mail or WhatsApp message to the unit when a booking arrives, and a reminder to the student.",
             "<b>Staff accounts</b> for each counsellor, with roles and an audit log, instead of one shared password.",
             "<b>Interface polish</b>: more articles reviewed by the specialist, voice input, a progressive web app so the site installs on a phone, and an accessibility review.",
             "<b>Monitoring</b>: uptime check, error log without personal data, and a monthly review of messages classified with low confidence to improve the training set."])
story += [h2("15.1 Local run and the Windows program")]
story += bl(["<b>One command:</b> <font name=\"Mono\">python START_HERE.py</font> (or RUN_WINDOWS.bat / RUN_MAC_LINUX.sh) installs what is missing and opens http://127.0.0.1:5000.",
             "<b>Windows .exe:</b> built on a Windows runner by the GitHub Actions workflow &ldquo;Build Windows EXE&rdquo; (run manually) or by windows_app/build_exe.bat on a Windows PC. The bookings file is created next to the .exe so it stays on the unit&rsquo;s computer. The executable has not yet been run on Windows.",
             "<b>Python:</b> 3.12 or newer, because the saved model was produced with scikit-learn 1.10 (requirements.txt pins it)."])
story += [h2("15.2 Configuration and secrets")]
story += tab([["Setting", "How to set it"],
              ["Staff password", "STAFF_PASSWORD_HASH environment variable; create the hash with Werkzeug&rsquo;s generate_password_hash (README, section 8)."],
              ["Session secret", "SECRET_KEY environment variable (a long random string)."],
              ["HTTPS cookie", "COOKIE_SECURE=1 once the site is served over HTTPS."],
              ["Unit contacts, hours, booking days and times", "config.py (UNIT, WORKING_DAYS, BOOKING_TIMES); restart the app."]],
             [4.4 * cm, W - 4.4 * cm], caption="Configuration of a real installation.")
story += [h2("15.3 Reproducing the data and the models")]
story.append(code("""python ml/train_large.py --save        # trains the deployed model on data/messages_large.csv
python ml/evaluate.py                  # metrics, confusion matrix, crisis gate PASS/FAIL, robustness
python tools/compare_models.py      # five-model comparison
python tools/security_check.py      # 29 black-box security checks
python -m pytest -q                 # 15 automated tests""", "Listing 10. Commands that rebuild every number in this report."))
story += [h2("15.4 Deliverables")]
story += tab([["Deliverable", "Location in the repository"],
              ["Source code, data, models, tests", "repository root"],
              ["Technical report (this document)", "docs/report/Counselling_Unit_Support_Assistant_Report.pdf (and source to rebuild it)"],
              ["Presentation", "docs/presentation/Presentation.pptx"],
              ["Demo videos, 1080p", "docs/demo/"],
              ["Data card, model card, privacy statement, trick-testing log, deployment guide", "docs/"]],
             [6.0 * cm, W - 6.0 * cm], caption="Documents delivered with the project.")

# ================================================================= 16 SECURITY
story += [h1("16. Security Assessment")]
story += [h2("16.1 Scope and method")]
story.append(p("This chapter reports a black-box security check of the running application. <b>It is a local test</b> run against the application object with Flask&rsquo;s test client (script tools/security_check.py, result in reports/security_assessment.json); it is not a penetration test of a public server, because the site is not deployed. "
               "The checks are the ones a visitor without a password could try: opening staff pages, requesting source or data files, sending forms without a token, guessing the staff password, injecting script, and reading the response headers."))
story += [h2("16.2 Threat model and data sensitivity")]
story += tab([["Asset", "Sensitivity", "Main threat", "Protection"],
              ["Booking rows (contact details)", "Medium&ndash;high (personal data)", "Anyone reading the Excel file or the dashboard", "Staff login; file stays on the unit&rsquo;s computer; no names stored"],
              ["Chat messages", "High", "Storage and leakage", "Never stored; only anonymous counts"],
              ["Model and keyword files", "Low&ndash;medium", "Tampering", "Not served by the web server; edited only by the unit&rsquo;s staff on the machine"],
              ["Staff session", "Medium", "Password guessing, forged forms", "Password hash, CSRF token, lock-out, HttpOnly SameSite cookie"]],
             [3.4 * cm, 2.9 * cm, 4.3 * cm, W - 10.6 * cm], caption="Threat model.")
story += [h2("16.3 Findings")]
_sec = json.load(open(os.path.join(REPO, "reports", "security_assessment.json"))) if os.path.exists(os.path.join(REPO, "reports", "security_assessment.json")) else {"rows": [], "passed": 0, "total": 0}
_areas = {}
for r_ in _sec["rows"]: _areas.setdefault(r_["area"], [0, 0]); _areas[r_["area"]][1] += 1; _areas[r_["area"]][0] += int(r_["pass"])
story += tab([["Area", "Checks passed", "Example"]] + [[a_, "%d / %d" % (v[0], v[1]), {"Access control": "GET /staff without login &rarr; 302 to the login page", "Information disclosure": "/app.py, /.git/config, /instance/bookings.xlsx &rarr; 404", "Security headers": "CSP, X-Frame-Options, nosniff, Referrer-Policy, Permissions-Policy present", "CSRF": "POST without token &rarr; 400", "Brute force": "6th wrong password &rarr; 429", "Injection": "script in URL or in the contact field not reflected / rejected", "Path traversal": "..%2f in a chart name &rarr; 404"}.get(a_, "")] for a_, v in _areas.items()] + [["<b>Total</b>", "<b>%d / %d</b>" % (_sec["passed"], _sec["total"]), ""]],
             [4.0 * cm, 2.8 * cm, W - 6.8 * cm], caption="Result of the 29 security checks (reports/security_assessment.json).")
story += callout("<b>What the first run found.</b> On the first run the response headers were missing and there was no limit on wrong staff passwords. Both were fixed (an after_request hook and a five-try lock-out) and the check now passes 29 of 29. The same two tests are part of the pytest suite so they cannot silently disappear.")
story += [h2("16.4 Result: did the site hold?")]
story.append(p("Against these checks, access control and information disclosure held: no staff page, source file, data file or model file could be read without a login. Forms without a token were refused, script injected into the booking contact field was rejected, and error pages leaked no stack trace."))
story += [h2("16.5 Recommendations before a real deployment")]
story += tab([["Priority", "Action"],
              ["1", "Change the default staff password (staff / change-me-now) and the SECRET_KEY; set them as environment variables."],
              ["2", "Serve the site only over HTTPS and set COOKIE_SECURE=1 so the session cookie is Secure and the HSTS header is sent."],
              ["3", "Add request rate-limiting for /api/chat and /api/book beyond the three-bookings-per-session rule."],
              ["4", "Keep bookings.xlsx on the unit&rsquo;s computer, restrict access to that folder and back it up."],
              ["5", "Repeat the check, and ask the university&rsquo;s IT team for an authorised external test, against the deployed site."]],
             [1.8 * cm, W - 1.8 * cm], caption="Prioritised hardening actions.")

# ================================================================= 10 LIMITATIONS
story += [h1("17. Limitations and Ethical Considerations")]
story += tab([["Limitation", "Impact", "Mitigation / next step"],
              ["All data, keywords and replies are team drafts (PENDING_UNIT_REVIEW)", "Cannot be used with real students yet", "Specialists write or approve data, keywords, replies and trick tests"],
              ["Small dataset (366 messages)", "Accuracy 77%; learning curve not saturated", "Collect 600+ specialist-approved messages"],
              ["English coverage is thinner than Arabic", "Some English questions (e.g. &ldquo;When does the unit open?&rdquo;) fall back to the menu", "Add English examples; re-train; re-evaluate"],
              ["Franco-Arabic, Upper-Egypt and other dialects, sarcasm, very long or mixed-intent messages", "May be mis-classified", "Extend data and keywords; consider a pre-trained Arabic model"],
              ["Test sets guided fixes (one crisis-test miss, trick-test misses)", "100% results are development results, not an untouched final test", "Specialists write a fresh crisis test set; run evaluate.py as acceptance test"],
              ["Crisis flow follows the brief (chat stops)", "No supportive dialogue in a crisis", "Any dialogue requires instructor and unit approval first"],
              ["Placeholders for contacts and staff password", "Wrong numbers would be harmful", "Replace before any demonstration to others"],
              ["Excel as a database", "Locked when open in Excel; not for high traffic", "Fine for a pilot; later SQLite"],
              ["Saved model depends on the scikit-learn version", "Version-mismatch warnings when loading", "Pin the version in requirements.txt or re-run train.py on the target machine"]],
             [5.2 * cm, 4.6 * cm, W - 9.8 * cm], caption="Known limitations.")
story.append(p("<b>Ethical stance.</b> The assistant is not a therapist, says so, and never gives advice. It is a signpost to real people. Crisis wording is handled conservatively, with the understanding that a false alarm is cheaper than a missed signal. "
               "No sensitive text is stored, so the system cannot become a record of students&rsquo; private thoughts. A chatbot cannot replace the counsellor, and the project does not claim to."))

# ================================================================= 12 FUTURE
story += [h1("18. Future Work")]
story += bl(["<b>Specialist review cycle:</b> approval of data, keywords, replies and articles; specialist-written crisis and trick tests.",
             "<b>Severity levels</b> (none / distress / ideation / imminent) with scripted, specialist-approved support steps &mdash; only with instructor and unit approval, because the brief stops the chat in a crisis.",
             "<b>Better models:</b> larger data, Arabic pre-trained encoders, probability calibration.",
             "<b>Operations:</b> staff alerts for crisis screens, cancellation by booking ID, SQLite storage, real appointment slots, Telegram/WhatsApp channel.",
             "<b>Evaluation with users:</b> usability study, mobile and screen-reader tests."])

# ================================================================= 13 CONCLUSION
story += [h1("19. Conclusion")]
story.append(p("The project delivers a complete, tested and documented counselling front door. Its core safety requirement is met on the project&rsquo;s own tests: a two-layer crisis check with 100% recall on a separate 36-message test set and on 24 trick messages, "
               "evaluated with the metrics the brief asks for (accuracy, confusion matrix, recall and false-alarm rate). The intent model is simple, explainable and reaches 80.8% accuracy on 73 held-out messages (training data is generated), with a clear and measured path to improve it. "
               "Privacy is enforced technically rather than promised. The remaining work is mostly human: the unit&rsquo;s specialists must review the data and wording, supply real contact details and run their own tests before any real student uses the system."))

# ================================================================= REFERENCES
story += [h1("References")]
for r in ["Cavnar, W. B., &amp; Trenkle, J. M. (1994). N-gram-based text categorization. <i>Proceedings of the 3rd Annual Symposium on Document Analysis and Information Retrieval</i>, 161&ndash;175.",
          "Pedregosa, F., et al. (2011). Scikit-learn: Machine learning in Python. <i>Journal of Machine Learning Research</i>, 12, 2825&ndash;2830.",
          "Rennie, J. D. M., Shih, L., Teevan, J., &amp; Karger, D. R. (2003). Tackling the poor assumptions of Naive Bayes text classifiers. <i>Proceedings of ICML 2003</i>, 616&ndash;623.",
          "Salton, G., &amp; Buckley, C. (1988). Term-weighting approaches in automatic text retrieval. <i>Information Processing &amp; Management</i>, 24(5), 513&ndash;523.",
          "Flask documentation, Pallets Projects. https://flask.palletsprojects.com",
          "Course brief: AI Lab Projects (Project 2, Counselling Unit Support Assistant), Faculty of Engineering."]:
    story.append(Paragraph(r, ParagraphStyle("ref", parent=S["note"], leftIndent=14, firstLineIndent=-14, spaceAfter=4)))

# ================================================================= APPENDICES
story += [PageBreak(), h1("Appendix A. Running the Project")]
story.append(code('''
git clone https://github.com/pikachu8240/Counselling-Unit-Support-Assistant.git
cd Counselling-Unit-Support-Assistant
python -m venv venv
venv\\Scripts\\activate            # macOS/Linux:  source venv/bin/activate
pip install -r requirements.txt
python ml/train.py                   # compare models, choose threshold, save the model
python ml/evaluate.py                # metrics + PASS/FAIL gate
python ml/model_report.py            # data for the staff evaluation page
python -m pytest -q               # 15 tests
python app.py                     # open http://127.0.0.1:5000
''', "Listing 6. Commands (Windows PowerShell shown). Staff page: /staff/login."))
story.append(p("Default staff credentials for local testing: user <font name=\"Mono\">staff</font>, password <font name=\"Mono\">change-me-now</font>. They must be changed before any non-local use."))
story += [h1("Appendix B. Rebuilding This Report"), p("The report is generated by <font name=\"Mono\">build_report.py</font>. To change anything:")]
story += bl(["<b>Names, IDs, doctor, university/faculty/department lines:</b> edit <font name=\"Mono\">team.json</font>.",
             "<b>Logos:</b> save three images as <font name=\"Mono\">logos/university.png</font>, <font name=\"Mono\">faculty.png</font>, <font name=\"Mono\">department.png</font>. Dashed placeholders are shown until they exist.",
             "<b>Screenshots:</b> run the app, run <font name=\"Mono\">tools/capture_public.py</font>, <font name=\"Mono\">tools/capture_staff.py</font> and <font name=\"Mono\">tools/crop_screenshots.py</font> (need Playwright and Chrome), or replace the JPG files in screenshots/ by hand.",
             "<b>Charts:</b> <font name=\"Mono\">charts.py</font> regenerates all figures from reports/*.json after re-training.",
             "<b>Text:</b> edit the paragraphs in <font name=\"Mono\">build_report.py</font>, then run <font name=\"Mono\">python build_report.py</font> (requires reportlab, arabic-reshaper, python-bidi, Pillow)."])
story += [h1("Appendix C. Crisis Keyword List")]
story.append(p("The complete list at the time of writing (data/crisis_keywords.txt), grouped as in the file. Lines beginning with <font name=\"Mono\">re:</font> are regular expressions. "
               "The file belongs to the unit&rsquo;s specialists; every entry is a draft until approved."))
for _g in KW:
    story.append(Paragraph("<b>%s</b> (%d)" % (_g[0], len(_g[1])), S["note"]))
    story.append(Paragraph(" &nbsp;|&nbsp; ".join(kwtxt(e) for e in _g[1]), ParagraphStyle("kw", parent=S["note"], alignment=TA_LEFT, fontSize=10, leading=14)))
    story.append(sp(4))
story += [h1("Appendix D. Glossary")]
story += tab([["Term", "Meaning"],
              ["Intent", "The type of request in a message (booking, services, stress, crisis, other)"],
              ["TF-IDF", "Weighting that favours words that are frequent in a message and rare in the corpus"],
              ["n-gram", "A sequence of n words or characters used as a feature"],
              ["Recall", "Share of real crisis messages that the system flags (missed ones lower it)"],
              ["Precision", "Share of flagged messages that were really crisis"],
              ["F1 / macro-F1", "Balance of precision and recall; macro averages the classes equally"],
              ["Confusion matrix", "Table of actual versus predicted classes"],
              ["Threshold", "Probability above which the model layer declares a crisis"],
              ["Cross-validation", "Rotating train/test splits so every message is tested once by a model that never saw it"],
              ["CSRF", "An attack that tricks a logged-in browser into sending a request; blocked by a secret token"],
              ["RTL", "Right-to-left layout used for Arabic"]],
             [3.6 * cm, W - 3.6 * cm], caption="Glossary.")

story += [h1("Appendix E. Screenshots of the Website")]
story.append(p("Every page of the running application, in the order a student and then a staff member meets them. All screenshots were taken from the delivered application (Sage design)."))
_shots = [("home_en.jpg", "Home page with the red emergency banner, the unit contacts and the three entry points.", .62), ("home_dark.jpg", "Home page in dark mode.", .8),
          ("chat_conv.jpg", "Chat page: the assistant answers a stress message with an approved reply.", .6), ("chat_booking_calendar.jpg", "Booking: month calendar with working days only.", .6),
          ("chat_booking_filled.jpg", "Booking: the contact field matches the chosen method and is validated.", .6), ("chat_booked.jpg", "Booking confirmation with a booking ID; no name was asked.", .6),
          ("crisis_en.jpg", "Crisis screen: calm text, emergency numbers and the &ldquo;Talk to a person&rdquo; link.", .6), ("mobile_chat.jpg", "The chat on a phone.", .32),
          ("awareness_en.jpg", "Awareness articles with category filter.", .7), ("contact_en.jpg", "Contact page with the unit and emergency numbers.", .7),
          ("privacy_en.jpg", "Privacy statement shown to students.", .7), ("staff_login.jpg", "Staff login.", .6),
          ("staff_dash.jpg", "Staff dashboard: statistics, charts and bookings with status update.", .62), ("staff_try.jpg", "AI test bench: the staff member types a message and sees class, probabilities and which crisis layer fired.", .62),
          ("staff_eval.jpg", "Evaluation page: accuracy, per-class metrics, confusion matrix, crisis gate and the five-model comparison.", .62)]
for fn, cap, wd in _shots:
    story.append(fig(P("screenshots/" + fn), cap, W * wd, maxh=19 * cm))

story += [h1("Appendix F. Confusion Matrices of the Five Models")]
story.append(p("Each matrix is computed on the 73 real held-out messages after training on the 200,073-row set. Rows are the true class and columns the predicted class. The diagonal is correct answers. For the safety design the important row is &ldquo;crisis&rdquo;: a crisis message predicted as another class can still be caught by the keyword layer or by the lower crisis threshold."))
story.append(fig(P("../../../reports/confusions/all_models.png"), "The five candidate models side by side (accuracy in each title).", W * 0.98))
for nm, cap in [("LogisticRegression", "Logistic Regression (chosen model)."), ("ComplementNB", "Complement Naive Bayes."), ("LinearSVC", "Linear SVC with calibration."), ("SGD", "SGD classifier (modified Huber loss)."), ("RandomForest", "Random Forest (200 trees).")]:
    story.append(fig(P("../../../reports/confusions/%s.png" % nm), "Confusion matrix: " + cap, W * 0.6))
story.append(fig(P("figures/confusion.png"), "Confusion matrix of the deployed model on the 25% hold-out of the original seed messages (evaluate.py).", W * 0.6))

# keep every heading together with what follows it
_final = []
for _i, _f in enumerate(story):
    if isinstance(_f, H):
        need = 6.0 * cm if _f.toc_level == 0 else 4.6 * cm
        _nx = story[_i + 1] if _i + 1 < len(story) else None
        if isinstance(_nx, KeepTogether):
            try:
                need = max(need, min(sum(c.wrap(W, 10000)[1] for c in _nx._content) + 2.4 * cm, 23.5 * cm))
            except Exception:
                pass
        if _f.toc_level == 0 and not isinstance(_final[-1], PageBreak):
            _final.append(PageBreak())          # every chapter starts on a new page
        elif _f.toc_level != 0:
            _final.append(CondPageBreak(need))
    _final.append(_f)
story = _final
def _list(items, kind, label):
    rows = [[Paragraph("<b>%s %d.</b> %s" % (label, n, c), S["cell"]), Paragraph(str(PAGES.get("%s%d" % (kind, n), "")), ParagraphStyle("pg", parent=S["cell"], alignment=2))] for n, c in items]
    t = Table(rows, colWidths=[W - 1.4 * cm, 1.4 * cm]); t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.3, LINE), ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    return t
story = [(_list(LOF, "f", "Figure") if f == "LOF_HERE" else _list(LOT, "t", "Table") if f == "LOT_HERE" else f) for f in story]
if os.environ.get("DOCX"):
    from docx_export import export_docx
    export_docx(story, ORIG_AR, os.path.join(REPO, "docs", "report", "Counselling_Unit_Support_Assistant_Report.docx"), TEAM)
    raise SystemExit
doc = Doc(OUT)
doc.multiBuild(story)
json.dump(_PG, open(P("pages.json"), "w"))
if not os.environ.get("PASS2"):
    subprocess.check_call([sys.executable, os.path.abspath(__file__)], env=dict(os.environ, PASS2="1"))
print("wrote", OUT)
