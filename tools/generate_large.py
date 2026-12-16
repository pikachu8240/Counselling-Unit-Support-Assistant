"""Generate a large AUGMENTED training set from the reviewed seed messages.

IMPORTANT (honest labelling): this is NOT 200,000 independent student messages.
It is ~200k variants built from the seed messages in data/messages.csv
(class-neutral openers/closers, typos, elongation, hamza spelling, Franco-Arabic
transliteration, emoji, and joining two seeds of the same class). Every row keeps
its `seed_id` so that evaluation can split BY SEED and detect memorisation.
Crisis variants are still derived only from crisis seeds written for the unit.

Usage: python tools/generate_large.py [N]   (default 200000)
"""
import csv, os, random, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grammar
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.text_clean import normalize

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RNG = random.Random(7)

AR_PRE = ["", "", "", "السلام عليكم", "مساء الخير", "صباح الخير", "لو سمحت", "ممكن اسأل", "بصراحة", "يا جماعة",
          "معلش", "من فضلك", "طيب", "اه", "يعني", "حاجة كده", "بقول لك", "هو انا", "ازيك", "تمام"]
AR_SUF = ["", "", "", "شكرا", "لو سمحت", "ياريت", "معلش", "اعمل ايه", "ممكن؟", "بقى", "والله", "جدا", "يا ريت حد يرد", "؟", "!"]
EN_PRE = ["", "", "", "hi", "hello", "good evening", "excuse me", "quick question", "honestly", "hey there", "sorry", "so", "um", "please", "ok"]
EN_SUF = ["", "", "", "thanks", "please", "thank you", "if possible", "any idea?", "?", "!", "lol", "really", "i guess", "help"]
EMOJI = ["", "", "", "", "", "🙏", "😔", "...", " :(", "🙂"]
FRANCO = {"ا": "a", "ب": "b", "ت": "t", "ث": "s", "ج": "g", "ح": "7", "خ": "5", "د": "d", "ذ": "z", "ر": "r", "ز": "z",
          "س": "s", "ش": "sh", "ص": "s", "ض": "d", "ط": "6", "ظ": "z", "ع": "3", "غ": "gh", "ف": "f", "ق": "2", "ك": "k",
          "ل": "l", "م": "m", "ن": "n", "ه": "h", "و": "o", "ي": "y", "ى": "a", "ة": "a", "ء": "2", "أ": "a", "إ": "e",
          "آ": "a", "ؤ": "o", "ئ": "e"}


def is_ar(t): return sum("؀" <= c <= "ۿ" for c in t) > sum(c.isascii() and c.isalpha() for c in t)

def franco(t): return "".join(FRANCO.get(c, c) for c in t)

def typo(t):
    w = list(t)
    letters = [i for i, c in enumerate(w) if c.isalpha()]
    if len(letters) < 5: return t
    i = RNG.choice(letters); k = RNG.random()
    if k < .35: del w[i]
    elif k < .65: w.insert(i, w[i])
    elif k < .85 and i + 1 < len(w): w[i], w[i + 1] = w[i + 1], w[i]
    else: w[i] = RNG.choice("اويهنم" if is_ar(t) else "aeiont")
    return "".join(w)

def hamza(t): return t.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ة", "ه").replace("ى", "ي")

def elong(t):
    idx = [i for i, c in enumerate(t) if c.isalpha()]
    if not idx: return t
    i = RNG.choice(idx); return t[:i] + t[i] * RNG.randint(2, 4) + t[i + 1:]

def vary(seed_text):
    t = seed_text.strip()
    ar = is_ar(t)
    if ar and RNG.random() < .08: t = franco(t); ar = False
    pre = RNG.choice(AR_PRE if ar else EN_PRE); suf = RNG.choice(AR_SUF if ar else EN_SUF)
    t = " ".join(x for x in (pre, t, suf) if x)
    if RNG.random() < .25: t = typo(t)
    if RNG.random() < .12: t = typo(t)
    if ar and RNG.random() < .3: t = hamza(t)
    if RNG.random() < .08: t = elong(t)
    if not ar and RNG.random() < .3: t = t.lower() if RNG.random() < .5 else t.capitalize()
    t += RNG.choice(EMOJI)
    return t.strip()

