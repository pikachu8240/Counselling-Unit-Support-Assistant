#!/usr/bin/env python3
"""Builds Models_Report.pdf: the five intent models, how each works, results and confusion matrices.
Run from anywhere: python docs/models/build_models_pdf.py   (needs reportlab, pillow)"""
import json, os
from PIL import Image as PI
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
FD = "/usr/share/fonts/truetype/liberation/"
for n, f in (("B", "LiberationSerif-Regular.ttf"), ("B-B", "LiberationSerif-Bold.ttf"), ("B-I", "LiberationSerif-Italic.ttf")): pdfmetrics.registerFont(TTFont(n, FD + f))
TEAL = colors.HexColor("#11705F"); DARK = colors.HexColor("#2B2118"); GREY = colors.HexColor("#6B7280"); LINE = colors.HexColor("#D8D2C4"); LT = colors.HexColor("#E3F1EE")
st = {"b": ParagraphStyle("b", fontName="B", fontSize=12, leading=15.6, alignment=TA_JUSTIFY, textColor=DARK, spaceAfter=6),
      "h1": ParagraphStyle("h1", fontName="B-B", fontSize=19, leading=23, textColor=TEAL, spaceAfter=10, spaceBefore=4),
      "h2": ParagraphStyle("h2", fontName="B-B", fontSize=13.5, leading=17, textColor=DARK, spaceBefore=10, spaceAfter=4),
      "c": ParagraphStyle("c", fontName="B", fontSize=10.5, leading=12.8, textColor=DARK), "ch": ParagraphStyle("ch", fontName="B-B", fontSize=10.5, leading=12.8, textColor=colors.white),
      "cap": ParagraphStyle("cap", fontName="B-I", fontSize=10, textColor=GREY, alignment=TA_CENTER, spaceAfter=10), "t": ParagraphStyle("t", fontName="B-B", fontSize=30, leading=35, textColor=TEAL, alignment=TA_CENTER),
      "s": ParagraphStyle("s", fontName="B", fontSize=14, leading=19, textColor=DARK, alignment=TA_CENTER)}
W = A4[0] - 4.4 * cm
def p(t): return Paragraph(t, st["b"])
def tab(rows, widths):
    d = [[Paragraph(str(c), st["ch"] if i == 0 else st["c"]) for c in r] for i, r in enumerate(rows)]
    t = Table(d, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), TEAL), ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)] + [("BACKGROUND", (0, i), (-1, i), colors.HexColor("#FAF6EE")) for i in range(2, len(d), 2)]))
    return [t, Spacer(1, 10)]
def fig(path, cap, w):
    iw, ih = PI.open(path).size
    return KeepTogether([Image(path, width=w, height=w * ih / iw), Paragraph(cap, st["cap"])])
R = json.load(open(os.path.join(REPO, "reports", "model_comparison_large.json"))); LT_ = json.load(open(os.path.join(REPO, "reports", "large_training.json")))
CF = os.path.join(REPO, "reports", "confusions")
logo = Table([[Image(os.path.join(REPO, "docs", "report", "source", "logos", f), height=2.6 * cm, width=2.6 * cm * PI.open(os.path.join(REPO, "docs", "report", "source", "logos", f)).size[0] / PI.open(os.path.join(REPO, "docs", "report", "source", "logos", f)).size[1]) for f in ("university.png", "faculty.png", "department.png")]], colWidths=[W / 3] * 3)
s = [logo, Spacer(1, 40), Paragraph("Intent Models Report", st["t"]), Spacer(1, 8), Paragraph("Counselling Unit Support Assistant", st["s"]), Spacer(1, 6),
     Paragraph("Five machine-learning models for the five message classes, how each works, how they were trained and what they scored", st["s"]), Spacer(1, 30),
     Paragraph("Benha University · Faculty of Engineering · Mechatronics Program · Artificial Intelligence Lab, Project 2", st["s"]), Spacer(1, 6), Paragraph("Supervised by Dr. Wael Abdel Rahman · December 2026", st["s"]), PageBreak()]
