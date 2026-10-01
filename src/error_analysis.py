# -*- coding: utf-8 -*-
"""
error_analysis.py - Quy loi ve CONG DOAN gay ra (Chuong 22), tu file ket qua cua eval_e2e.py.
Thu tu kiem tra (dung o loi dau tien):
  ngoai_pham_vi_khong_tu_choi : cau khong co can cu nhung he thong van tra loi
  tu_choi_nham                : cau co can cu nhung he thong tu choi
  truy_hoi_tang1              : co can cu chinh KHONG nam trong top-50 cua tang 1
  xep_hang                    : can cu chinh co trong top-50 nhung khong vao ngu canh
  do_thi                      : can cu chinh du, nhung thieu can cu bo tro o cau can do thi
  sinh_tra_loi                : can cu chinh trong ngu canh nhung KHONG duoc trich
  trich_dan                   : bo kiem tra bao loi (E1-E4) hoac trich them can cu sai (P < 1)
  dat_tu_dong                 : qua moi kiem tra tu dong (van can nguoi doc!)
Chay: python src/error_analysis.py data/runs/e2e_A.jsonl --out docs/ch22/loi.csv
"""
import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from evaluate_retrieval import covers  # noqa: E402


def first_stage_top(system, q, k=50):
    return [d for d, _ in system.first_stage(q, k)]


def classify(r, top50):
    has = lambda ids, g: any(covers(c, g) for c in ids)
    if not r["gold"]:
        return "dat_tu_dong" if r["refused"] else "ngoai_pham_vi_khong_tu_choi"
    if r["refused"]:
        return "tu_choi_nham"
    if not all(has(top50, g) for g in r["gold"]):
        return "truy_hoi_tang1"
    if not all(has(r["context"], g) for g in r["gold"]):
        return "xep_hang"
    if r["needs_graph"] and not all(has(r["context"], s) for s in r["support"]):
        return "do_thi"
    if not all(has(r["cited"], g) for g in r["gold"]):
        return "sinh_tra_loi"
    if r["loi"] or (r["cite_p"] is not None and r["cite_p"] < 1):
        return "trich_dan"
    return "dat_tu_dong"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("results")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from pipeline import LegalQA
    system = LegalQA({"log": None})
    rows = [json.loads(x) for x in open(a.results, encoding="utf-8") if x.strip()]
    out = []
    for r in rows:
        stage = classify(r, first_stage_top(system, r["question"]))
        out.append({"qid": r["qid"], "loai_cau": r["type"], "so_buoc": r["hops"], "cong_doan_loi": stage,
                    "can_cu": "; ".join(r["gold"]), "ngu_canh": "; ".join(r["context"][:8]),
                    "trich": "; ".join(r["cited"]), "cau_hoi": r["question"],
                    "nguyen_nhan_goc (nguoi dien)": "", "cach_sua (nguoi dien)": ""})
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    c = Counter(o["cong_doan_loi"] for o in out)
    for k, v in c.most_common():
        print(f"{k:30s} {v:3d}  {v / len(out):.0%}")
