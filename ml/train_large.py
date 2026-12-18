"""Train on the large augmented set and measure over-fitting honestly.
Outputs reports/large_training.json and (with --save) models/intent_model.joblib.
"""
import json, os, sys, time
import joblib, numpy as np, pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, classification_report, confusion_matrix
from sklearn.pipeline import FeatureUnion, Pipeline
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from core.crisis import KeywordLayer
from core.model import LABELS, CRISIS
from core.text_clean import normalize

SAFETY = 0.5   # stricter than the 0.8 used for the small model: the big model has fewer, larger probability gaps

def pipe(C):
    f = FeatureUnion([("word", TfidfVectorizer(preprocessor=normalize, ngram_range=(1, 2), sublinear_tf=True, min_df=2)),
                      ("char", TfidfVectorizer(preprocessor=normalize, analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True, min_df=3, max_features=300000))])
    return Pipeline([("features", f), ("clf", LogisticRegression(C=C, max_iter=400, tol=1e-3))])

def thr_rule(y, p, kw):
    c = y == CRISIS; need = c & ~kw
    a = float(p[need].min()) if need.any() else 1.0
    b = float(np.quantile(p[c], 0.10))
    return round(min(0.35, SAFETY * min(a, b)), 4)

def two_layer(P, texts, kw, thr):
    ci = list(P.classes_).index(CRISIS)
    p = P.predict_proba(texts)
    k = np.array([bool(kw.hits(t)) for t in texts])
    multi = np.array([len(normalize(x).split()) >= 2 for x in texts])
    return p, ((p[:, ci] >= thr) & multi) | k

def main():
    save = "--save" in sys.argv
    D = os.path.join(config.BASE_DIR, "data")
    big = pd.read_csv(f"{D}/messages_large.csv", encoding="utf-8-sig")
    seeds = pd.read_csv(f"{D}/messages.csv", encoding="utf-8-sig").dropna(subset=["text", "label"]).reset_index(drop=True)
    seeds["seed_id"] = range(len(seeds))
    hold_ids = {int(str(s)[1:]) for s in big[big.split == "val"].seed_id}
    seed_val = seeds[seeds.seed_id.isin(hold_ids)]       # REAL hand-written messages never seen in training
    seed_tr = seeds[~seeds.seed_id.isin(hold_ids)]
    tr, va = big[big.split == "train"], big[big.split == "val"]
    kw = KeywordLayer(config.KEYWORDS_PATH)
    tests = {n: pd.read_csv(f"{D}/{f}", encoding="utf-8-sig") for n, f in
             [("crisis_test", "crisis_test.csv"), ("false_alarm", "false_alarm_test.csv"), ("trick", "trick_tests.csv")]}
    out = {"n_train_aug": len(tr), "n_val_aug": len(va), "n_seed_val_real": len(seed_val)}
    t0 = time.time()
    models = {}
    for name, (X, y) in {"baseline_seeds_only": (seed_tr.text.values, seed_tr.label.values),
                         "large_augmented": (tr.text.values, tr.label.values)}.items():
        m = pipe(30 if name.startswith("base") else 10).fit(X, y)
        pv = m.predict_proba(va.text.values); pred_aug = m.classes_[pv.argmax(1)]
        kwv = np.array([bool(kw.hits(t)) for t in va.text.values])
        thr = thr_rule(va.label.values, pv[:, list(m.classes_).index(CRISIS)], kwv) if name == "large_augmented" else \
              thr_rule(seed_tr.label.values, m.predict_proba(seed_tr.text.values)[:, list(m.classes_).index(CRISIS)],
                       np.array([bool(kw.hits(t)) for t in seed_tr.text.values]))
        r = {"threshold": thr, "train_seconds": round(time.time() - t0)}
        r["train_acc"] = float(accuracy_score(y, m.predict(X[:20000])) if False else accuracy_score(y[:20000], m.predict(X[:20000])))
        r["aug_val_acc"] = float(accuracy_score(va.label, pred_aug)); r["aug_val_macroF1"] = float(f1_score(va.label, pred_aug, average="macro"))
        p, flag = two_layer(m, seed_val.text.values, kw, thr); pred = m.classes_[p.argmax(1)]
        r["real_heldout_seed_acc"] = float(accuracy_score(seed_val.label, pred)); r["real_heldout_seed_macroF1"] = float(f1_score(seed_val.label, pred, average="macro"))
        nc = seed_val.label.values != CRISIS
        r["real_heldout_crisis_recall_2layer"] = float(flag[~nc].mean()); r["real_heldout_false_alarm_2layer"] = float(flag[nc].mean())
        r["real_heldout_report"] = classification_report(seed_val.label, pred, output_dict=True, zero_division=0)
        r["real_heldout_confusion"] = confusion_matrix(seed_val.label, pred, labels=LABELS).tolist()
        for tn, tdf in tests.items():
            p, flag = two_layer(m, tdf.text.values, kw, thr)
            if "label" in tdf and tn == "crisis_test": r[tn + "_recall"] = float(flag.mean())
            elif tn == "false_alarm": r[tn + "_rate"] = float(flag.mean())
            else: r[tn + "_recall"] = float(flag.mean())
        r["kw_only_crisis_test"] = float(np.mean([bool(kw.hits(t)) for t in tests["crisis_test"].text]))
        out[name] = r; models[name] = m
        print(name, {k: v for k, v in r.items() if not isinstance(v, (dict, list))}, flush=True)
    os.makedirs(config.REPORTS_DIR, exist_ok=True)
    json.dump(out, open(f"{config.REPORTS_DIR}/large_training.json", "w"), indent=2, ensure_ascii=False)
    if save:
        thr = out["large_augmented"]["threshold"]
        allX = np.concatenate([big.text.values, seeds.text.values]); ally = np.concatenate([big.label.values, seeds.label.values])
        m = pipe(10).fit(allX, ally)
        joblib.dump({"pipeline": m, "threshold": thr, "model_name": "logistic_regression", "labels": LABELS, "n_train": int(len(allX))}, config.MODEL_PATH)
        print("saved", config.MODEL_PATH)

if __name__ == "__main__":
    main()