s += [Paragraph("1. What the models do", st["h1"]),
      p("The assistant must decide what a student&rsquo;s message is about. The decision has five classes: <b>booking</b> (the student wants an appointment), <b>services</b> (what the unit offers, when it is open), <b>stress</b> (study stress, adjustment problems), <b>crisis</b> (possible danger to self) and <b>other</b>. "
        "A machine-learning classifier reads the message and gives a probability for every class. The crisis class is special: the model is only one of two layers. The first layer is a list of 135 sensitive words and phrases in Arabic and English; the second is the model&rsquo;s crisis probability compared with a threshold. A message is treated as a crisis if <i>either</i> layer fires, and then the chat stops and shows the emergency screen. The assistant never writes advice by itself; it only selects approved replies."),
      Paragraph("2. Data", st["h1"]),
      p("All models were trained on the same data and scored on the same 73 real, hand-written messages that were removed before any generation (the real held-out set). "
        "Training used 200,000 rows: 150,000 produced by a slot grammar (sentence templates filled with Egyptian-Arabic and English words), 50,000 variants of the 366 seed messages, and no real held-out message. Generated rows make the model robust to spelling and phrasing, but they are not real students&rsquo; messages, which is why the numbers below are measured only on the 73 real ones."),
      *tab([["Item", "Value"], ["Training rows", "200,000 (generated) from 366 hand-written seeds"], ["Real held-out messages", "73 (booking 17, services 14, stress 13, crisis 15, other 14)"], ["Separate crisis test set", "36 messages, never trained on, must reach 100% recall"], ["Indirect (trick) messages", "24"], ["False-alarm set", "40 ordinary messages with scary-looking words"]], [5 * cm, W - 5 * cm]),
      Paragraph("3. Features", st["h1"]),
      p("Text is cleaned (Arabic letter forms, diacritics, repeated letters, Arabic-Indic digits) and then turned into numbers by <b>TF-IDF</b>: every word or short word pair gets a weight that is high when it is frequent in the message and rare in the whole corpus. Two views are combined: words (1&ndash;2 words) and character n-grams (2&ndash;5 characters inside words). The character view is what lets the model understand misspelled Arabic and English. All five models use exactly these features, so the comparison is fair."), PageBreak()]
INFO = [("ComplementNB", "Complement Naive Bayes", "How it works: for each class it counts how often every feature appears in the <i>other</i> classes and multiplies the evidence under the assumption that features are independent. Training is one pass over the data. Settings: alpha 0.3.", "Very fast (1 s), but its probabilities are too flat to set a reliable crisis threshold."),
        ("LogisticRegression", "Logistic Regression (chosen)", "How it works: a linear model that learns one weight per feature and class and turns the weighted sum into a probability with the softmax function. Training minimises the log-loss with regularisation (C = 10). Settings: max 400 iterations.", "Gave the best balance: second-best accuracy, 100% crisis recall, a low false-alarm rate, and calibrated probabilities that make the crisis threshold meaningful. Trains in seconds and the saved file is small."),
        ("LinearSVC", "Linear SVC with calibration", "How it works: finds the straight boundary with the widest margin between classes; scores are converted to probabilities by 3-fold calibration. Settings: C 0.5.", "Close to Logistic Regression but slower (53 s) and its crisis recall on the separate crisis test set was 97%."),
        ("SGD", "SGD classifier (modified Huber)", "How it works: a linear model trained one example at a time by stochastic gradient descent with the modified-Huber loss. Settings: alpha 2e-6, 30 passes.", "Good accuracy, but its probabilities collapse (the safe threshold came out as 0), so it would flag every message as crisis: unusable for the two-layer rule."),
        ("RandomForest", "Random Forest (200 trees)", "How it works: 200 decision trees, each trained on a random sample of messages and features, vote on the class. Settings: 200 trees, min leaf 2, sqrt features.", "Highest accuracy (82.2%) but 32.8% false alarms on the real set and 47.5% on the hard false-alarm set, and it is slow (133 s) and large. Not chosen.")]
s += [Paragraph("4. The five models", st["h1"])]
for k, title, how, why in INFO:
    key = {"ComplementNB": "ComplementNB", "LogisticRegression": "LogisticRegression", "LinearSVC": "LinearSVC+calibration", "SGD": "SGD (modified_huber)", "RandomForest": "RandomForest(200)"}[k]
    r = R[key]
    s += [KeepTogether([Paragraph(title, st["h2"]), p(how), p("<b>Result:</b> accuracy %.1f%%, macro-F1 %.2f, crisis recall on the 73 real messages %d%%, false alarms %.1f%%, crisis test set recall %.0f%%, training time %d s. <b>Verdict:</b> %s" % (r["acc_real_heldout"] * 100, r["macroF1_real_heldout"], round(r["crisis_recall_heldout"] * 100), r["false_alarm_heldout"] * 100, r["crisis_test_recall"] * 100, r["train_seconds"], why))])]
    s.append(fig(os.path.join(CF, k + ".png"), "Confusion matrix: " + title + " (73 real held-out messages; rows true, columns predicted).", W * 0.55))
