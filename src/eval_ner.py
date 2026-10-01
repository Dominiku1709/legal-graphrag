# -*- coding: utf-8 -*-
"""eval_ner.py - Danh gia NER muc thuc the (khop dung ca vi tri va nhan) (Chuong 11).
Chay: python src/eval_ner.py data/ner/gold_mau.json data/ner/silver.jsonl"""
import json
import sys
from collections import defaultdict


def find_nth(text, s, n):
    i = -1
    for _ in range(n):
        i = text.find(s, i + 1)
        if i < 0:
            raise ValueError(f"khong tim thay lan {n} cua '{s}'")
    return i


def gold_spans(gold, texts):
    out = {}
    for uid, ents in gold.items():
        if uid.startswith("_"):
            continue
        spans = set()
        for label, s, n in ents:
            st = find_nth(texts[uid], s, n)
            spans.add((st, st + len(s), label))
        out[uid] = spans
    return out


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)


if __name__ == "__main__":
    gold = json.load(open(sys.argv[1], encoding="utf-8"))
    pred_rows = {json.loads(x)["id"]: json.loads(x) for x in open(sys.argv[2], encoding="utf-8")}
    texts = {k: v["text"] for k, v in pred_rows.items()}
    G = gold_spans(gold, texts)
    stat = defaultdict(lambda: [0, 0, 0])
    errs = []
    for uid, gs in G.items():
        ps = {(e["start"], e["end"], e["label"]) for e in pred_rows[uid]["entities"]}
        for x in ps & gs:
            stat[x[2]][0] += 1
        for x in ps - gs:
            stat[x[2]][1] += 1
            errs.append(("THUA", uid, x[2], texts[uid][x[0]:x[1]]))
        for x in gs - ps:
            stat[x[2]][2] += 1
            errs.append(("THIEU", uid, x[2], texts[uid][x[0]:x[1]]))
    tot = [sum(v[i] for v in stat.values()) for i in range(3)]
    for lab in sorted(stat):
        p, r, f = prf(*stat[lab])
        print(f"{lab:10s} dung={stat[lab][0]:3d} thua={stat[lab][1]:2d} thieu={stat[lab][2]:2d}  P={p:.3f} R={r:.3f} F1={f:.3f}")
    p, r, f = prf(*tot)
    print(f"{'TONG':10s} dung={tot[0]:3d} thua={tot[1]:2d} thieu={tot[2]:2d}  P={p:.3f} R={r:.3f} F1={f:.3f}")
    for e in errs:
        print("  ", *e)
