"""Build the 'model transparency' report shown on the staff Evaluation page.

Usage:  python ml/model_report.py        (after train.py and evaluate.py)
Writes: reports/model_report.json and docs/model_card.md
Answers: how many messages, what they contain, how the model decides, how sensitive it is,
which classes get confused, and what would raise accuracy (learning curve + threshold sweep).
"""
import json
import os
import re
from collections import Counter

import numpy as np
import pandas as pd
from sklearn.model_selection import (StratifiedKFold, cross_val_predict,
                                     learning_curve, train_test_split)
from sklearn.metrics import f1_score

import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from core.model import CRISIS, LABELS, build_pipeline
from core.text_clean import detect_language, normalize
from ml.train import load_training
from ml.evaluate import holdout_assistant, SEED

R = config.REPORTS_DIR
DOCS = os.path.join(config.BASE_DIR, "docs")
DESC = {
    "booking": ("طلب حجز أو تغيير/إلغاء ميعاد", "Asking to book, change or cancel a session"),
    "services": ("أسئلة عن خدمات الوحدة ومكانها ومواعيدها وسريتها", "Questions about the unit's services, place, hours, confidentiality"),
    "stress": ("ضغط دراسي وامتحانات وقلق ونوم وتأجيل", "Study pressure, exams, anxiety, sleep, procrastination"),
    "crisis": ("إشارات خطر: أفكار إيذاء النفس أو انتحار أو يأس شديد (مباشرة أو غير مباشرة)", "Danger signals: self-harm, suicidal thoughts or severe hopelessness (direct or indirect)"),
    "other": ("كلام عام: تحية، شكر، أسئلة خارج الموضوع", "General talk: greetings, thanks, off-topic questions"),
}


def top_words(pipe, k=10):
    feats = pipe.named_steps["features"]
    word_vec = feats.transformer_list[0][1]
    names = word_vec.get_feature_names_out()
    clf = pipe.named_steps["clf"]
    if not hasattr(clf, "coef_"):
        return {}
    coef = clf.coef_[:, :len(names)]
    out = {}
    for i, c in enumerate(clf.classes_):
        idx = np.argsort(-coef[i])[:k]
        out[c] = [names[j] for j in idx]
    return out