s += [PageBreak(), Paragraph("5. Comparison and the choice", st["h1"])]
rows = [["Model", "Accuracy", "Macro-F1", "Crisis recall (real)", "False alarms (real)", "Crisis test recall", "False-alarm set", "Train s"]]
for n, r in R.items(): rows.append([n, "%.1f%%" % (r["acc_real_heldout"] * 100), "%.3f" % r["macroF1_real_heldout"], "%d%%" % round(r["crisis_recall_heldout"] * 100), "%.1f%%" % (r["false_alarm_heldout"] * 100), "%.1f%%" % (r["crisis_test_recall"] * 100), "%.1f%%" % (r["false_alarm_set"] * 100), r["train_seconds"]])
s += tab(rows, [3.6 * cm, 1.7 * cm, 1.6 * cm, 2.0 * cm, 2.0 * cm, 1.9 * cm, 1.9 * cm, 1.4 * cm])
s += [p("For a counselling service a missed crisis costs far more than a false alarm, so the choice was made on three conditions in this order: (1) crisis recall must be 100% on the held-out and crisis test sets; (2) the false-alarm rate must stay as low as possible; (3) accuracy on the other classes. Random Forest has the highest accuracy but more than twice the false alarms; Naive Bayes and Linear SVC miss crisis messages on the separate test set or false-alarm more; SGD cannot set a threshold. <b>Logistic Regression satisfies all three</b> and is the deployed model."),
      fig(os.path.join(CF, "all_models.png"), "The five models side by side.", W),
      fig(os.path.join(REPO, "docs", "figures", "models.png"), "Model comparison chart.", W * 0.9) if os.path.exists(os.path.join(REPO, "docs", "figures", "models.png")) else Spacer(1, 1),
      Paragraph("6. The deployed model and the crisis threshold", st["h1"])]
b, l = LT_["baseline_seeds_only"], LT_["large_augmented"]
s += tab([["", "Seeds only (v3)", "200k generated (deployed)"], ["Accuracy on 73 real messages", "%.1f%%" % (b["real_heldout_seed_acc"] * 100), "%.1f%%" % (l["real_heldout_seed_acc"] * 100)], ["Macro-F1", "%.3f" % b["real_heldout_seed_macroF1"], "%.3f" % l["real_heldout_seed_macroF1"]], ["Crisis recall (two layers)", "%.0f%%" % (b["real_heldout_crisis_recall_2layer"] * 100), "%.0f%%" % (l["real_heldout_crisis_recall_2layer"] * 100)], ["False alarms on ordinary messages", "%.1f%%" % (b["real_heldout_false_alarm_2layer"] * 100), "%.1f%%" % (l["real_heldout_false_alarm_2layer"] * 100)], ["Crisis threshold", "%s" % b["threshold"], "%s" % l["threshold"]]], [6 * cm, 4.5 * cm, W - 10.5 * cm])
s += [p("The threshold is the probability above which the model layer declares a crisis. It is set from the held-out probabilities as half of the smaller of (a) the lowest probability among crisis messages that the keyword layer does not catch and (b) the 10th percentile of all crisis probabilities, capped at 0.35. It is deliberately low (0.0538) so that no real crisis message in the held-out set is missed; the price is a 13.8% false-alarm rate, which sends the student to a human, not to harm. A model layer only fires for messages of at least two words."),
      Paragraph("7. Honest limits", st["h1"]),
      p("The 100% crisis results are <b>development results</b>: the crisis test set and the indirect messages guided fixes (11 keywords were added after two misses), so they are no longer a clean test. The 200,000 training rows are generated; only the 73 held-out messages are real. All data and wording are team drafts until the unit&rsquo;s specialists approve them and supply a fresh crisis test set."),
      Paragraph("8. Run it yourself", st["h1"]),
      p("Each model has a Google Colab notebook in the <b>notebooks</b> folder: open it in Colab, choose Runtime, Run all. It downloads the project and the data from GitHub, trains the model and shows accuracy, the per-class report and the confusion matrix. Notebook 00 compares all five. On a computer: <font name='B-B'>python tools/compare_models.py</font> and <font name='B-B'>python tools/model_confusions.py</font>.")]
def foot(c, d):
    c.setFont("B", 9); c.setFillColor(GREY); c.drawString(2.2 * cm, 1.2 * cm, "Counselling Unit Support Assistant · Intent Models Report"); c.drawRightString(A4[0] - 2.2 * cm, 1.2 * cm, str(d.page))
out = os.path.join(HERE, "Models_Report.pdf")
SimpleDocTemplate(out, pagesize=A4, leftMargin=2.2 * cm, rightMargin=2.2 * cm, topMargin=2.2 * cm, bottomMargin=2 * cm, title="Intent Models Report").build(s, onLaterPages=foot)
print("wrote", out)
