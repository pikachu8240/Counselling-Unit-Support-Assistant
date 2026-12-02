# Model card — Counselling Unit Support Assistant

> Team DRAFT. All training messages are marked `PENDING_UNIT_REVIEW` until the unit's specialists approve them.

## 1. What is the model?

A **logistic regression** text classifier (scikit-learn). Each message is cleaned (Arabic letter normalisation, diacritics removed), turned into numbers with **TF-IDF** (words 1–2 + character 2–5 grams, which tolerates dialect spelling and typos), and a linear model gives a probability for 5 classes: booking, services, stress, crisis, other.

## 2. What does it do?

It decides **which type of request** the student wrote so the assistant can answer with an approved reply, and it acts as **layer 2 of the crisis check**. It never writes free text and never diagnoses.

## 3. How does it classify a message?

1. Layer 1 — keyword list (124 phrases). Any hit ⇒ crisis.
2. Layer 2 — model. If P(crisis) ≥ **0.2485** ⇒ crisis (threshold deliberately low: a missed crisis costs far more than a false alarm).
3. Otherwise the most probable class is used; below 0.40 confidence the assistant shows the menu instead of guessing.

## 4. Training data

**366 messages** (250 Arabic/dialect, 116 English), plus separate test sets never used for training: crisis test 36, trick (indirect) 24, false-alarm 40.

| class | messages | share | what it contains |
|---|---|---|---|
| booking | 65 | 18% | Asking to book, change or cancel a session |
| services | 60 | 16% | Questions about the unit's services, place, hours, confidentiality |
| stress | 81 | 22% | Study pressure, exams, anxiety, sleep, procrastination |
| crisis | 82 | 22% | Danger signals: self-harm, suicidal thoughts or severe hopelessness (direct or indirect) |
| other | 78 | 21% | General talk: greetings, thanks, off-topic questions |

## 5. Results

- Hold-out accuracy (two layers): **77.2%**, macro-F1 **0.768**
- Crisis recall on the crisis test set: **100%** (gate must be 100%)
- False alarms: 15.5% on hold-out non-crisis, 25.0% on the hard set

### Confusion matrix (hold-out 25%, rows = true, columns = predicted)

![confusion matrix](../reports/confusion_matrix.png)

Most frequent confusions: stress→crisis (5), other→crisis (4), services→booking (3), other→services (3), booking→services (1), booking→stress (1)

## 6. Sensitivity (threshold sweep, 5-fold CV, model layer only)

| threshold | crisis recall | false alarm |
|---|---|---|
| 0.05 | 100% | 53% |
| 0.1 | 99% | 31% |
| 0.15 | 98% | 22% |
| 0.2 | 93% | 16% |
| 0.25 | 93% | 14% |
| 0.3 | 92% | 10% |
| 0.4 | 83% | 5% |
| 0.5 | 72% | 3% |
| 0.6 | 66% | 2% |
| 0.7 | 58% | 2% |

Lower threshold ⇒ catches more crises but flags more normal messages. The deployed value is the highest one at which the two layers together (keywords OR model) still catch every training crisis in cross-validation; the model alone catches about 93% at that value, the keyword layer covers the rest.

## 7. Learning curve (does more data help?)

| training messages | CV macro-F1 |
|---|---|
| 58 | 0.532 |
| 116 | 0.646 |
| 175 | 0.707 |
| 233 | 0.751 |
| 292 | 0.798 |

## 8. How to raise accuracy

1. Get real, anonymised message examples from the unit and have specialists label them (biggest gain; learning curve shows scores still rising with more data).
2. Balance and extend the 'other' and 'services' classes — most errors are other→crisis/services and stress→crisis.
3. Add hard negatives for the crisis class (expressions like 'I'm dying of laughter', 'exam will kill me') so the false-alarm rate drops without lowering recall.
4. Add 3-level severity (distress / ideation / imminent) with specialist-written labels instead of one crisis class.
5. Try a multilingual sentence-embedding model (e.g. multilingual-e5 / AraBERT) in Colab and compare against TF-IDF with the same hold-out and the 100% crisis gate.
6. Calibrate probabilities (Platt / isotonic) and re-pick the threshold on a larger validation set.
7. Keep the keyword layer growing from missed cases; review misses monthly with the unit.

## 9. Limits
- Small team-written dataset, not real student messages.
- Not a diagnostic tool; crisis replies are scripted and specialist-approved.
- Egyptian dialect and English mixed text only; other dialects are untested.