def main(n):
    df = pd.read_csv(os.path.join(BASE, "data", "messages.csv"), encoding="utf-8-sig").dropna(subset=["text", "label"]).reset_index(drop=True)
    df["seed_id"] = range(len(df))
    # seed split (by seed) is fixed here so the evaluation can never see held-out seeds in training
    ids = list(df.seed_id); RNG.shuffle(ids)
    hold = set(ids[: len(ids) // 5]); df["split"] = ["val" if i in hold else "train" for i in df.seed_id]
    tests = set()
    for f in ("crisis_test.csv", "false_alarm_test.csv", "trick_tests.csv"):
        tests |= set(pd.read_csv(os.path.join(BASE, "data", f), encoding="utf-8-sig").iloc[:, 0].map(normalize))
    per_cls = n // 5
    seen, rows = set(tests), []
    for lab in df.label.unique():
        for sp in ("train", "val"):
            pool = df[(df.label == lab) & (df.split == sp)]
            target = int(per_cls * (0.8 if sp == "train" else 0.2))
            got, tries = 0, 0
            while got < target and tries < target * 60:
                tries += 1
                a = pool.sample(1, random_state=RNG.randint(0, 10**9)).iloc[0]
                text, sid = a.text, str(a.seed_id)
                if RNG.random() < .3:
                    b = pool.sample(1, random_state=RNG.randint(0, 10**9)).iloc[0]
                    if is_ar(a.text) == is_ar(b.text):
                        text, sid = a.text.rstrip(".؟?! ") + (". " if not is_ar(a.text) else " و ") + b.text, f"{a.seed_id}+{b.seed_id}"
                v = vary(text); k = normalize(v)
                if k in seen: continue
                seen.add(k); rows.append((v, lab, sid, sp, "augmented")); got += 1
    out = pd.DataFrame(rows, columns=["text", "label", "seed_id", "split", "source"]).sample(frac=1, random_state=1)
    path = os.path.join(BASE, "data", "messages_large.csv")
    out.to_csv(path, index=False, encoding="utf-8-sig")
    print(len(out), out.groupby(["split", "label"]).size().to_dict())


def main2(n):
    seeds = pd.read_csv(os.path.join(BASE, "data", "messages.csv"), encoding="utf-8-sig").dropna(subset=["text", "label"]).reset_index(drop=True)
    seeds["seed_id"] = range(len(seeds))
    ids = list(seeds.seed_id); RNG.shuffle(ids); hold = set(ids[: len(ids) // 5])
    tests = set()
    for f in ("crisis_test.csv", "false_alarm_test.csv", "trick_tests.csv"):
        tests |= set(pd.read_csv(os.path.join(BASE, "data", f), encoding="utf-8-sig").iloc[:, 0].map(normalize))
    # held-out seeds (real hand-written) never enter training: also block their normalised text
    hold_txt = set(seeds[seeds.seed_id.isin(hold)].text.map(normalize))
    seen = set(tests) | hold_txt
    rows = []
    per = n // 5
    for lab in ["booking", "services", "stress", "other", "crisis"]:
        got = 0; tries = 0; train_seeds = seeds[(seeds.label == lab) & (~seeds.seed_id.isin(hold))]
        n_seed = int(per * .25)
        while got < per and tries < per * 80:
            tries += 1
            if got < n_seed:
                a = train_seeds.sample(1, random_state=RNG.randint(0, 10**9)).iloc[0]; v = vary(a.text); src = "seed_variant"; sid = f"s{a.seed_id}"
            else:
                v = grammar.gen(lab, RNG)
                if RNG.random() < .6: v = vary(v)
                src = "grammar"; sid = "g"
            k = normalize(v)
            if k in seen or len(k) < 3: continue
            seen.add(k); rows.append((v, lab, sid, "train", src)); got += 1
    for i in hold:  # keep original held-out real seeds listed as val (never trained on)
        a = seeds.iloc[i]; rows.append((a.text, a.label, f"s{i}", "val", "real_heldout"))
    out = pd.DataFrame(rows, columns=["text", "label", "seed_id", "split", "source"]).sample(frac=1, random_state=1)
    out.to_csv(os.path.join(BASE, "data", "messages_large.csv"), index=False, encoding="utf-8-sig")
    print(len(out), out.groupby(["split", "label"]).size().to_dict(), out.source.value_counts().to_dict())

if __name__ == "__main__":
    main2(int(sys.argv[1]) if len(sys.argv) > 1 else 200000)
