"""Set-based precision/recall/F1 with document-level bootstrap intervals."""
import random

SEED = 573


def counts(pred, gold):
    return len(pred & gold), len(pred - gold), len(gold - pred)


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return p, r, f


def micro(per_doc):
    """per_doc: list of (tp, fp, fn)."""
    tp, fp, fn = (sum(x[i] for x in per_doc) for i in range(3))
    return prf(tp, fp, fn)


def bootstrap_ci(per_doc, reps=1000, alpha=0.05):
    """95% intervals for (P, R, F1), resampling documents with replacement."""
    rng = random.Random(SEED)
    samples = []
    for _ in range(reps):
        draw = [per_doc[rng.randrange(len(per_doc))] for _ in per_doc]
        samples.append(micro(draw))
    out = []
    for i in range(3):
        vals = sorted(s[i] for s in samples)
        out.append((vals[int(reps * alpha / 2)], vals[int(reps * (1 - alpha / 2)) - 1]))
    return out
