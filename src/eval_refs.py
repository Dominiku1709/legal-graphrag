# -*- coding: utf-8 -*-
"""eval_refs.py - So canh trich xuat (data/graph/refs.csv) voi dap an (data/gold/*.csv) theo tung loai canh.
Chay: python src/eval_refs.py data/gold/gold_refs_L91.csv [--doc L91_2025]"""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(p, doc=None):
    rows = list(csv.DictReader(open(p, encoding="utf-8-sig")))
    return {(r["nguon"], r["dich"], r["loai"]) for r in rows if not doc or r["nguon"].startswith(doc + ".")}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("gold")
    ap.add_argument("--pred", default=str(ROOT / "data" / "graph" / "refs.csv"))
    ap.add_argument("--doc")
    a = ap.parse_args()
    G, P = load(a.gold, a.doc), load(a.pred, a.doc)
    for loai in sorted({x[2] for x in G | P}):
        g = {x for x in G if x[2] == loai}
        p = {x for x in P if x[2] == loai}
        tp = len(g & p)
        pr = tp / len(p) if p else 0
        rc = tp / len(g) if g else 0
        f1 = 2 * pr * rc / (pr + rc) if pr + rc else 0
        print(f"{loai:18s} dap_an={len(g):3d} du_doan={len(p):3d} dung={tp:3d}  P={pr:.3f} R={rc:.3f} F1={f1:.3f}")
        for x in sorted(g - p)[:10]:
            print("    BO SOT:", x[0], "->", x[1])
        for x in sorted(p - g)[:10]:
            print("    THUA  :", x[0], "->", x[1])