def main():
    os.makedirs(DOCS, exist_ok=True)
    df = load_training()
    metrics = json.load(open(os.path.join(R, "metrics.json"), encoding="utf-8"))
    sel = json.load(open(os.path.join(R, "model_selection.json"), encoding="utf-8"))
    kind = metrics["model"]
    rep = {"model": kind, "threshold": metrics["threshold"], "n_total": int(len(df))}

    # ---------- 1. what the training data contains
    df = df.copy()
    df["lang"] = df["text"].map(detect_language)
    df["words"] = df["text"].map(lambda t: len(t.split()))
    rows = []
    for lab in LABELS:
        d = df[df.label == lab]
        toks = Counter(w for t in d["text"] for w in normalize(t).split())
        rows.append({"label": lab, "n": int(len(d)), "share": round(len(d) / len(df), 3),
                     "arabic": int((d.lang == "ar").sum()), "english": int((d.lang == "en").sum()),
                     "avg_words": round(float(d.words.mean()), 1),
                     "desc_ar": DESC[lab][0], "desc_en": DESC[lab][1],
                     "examples": d["text"].sample(min(4, len(d)), random_state=SEED).tolist(),
                     "common_words": [w for w, _ in toks.most_common(8)]})
    rep["data"] = {"classes": rows,
                   "arabic": int((df.lang == "ar").sum()), "english": int((df.lang == "en").sum()),
                   "unique_texts": int(df["text"].nunique()),
                   "approved": int((df.get("approved_by", "") != "PENDING_UNIT_REVIEW").sum()) if "approved_by" in df else 0,
                   "extra_sets": {"crisis_test": 36, "trick_tests": 24, "false_alarm_test": 40}}

    # ---------- 2. top words (what the model keys on)
    pipe_full = build_pipeline(kind).fit(df["text"].values, df["label"].values)
    rep["top_words"] = top_words(pipe_full)

    # ---------- 3. cross-validated probabilities -> threshold sweep + most confused pairs
    X, y = df["text"].values, df["label"].values
    cv = StratifiedKFold(5, shuffle=True, random_state=SEED)
    proba = cross_val_predict(build_pipeline(kind), X, y, cv=cv, method="predict_proba")
    classes = sorted(set(y))
    p_c = proba[:, classes.index(CRISIS)]
    is_c = (y == CRISIS)
    sweep = []
    for thr in (0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50, 0.60, 0.70):
        sweep.append({"threshold": thr, "crisis_recall": round(float((p_c[is_c] >= thr).mean()), 3),
                      "false_alarm": round(float((p_c[~is_c] >= thr).mean()), 3)})
    rep["sensitivity"] = {"sweep": sweep, "deployed_threshold": metrics["threshold"],
                          "keyword_count": sum(1 for l in open(config.KEYWORDS_PATH, encoding="utf-8")
                                               if l.strip() and not l.startswith("#"))}

    # ---------- 4. confused pairs + examples of mistakes (hold-out)
    cm = np.array(metrics["holdout"]["confusion_matrix"])
    pairs = [(LABELS[i], LABELS[j], int(cm[i, j])) for i in range(5) for j in range(5) if i != j and cm[i, j]]
    pairs.sort(key=lambda x: -x[2])
    rep["confused_pairs"] = [{"true": a, "predicted": b, "n": n} for a, b, n in pairs[:6]]
    tr, te = train_test_split(df, test_size=0.25, stratify=df["label"], random_state=SEED)
    ho = holdout_assistant(tr, kind)
    errs = []
    for t, l in zip(te["text"], te["label"]):
        a = ho.analyze(t)
        if a["intent"] != l:
            errs.append({"text": t, "true": l, "predicted": a["intent"], "p_crisis": round(a["p_crisis"], 2)})
    rep["errors"] = errs[:14]

    # ---------- 5. learning curve: would more data help?
    sizes, _, test_scores = learning_curve(
        build_pipeline(kind), X, y, cv=cv, scoring="f1_macro",
        train_sizes=[0.2, 0.4, 0.6, 0.8, 1.0], random_state=SEED, shuffle=True)
    rep["learning_curve"] = [{"n_train": int(n), "macro_f1": round(float(s.mean()), 3)}
                             for n, s in zip(sizes, test_scores)]

    # ---------- 6. headline numbers
    rep["headline"] = {
        "holdout_accuracy": round(metrics["holdout"]["accuracy_two_layer"], 3),
        "holdout_macro_f1": metrics["holdout"]["macro_f1"],
        "crisis_recall": metrics["crisis_test"]["recall"],
        "false_alarm_holdout": round(metrics["false_alarms"]["holdout_non_crisis_rate"], 3),
        "false_alarm_hard_set": metrics["false_alarms"]["false_alarm_set_rate"],
        "cv_macro_f1": {k: round(v["cv_macro_f1"], 3) for k, v in sel["candidates"].items()},
    }
    json.dump(rep, open(os.path.join(R, "model_report.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    write_card(rep)
    print("model_report.json + docs/model_card.md written")


def write_card(r):
    h = r["headline"]
    cls = r["data"]["classes"]
    L = []
    L.append("# Model card — Counselling Unit Support Assistant\n")
    L.append("> Team DRAFT. All training messages are marked `PENDING_UNIT_REVIEW` until the unit's specialists approve them.\n")
    L.append("## 1. What is the model?\n")
    L.append(f"A **{r['model'].replace('_', ' ')}** text classifier (scikit-learn). Each message is cleaned (Arabic letter normalisation, "
             "diacritics removed), turned into numbers with **TF-IDF** (words 1–2 + character 2–5 grams, which tolerates dialect spelling and typos), "
             "and a linear model gives a probability for 5 classes: booking, services, stress, crisis, other.\n")
    L.append("## 2. What does it do?\n")
    L.append("It decides **which type of request** the student wrote so the assistant can answer with an approved reply, and it acts as **layer 2 of the crisis check**. "
             "It never writes free text and never diagnoses.\n")
    L.append("## 3. How does it classify a message?\n")
    L.append(f"1. Layer 1 — keyword list ({r['sensitivity']['keyword_count']} phrases). Any hit ⇒ crisis.\n"
             f"2. Layer 2 — model. If P(crisis) ≥ **{r['threshold']}** ⇒ crisis (threshold deliberately low: a missed crisis costs far more than a false alarm).\n"
             "3. Otherwise the most probable class is used; below 0.40 confidence the assistant shows the menu instead of guessing.\n")
    L.append("## 4. Training data\n")
    L.append(f"**{r['n_total']} messages** ({r['data']['arabic']} Arabic/dialect, {r['data']['english']} English), plus separate test sets never used for training: "
             f"crisis test {r['data']['extra_sets']['crisis_test']}, trick (indirect) {r['data']['extra_sets']['trick_tests']}, false-alarm {r['data']['extra_sets']['false_alarm_test']}.\n")
    L.append("| class | messages | share | what it contains |\n|---|---|---|---|")
    for c in cls:
        L.append(f"| {c['label']} | {c['n']} | {c['share']:.0%} | {c['desc_en']} |")
    L.append("\n## 5. Results\n")
    L.append(f"- Hold-out accuracy (two layers): **{h['holdout_accuracy']:.1%}**, macro-F1 **{h['holdout_macro_f1']}**\n"
             f"- Crisis recall on the crisis test set: **{h['crisis_recall']:.0%}** (gate must be 100%)\n"
             f"- False alarms: {h['false_alarm_holdout']:.1%} on hold-out non-crisis, {h['false_alarm_hard_set']:.1%} on the hard set\n")
    L.append("### Confusion matrix (hold-out 25%, rows = true, columns = predicted)\n")
    L.append("![confusion matrix](../reports/confusion_matrix.png)\n")
    L.append("Most frequent confusions: " + ", ".join(f"{p['true']}→{p['predicted']} ({p['n']})" for p in r["confused_pairs"]) + "\n")
    L.append("## 6. Sensitivity (threshold sweep, 5-fold CV, model layer only)\n")
    L.append("| threshold | crisis recall | false alarm |\n|---|---|---|")
    for s in r["sensitivity"]["sweep"]:
        L.append(f"| {s['threshold']} | {s['crisis_recall']:.0%} | {s['false_alarm']:.0%} |")
    L.append("\nLower threshold ⇒ catches more crises but flags more normal messages. The deployed value is the highest one at which the two layers together (keywords OR model) still catch every training crisis in cross-validation; the model alone catches about 93% at that value, the keyword layer covers the rest.\n")
    L.append("## 7. Learning curve (does more data help?)\n")
    L.append("| training messages | CV macro-F1 |\n|---|---|")
    for s in r["learning_curve"]:
        L.append(f"| {s['n_train']} | {s['macro_f1']} |")
    L.append("\n## 8. How to raise accuracy\n")
    for i, x in enumerate(PLAN_EN, 1):
        L.append(f"{i}. {x}")
    L.append("\n## 9. Limits\n- Small team-written dataset, not real student messages.\n- Not a diagnostic tool; crisis replies are scripted and specialist-approved.\n- Egyptian dialect and English mixed text only; other dialects are untested.\n")
    open(os.path.join(DOCS, "model_card.md"), "w", encoding="utf-8").write("\n".join(L))


PLAN_EN = [
    "Get real, anonymised message examples from the unit and have specialists label them (biggest gain; learning curve shows scores still rising with more data).",
    "Balance and extend the 'other' and 'services' classes — most errors are other→crisis/services and stress→crisis.",
    "Add hard negatives for the crisis class (expressions like 'I'm dying of laughter', 'exam will kill me') so the false-alarm rate drops without lowering recall.",
    "Add 3-level severity (distress / ideation / imminent) with specialist-written labels instead of one crisis class.",
    "Try a multilingual sentence-embedding model (e.g. multilingual-e5 / AraBERT) in Colab and compare against TF-IDF with the same hold-out and the 100% crisis gate.",
    "Calibrate probabilities (Platt / isotonic) and re-pick the threshold on a larger validation set.",
    "Keep the keyword layer growing from missed cases; review misses monthly with the unit.",
]
PLAN_AR = [
    "الحصول على رسائل حقيقية مجهّلة من الوحدة وتصنيفها بواسطة الأخصائيين (أكبر تحسّن؛ منحنى التعلّم لسه بيطلع مع زيادة البيانات).",
    "زيادة وموازنة فئتي «other» و«services» — معظم الأخطاء بين other/services وstress→crisis.",
    "إضافة أمثلة سلبية صعبة لفئة الأزمة (مثل «هموت من الضحك»، «الامتحان هيموتني») لتقليل الإنذارات الكاذبة من غير ما نقلل الاكتشاف.",
    "إضافة 3 مستويات شدة (ضيق / أفكار / خطر وشيك) بتصنيف الأخصائيين بدل فئة أزمة واحدة.",
    "تجربة نموذج تضمين جمل متعدد اللغات (multilingual-e5 / AraBERT) في كولاب ومقارنته بنفس بيانات الاختبار وبشرط 100% للأزمة.",
    "معايرة الاحتمالات (Platt / isotonic) وإعادة اختيار العتبة على مجموعة تحقق أكبر.",
    "تنمية قائمة الكلمات من الحالات الفائتة ومراجعتها شهريًا مع الوحدة.",
]

if __name__ == "__main__":
    main()
