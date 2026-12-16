"""Compare several classifiers on the SAME TF-IDF features, trained on the large set and
scored on the 73 real held-out messages + the three never-trained test sets."""
import sys, os, json, time, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd, config
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.naive_bayes import ComplementNB
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score
from core.crisis import KeywordLayer
from core.text_clean import normalize
D = "data"; big = pd.read_csv(f"{D}/messages_large.csv", encoding="utf-8-sig")
tr, va = big[big.split == "train"], big[big.split == "val"]
kw = KeywordLayer(config.KEYWORDS_PATH)
feats = FeatureUnion([("w", TfidfVectorizer(preprocessor=normalize, ngram_range=(1, 2), sublinear_tf=True, min_df=2)),
                      ("c", TfidfVectorizer(preprocessor=normalize, analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True, min_df=3, max_features=300000))])
Xtr = feats.fit_transform(tr.text.values); Xva = feats.transform(va.text.values)
ct = pd.read_csv(f"{D}/crisis_test.csv", encoding="utf-8-sig"); fa = pd.read_csv(f"{D}/false_alarm_test.csv", encoding="utf-8-sig")
Xct, Xfa = feats.transform(ct.text.values), feats.transform(fa.text.values)
kva = np.array([bool(kw.hits(t)) for t in va.text]); kct = np.array([bool(kw.hits(t)) for t in ct.text]); kfa = np.array([bool(kw.hits(t)) for t in fa.text])
models = {"ComplementNB": ComplementNB(alpha=0.3), "LogisticRegression": LogisticRegression(C=10, max_iter=400, tol=1e-3),
          "LinearSVC+calibration": CalibratedClassifierCV(LinearSVC(C=0.5), cv=3),
          "SGD (modified_huber)": SGDClassifier(loss="modified_huber", alpha=2e-6, max_iter=30, random_state=1),
          "RandomForest(200)": RandomForestClassifier(n_estimators=200, n_jobs=-1, random_state=1, max_features="sqrt", min_samples_leaf=2)}
res = {}
for name, m in models.items():
    t0 = time.time(); m.fit(Xtr, tr.label.values); sec = round(time.time() - t0)
    cls = list(m.classes_); ci = cls.index("crisis")
    pv = m.predict_proba(Xva); pred = np.array(cls)[pv.argmax(1)]
    crisis = va.label.values == "crisis"; need = crisis & ~kva
    thr = round(min(0.35, 0.5 * min(pv[need, ci].min() if need.any() else 1, np.quantile(pv[crisis, ci], .1))), 4)
    fl = lambda X, k: (m.predict_proba(X)[:, ci] >= thr) | k
    r = {"acc_real_heldout": float(accuracy_score(va.label, pred)), "macroF1_real_heldout": float(f1_score(va.label, pred, average="macro")),
         "threshold": thr, "crisis_recall_heldout": float(((pv[:, ci] >= thr) | kva)[crisis].mean()),
         "false_alarm_heldout": float(((pv[:, ci] >= thr) | kva)[~crisis].mean()),
         "crisis_test_recall": float(fl(Xct, kct).mean()), "false_alarm_set": float(fl(Xfa, kfa).mean()), "train_seconds": sec}
    res[name] = r; print(name, {k: round(v, 3) for k, v in r.items()}, flush=True)
json.dump(res, open(f"{config.REPORTS_DIR}/model_comparison_large.json", "w"), indent=2)
