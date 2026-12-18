"""Train the five candidate models (same features as compare_models.py) and save one confusion matrix per
model on the 73 real held-out messages, plus a combined figure. Output: reports/confusions/*.png, confusions.json"""
import sys, os, json, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd, config
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.naive_bayes import ComplementNB
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix
from core.text_clean import normalize
D = "data"; out = "reports/confusions"; os.makedirs(out, exist_ok=True)
big = pd.read_csv(f"{D}/messages_large.csv", encoding="utf-8-sig"); tr, va = big[big.split == "train"], big[big.split == "val"]
feats = FeatureUnion([("w", TfidfVectorizer(preprocessor=normalize, ngram_range=(1, 2), sublinear_tf=True, min_df=2)),
                      ("c", TfidfVectorizer(preprocessor=normalize, analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True, min_df=3, max_features=300000))])
Xtr = feats.fit_transform(tr.text.values); Xva = feats.transform(va.text.values)
models = {"ComplementNB": ComplementNB(alpha=0.3), "LogisticRegression": LogisticRegression(C=10, max_iter=400, tol=1e-3),
          "LinearSVC+calibration": CalibratedClassifierCV(LinearSVC(C=0.5), cv=3),
          "SGD (modified_huber)": SGDClassifier(loss="modified_huber", alpha=2e-6, max_iter=30, random_state=1),
          "RandomForest(200)": RandomForestClassifier(n_estimators=200, n_jobs=-1, random_state=1, max_features="sqrt", min_samples_leaf=2)}
labels = ["booking", "services", "stress", "crisis", "other"]; res = {}
fig, axs = plt.subplots(2, 3, figsize=(15, 9.5)); axs = axs.ravel()
for k, (name, m) in enumerate(models.items()):
    m.fit(Xtr, tr.label.values); pred = m.predict(Xva); cm = confusion_matrix(va.label, pred, labels=labels); res[name] = cm.tolist()
    for ax in (axs[k], None):
        if ax is None:
            f2, ax = plt.subplots(figsize=(5.4, 4.6))
        ax.imshow(cm, cmap="Greens"); ax.set_xticks(range(5)); ax.set_xticklabels(labels, rotation=30); ax.set_yticks(range(5)); ax.set_yticklabels(labels)
        for i in range(5):
            for j in range(5): ax.text(j, i, cm[i, j], ha="center", va="center", color="white" if cm[i, j] > cm.max() / 2 else "black")
        acc = np.trace(cm) / cm.sum(); ax.set_title("%s  (acc %.3f)" % (name, acc)); ax.set_xlabel("predicted"); ax.set_ylabel("true")
        if ax is not axs[k]:
            f2.tight_layout(); f2.savefig(f"{out}/{name.split('(')[0].split('+')[0].strip().replace(' ', '_')}.png", dpi=150); plt.close(f2)
    print(name, flush=True)
axs[5].axis("off"); fig.tight_layout(); fig.savefig(f"{out}/all_models.png", dpi=130)
json.dump({"labels": labels, "matrices": res}, open(f"{out}/confusions.json", "w"), indent=1)
