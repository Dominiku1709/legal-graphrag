import math
import re
import unicodedata
from collections import Counter


def recall_at_k(ranked, gold, k):
    """Ti le can cu dung nam trong top-k."""
    return len(set(ranked[:k]) & set(gold)) / len(gold)


def reciprocal_rank(ranked, gold):
    """1 / vi tri cua can cu dung DAU TIEN; 0 neu khong tim thay."""
    for i, d in enumerate(ranked, start=1):
        if d in gold:
            return 1.0 / i
    return 0.0


def ndcg_at_k(ranked, gold, k):
    """nDCG voi do lien quan nhi phan (dung = 1, sai = 0)."""
    dcg = sum(1.0 / math.log2(i + 1) for i, d in enumerate(ranked[:k], start=1) if d in gold)
    ideal = sum(1.0 / math.log2(i + 1) for i in range(1, min(len(gold), k) + 1))
    return dcg / ideal


def _norm(s):
    s = unicodedata.normalize("NFC", s).lower()
    s = re.sub(r"[^\w\s]", " ", s)
    return s.split()


def exact_match(pred, ref):
    return float(_norm(pred) == _norm(ref))


def token_f1(pred, ref):
    p, r = _norm(pred), _norm(ref)
    common = sum((Counter(p) & Counter(r)).values())
    if common == 0:
        return 0.0
    prec, rec = common / len(p), common / len(r)
    return 2 * prec * rec / (prec + rec)


def prf(pred_set, gold_set):
    tp = len(pred_set & gold_set)
    p = tp / len(pred_set) if pred_set else 0.0
    r = tp / len(gold_set) if gold_set else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return p, r, f


if __name__ == "__main__":
    assert recall_at_k(["a", "b", "c"], {"b", "x"}, 2) == 0.5
    assert reciprocal_rank(["a", "b", "c"], {"c"}) == 1 / 3
    assert abs(ndcg_at_k(["a", "b"], {"a"}, 2) - 1.0) < 1e-9
    assert exact_match("72 giờ.", "72 giờ") == 1.0
    print("OK")
