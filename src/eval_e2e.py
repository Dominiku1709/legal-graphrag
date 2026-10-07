# -*- coding: utf-8 -*-
"""
eval_e2e.py - Danh gia dau-cuoi he thong hoi-dap (Chuong 21).
Chay LegalQA tren bo QA, ghi ket qua tung cau (results jsonl) va in bang tong hop:
  - do phu can cu chinh / day du trong NGU CANH (truy hoi + do thi)
  - do chinh xac / do phu TRICH DAN so voi dap an (citation_prf)
  - ty le dat kiem tra trich dan, ty le phai du phong
  - tu choi dung (cau ngoai_pham_vi) va tu choi nham (cau con lai)
  - thoi gian
Chay: python src/eval_e2e.py --qa data/qa/qa_dev.jsonl --out data/runs/e2e_<ten>.jsonl [--generator llm]
"""
import argparse
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from answer_gen import REFUSAL  # noqa: E402
from citation_check import citation_prf  # noqa: E402
from evaluate_retrieval import covers, load_qa  # noqa: E402
from pipeline import LegalQA  # noqa: E402


def coverage(ctx, gold):
    return sum(any(covers(c, g) for c in ctx) for g in gold) / len(gold) if gold else None


def run(qa, system):
    rows = []
    for q in qa:
        r = system.answer(q["question"])
        ctx = [c["id"] for c in r["context"]]
        refused = REFUSAL in r["answer"]
        p, rc = citation_prf(r["check"]["trich_dan"], q["gold"]) if q["gold"] else (None, None)
        rows.append({"qid": q["qid"], "question": q["question"], "type": q["type"], "hops": q["hops"], "needs_graph": q["needs_graph"],
                     "gold": q["gold"], "support": q["support"], "context": ctx,
                     "cov_chinh": coverage(ctx, q["gold"]), "cov_day_du": coverage(ctx, q["gold"] + q["support"]),
                     "cite_p": p, "cite_r": rc, "cited": r["check"]["trich_dan"], "dat": r["check"]["dat"],
                     "loi": r["check"]["loi"], "fallback": r["fallback"], "refused": refused,
                     "answer": r["answer"], "ms": r["ms"]["total"]})
    return rows


def summary(rows):
    ans = [r for r in rows if r["gold"]]
    oos = [r for r in rows if not r["gold"]]
    mean = lambda xs: round(statistics.mean(xs), 3) if xs else None
    s = {
        "so_cau": len(rows),
        "phu_can_cu_chinh": mean([r["cov_chinh"] for r in ans]),
        "phu_can_cu_day_du": mean([r["cov_day_du"] for r in ans]),
        "trich_dan_P": mean([r["cite_p"] for r in ans]), "trich_dan_R": mean([r["cite_r"] for r in ans]),
        "dat_kiem_tra": mean([float(r["dat"]) for r in rows]), "du_phong": mean([float(r["fallback"]) for r in rows]),
        "tu_choi_dung (ngoai pham vi)": mean([float(r["refused"]) for r in oos]),
        "tu_choi_nham (trong pham vi)": mean([float(r["refused"]) for r in ans]),
        "ms_TB": mean([r["ms"] for r in rows]), "ms_max": max(r["ms"] for r in rows),
    }
    by = defaultdict(list)
    for r in ans:
        by["so_buoc=" + str(r["hops"])].append(r["cov_day_du"])
        by["can_do_thi=" + str(r["needs_graph"])].append(r["cov_day_du"])
    s["phu_day_du_theo_nhom"] = {k: (len(v), mean(v)) for k, v in sorted(by.items())}
    return s


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--qa", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--generator", default="extractive")
    ap.add_argument("--dense_model")
    ap.add_argument("--no_graph", action="store_true", help="tat dinh kem do thi (e=0) de do dong gop cua do thi")
    a = ap.parse_args()
    cfg = {"generator": a.generator, "dense_model": a.dense_model, "log": None}
    if a.no_graph:
        cfg["e"] = 0
    system = LegalQA(cfg)
    rows = run(load_qa(a.qa), system)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    print(json.dumps(summary(rows), ensure_ascii=False, indent=1))
