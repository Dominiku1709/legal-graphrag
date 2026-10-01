# -*- coding: utf-8 -*-
"""run_baselines.py - Chay cac baseline truy hoi va in bang ket qua (Chuong 13).
Chay: python src/run_baselines.py --qa data/qa/qa_dev.jsonl [--mode don_vi] [--save data/runs]"""
import argparse
import json
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from evaluate_retrieval import bootstrap_ci, evaluate, load_qa  # noqa: E402
from passages import build_passages, load_units  # noqa: E402
from retrievers import BM25Retriever, LsaRetriever, TfidfRetriever, rrf  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--qa", required=True)
ap.add_argument("--mode", default="don_vi")
ap.add_argument("--save")
a = ap.parse_args()
qa = load_qa(a.qa)
if a.mode == "khoan_gop":   # passage la ca khoan -> can cu cap Diem duoc "nang" len Khoan chua no de cham cong bang
    for q in qa:
        q["gold"] = sorted({g.split(".P")[0] for g in q["gold"]})
P = build_passages(load_units(), a.mode)
print(f"So passage: {len(P)} | So cau hoi co can cu: {sum(1 for q in qa if q['gold'])}")
systems = {
    "BM25 (chi NFC)": BM25Retriever(normalize=False).index(P),
    "BM25": BM25Retriever().index(P),
    "TF-IDF": TfidfRetriever().index(P),
    "LSA-128": LsaRetriever(128).index(P),
}
runs = {name: {q["qid"]: [d for d, _ in s.search(q["question"], 50)] for q in qa} for name, s in systems.items()}
runs["RRF(BM25, LSA)"] = {q["qid"]: [d for d, _ in rrf([systems["BM25"].search(q["question"], 50),
                                                         systems["LSA-128"].search(q["question"], 50)])] for q in qa}
print(f"{'He thong':18s} {'R@1':>6s} {'R@5':>6s} {'R@10':>6s} {'MRR@10':>7s} {'nDCG@10':>8s}   R@5 (KTC 95%)")
for name, run in runs.items():
    m, rows = evaluate(run, qa)
    lo, hi = bootstrap_ci(rows, "R@5")
    print(f"{name:18s} {m['R@1']:6.3f} {m['R@5']:6.3f} {m['R@10']:6.3f} {m['MRR@10']:7.3f} {m['nDCG@10']:8.3f}   [{lo:.2f}, {hi:.2f}]")
    if a.save:
        Path(a.save).mkdir(parents=True, exist_ok=True)
        fn = name.replace(" ", "_").replace("(", "").replace(")", "").replace(",", "")
        Path(a.save, f"{fn}.json").write_text(json.dumps(run, ensure_ascii=False), encoding="utf-8")
