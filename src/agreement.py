# -*- coding: utf-8 -*-
"""
agreement.py - Do muc dong thuan giua 2 nguoi gan nhan doc lap tren cung bo cau hoi (Chuong 8).
- Loai cau hoi: ty le trung khop va Cohen's kappa
- Can cu chinh: F1 trung binh giua hai tap ma, ty le trung khop hoan toan
Chay: python src/agreement.py nguoi_A.xlsx nguoi_B.xlsx
"""
import sys
from collections import Counter

from openpyxl import load_workbook


def load(path):
    ws = load_workbook(path, data_only=True)["QA"]
    rows = list(ws.iter_rows(values_only=True))
    head = [str(h) for h in rows[0]]
    out = {}
    for r in rows[1:]:
        d = dict(zip(head, r))
        if d.get("qid"):
            out[d["qid"]] = (d["loai"], {x.strip() for x in str(d["can_cu_chinh"] or "").split(";") if x.strip()})
    return out


def cohen_kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(a) | set(b)) / (n * n)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0, po, pe


def set_f1(x, y):
    if not x and not y:
        return 1.0
    tp = len(x & y)
    return 0.0 if tp == 0 else 2 * tp / (len(x) + len(y))


if __name__ == "__main__":
    A, B = load(sys.argv[1]), load(sys.argv[2])
    q = sorted(set(A) & set(B))
    k, po, pe = cohen_kappa([A[i][0] for i in q], [B[i][0] for i in q])
    f1s = [set_f1(A[i][1], B[i][1]) for i in q]
    print(f"So cau chung: {len(q)}")
    print(f"Loai cau hoi: trung khop {po:.2f}, ky vong ngau nhien {pe:.2f}, Cohen's kappa = {k:.3f}")
    print(f"Can cu chinh: F1 trung binh = {sum(f1s) / len(q):.3f}, trung hoan toan {sum(f == 1 for f in f1s)}/{len(q)}")
    for i, f in zip(q, f1s):
        if f < 1 or A[i][0] != B[i][0]:
            print(f"  {i}: loai {A[i][0]} | {B[i][0]}   can_cu A={sorted(A[i][1])} B={sorted(B[i][1])}  F1={f:.2f}")
