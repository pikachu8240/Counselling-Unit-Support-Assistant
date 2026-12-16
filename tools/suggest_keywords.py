"""Data-driven SUGGESTIONS for the crisis keyword list (for specialist review only).
Lists word/phrase features most associated with 'crisis' by the trained model that the
current keyword list does NOT already match. Nothing is added automatically.
Also lists crisis-test/trick messages that the keyword layer alone misses."""
import sys, os, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, joblib, config
from core.crisis import KeywordLayer
b = joblib.load(config.MODEL_PATH); pipe = b["pipeline"]
word = pipe.named_steps["features"].transformer_list[0][1]; clf = pipe.named_steps["clf"]
names = np.array(word.get_feature_names_out()); w = clf.coef_[list(clf.classes_).index("crisis")][:len(names)]
kw = KeywordLayer(config.KEYWORDS_PATH)
rows = [(names[i], w[i]) for i in np.argsort(-w)[:400] if len(names[i]) > 3 and not kw.hits(names[i])]
out = os.path.join(config.REPORTS_DIR, "keyword_suggestions.txt")
with open(out, "w", encoding="utf-8") as f:
    f.write("# Suggestions ONLY - the unit's specialists decide what enters data/crisis_keywords.txt\n# phrase\tmodel weight\n")
    for n, s in rows[:60]: f.write(f"{n}\t{s:.2f}\n")
    f.write("\n# Messages in the crisis/trick sets that the keyword layer alone does not catch (model layer saves them):\n")
    import pandas as pd
    for fn in ("crisis_test.csv", "trick_tests.csv"):
        for t in pd.read_csv(os.path.join(config.BASE_DIR, "data", fn), encoding="utf-8-sig").text:
            if not kw.hits(t): f.write(f"{fn}\t{t}\n")
print(open(out, encoding="utf-8").read()[:1800])
