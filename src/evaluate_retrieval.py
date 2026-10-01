# -*- coding: utf-8 -*-
"""
evaluate_retrieval.py - Danh gia truy hoi thong nhat cho ca du an (Chuong 13; dung lai o Ch.15, 16, 18, 21).
Quy tac cham TRUNG (Chuong 8, muc 8.6): don vi truy hoi trung can cu G neu no BANG G hoac la CON CHAU cua G.
Do do: Recall@k (ty le can cu chinh duoc phu trong top-k), MRR@10, nDCG@10, Hit@k (co it nhat 1 can cu).
Khoang tin cay: bootstrap 95% theo cau hoi; so sanh 2 he thong: bootstrap ghep cap.
"""
import json
import math
import random
from collections import defaultdict


def covers(ret, gold):
    return ret == gold or ret.startswith(gold + ".")


def per_query(ranked, gold, ks=(1, 3, 5, 10)):
    ranked = list(ranked)
    covered_at = {}
    for i, r in enumerate(ranked, start=1):
        for g in gold:
            if g not in covered_at and covers(r, g):
                covered_at[g] = i
    m = {}
    for k in ks:
        m[f"R@{k}"] = sum(1 for g in gold if covered_at.get(g, 1e9) <= k) / len(gold)
        m[f"Hit@{k}"] = float(any(v <= k for v in covered_at.values()))
    first = min(covered_at.values()) if covered_at else None
    m["MRR@10"] = 1.0 / first if first and first <= 10 else 0.0
    dcg, used = 0.0, set()
    for i, r in enumerate(ranked[:10], start=1):
        hit = [g for g in gold if covers(r, g) and g not in used]
        if hit:
            used.add(hit[0])
            dcg += 1 / math.log2(i + 1)
    idcg = sum(1 / math.log2(i + 1) for i in range(1, min(len(gold), 10) + 1))
    m["nDCG@10"] = dcg / idcg
    return m


def evaluate(run, qa, metrics=("R@1", "R@5", "R@10", "MRR@10", "nDCG@10")):
    """run: {qid: [id, ...]}; qa: list cau hoi (co 'gold'). Bo qua cau khong co can cu (ngoai pham vi)."""
    rows = {}
    for q in qa:
        if q["gold"] and q["qid"] in run:
            rows[q["qid"]] = per_query(run[q["qid"]], q["gold"])
    mean = {m: sum(r[m] for r in rows.values()) / len(rows) for m in metrics}
    return mean, rows


def bootstrap_ci(rows, metric, n=2000, seed=42):
    vals = [r[metric] for r in rows.values()]
    rnd = random.Random(seed)
    means = sorted(sum(rnd.choice(vals) for _ in vals) / len(vals) for _ in range(n))
    return means[int(0.025 * n)], means[int(0.975 * n) - 1]


def paired_bootstrap(rows_a, rows_b, metric, n=2000, seed=42):
    """Ty le lan lay mau ma A KHONG hon B (xap xi p-value mot phia cho gia thuyet A > B)."""
    qs = sorted(set(rows_a) & set(rows_b))
    d = [rows_a[q][metric] - rows_b[q][metric] for q in qs]
    rnd = random.Random(seed)
    worse = sum(1 for _ in range(n) if sum(rnd.choice(d) for _ in d) <= 0)
    return sum(d) / len(d), worse / n


def by_group(rows, qa, key, metric):
    g = defaultdict(list)
    info = {q["qid"]: q for q in qa}
    for qid, r in rows.items():
        g[info[qid][key]].append(r[metric])
    return {k: (len(v), sum(v) / len(v)) for k, v in sorted(g.items(), key=lambda x: str(x[0]))}


def load_qa(path):
    return [json.loads(x) for x in open(path, encoding="utf-8")]
