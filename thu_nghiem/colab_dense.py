# -*- coding: utf-8 -*-
"""
colab_dense.py - BASELINE TRUY HOI DANG VECTOR (dense) - CHAY TREN COLAB (can tai mo hinh tu HuggingFace + GPU).
Bo sung cho thu_nghiem/chay_truy_hoi.py (BM25/TF-IDF/LSA chay duoc o may khong co mang).

Mo hinh mac dinh (chua fine-tune, dung lam baseline cho phan cua Minh):
  bkai   bkai-foundation-models/vietnamese-bi-encoder   (PhoBERT, da huan luyen truy hoi; dau vao TACH TU)
  e5     intfloat/multilingual-e5-base                  (tien to "query: " / "passage: ", khong tach tu)
  bgem3  BAAI/bge-m3                                    (da ngon ngu, khong tach tu)
  phobert vinai/phobert-base-v2                         (PhoBERT THO, mean pooling, chua huan luyen truy hoi - can duoi)
  + --them <duong_dan_mo_hinh_fine_tune>                (PhoBERT fine-tune cua Minh, Chuong 15)
Moi mo hinh: R@1/5/10, MRR@10, nDCG@10 + KTC 95%, va RRF(BM25, mo hinh) (= truy hoi lai, Chuong 16).

  python thu_nghiem/colab_dense.py --qa data/qa/qa_thu.jsonl                 # 4 mo hinh mac dinh
  python thu_nghiem/colab_dense.py --models bkai --them /content/phobert_ft  # + mo hinh fine-tune
  python thu_nghiem/colab_dense.py --chi-dem-token                           # chi dem token PhoBERT that cua 4.056 passage
-> thu_nghiem/ket_qua/truy_hoi_dense.md, data/runs/thu_dense_<ten>.json, (token_phobert.md)
"""
import argparse
import json
import statistics as st
import sys
import time
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from evaluate_retrieval import bootstrap_ci, evaluate, load_qa, paired_bootstrap  # noqa: E402
from passages import build_passages, load_units  # noqa: E402
from retrievers import BM25Retriever, DenseRetriever, rrf  # noqa: E402

MODELS = {
    "bkai": dict(name="bkai-foundation-models/vietnamese-bi-encoder", segment_input=True, max_len=256),
    "e5": dict(name="intfloat/multilingual-e5-base", segment_input=False, q_prefix="query: ", p_prefix="passage: ", max_len=512),
    "bgem3": dict(name="BAAI/bge-m3", segment_input=False, max_len=512),
    "phobert": dict(name="vinai/phobert-base-v2", segment_input=True, max_len=256),
}
OUT = ROOT / "thu_nghiem" / "ket_qua"


def dem_token_phobert(P):
    from transformers import AutoTokenizer
    from text_norm import normalize_text, segment
    tok = AutoTokenizer.from_pretrained("vinai/phobert-base-v2")
    n = [len(tok(segment(normalize_text(p["text"])))["input_ids"]) for p in P]   # da gom <s> </s>
    over = sum(x > 256 for x in n)
    q = sorted(n)
    md = ["# Số token PhoBERT thật của passage (vinai/phobert-base-v2, đầu vào tách từ pyvi)", "",
          f"| Passage | TB | Trung vị | P95 | Max | > 256 token |", "|---|---|---|---|---|---|",
          f"| {len(n):,} | {st.mean(n):.0f} | {st.median(n):.0f} | {q[int(.95 * (len(q) - 1))]} | {max(n)} | "
          f"{over} ({over / len(n):.1%}) |", "",
          "So với ước lượng trong token.md (khoảng thấp = số từ, cao = số âm tiết)."]
    (OUT / "token_phobert.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--qa", default=str(ROOT / "data" / "qa" / "qa_thu.jsonl"))
    ap.add_argument("--models", nargs="*", default=list(MODELS))
    ap.add_argument("--them", nargs="*", default=[], help="duong dan mo hinh fine-tune (sentence-transformers, dau vao tach tu)")
    ap.add_argument("--chi-dem-token", action="store_true")
    ap.add_argument("--batch", type=int, default=64)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    P = build_passages(load_units())
    if a.chi_dem_token:
        return dem_token_phobert(P)
    qa = load_qa(a.qa)
    bm = BM25Retriever().index(P)
    runs = {"BM25": {q["qid"]: [d for d, _ in bm.search(q["question"], 50)] for q in qa}}
    specs = {k: MODELS[k] for k in a.models} | {Path(p).name: dict(name=p, segment_input=True, max_len=256) for p in a.them}
    gio = {}
    for key, spec in specs.items():
        t0 = time.time()
        r = DenseRetriever(spec["name"], segment_input=spec["segment_input"], q_prefix=spec.get("q_prefix", ""),
                           p_prefix=spec.get("p_prefix", ""), max_len=spec["max_len"], batch=a.batch).index(P)
        gio[key] = time.time() - t0
        runs[key] = {q["qid"]: [d for d, _ in r.search(q["question"], 50)] for q in qa}
        runs[f"RRF(BM25, {key})"] = {q["qid"]: [d for d, _ in rrf([bm.search(q["question"], 50), r.search(q["question"], 50)])]
                                     for q in qa}
        print(f"{key}: {gio[key]:.0f}s", flush=True)
    md = ["# Baseline truy hồi dạng vector (chạy trên Colab)", "",
          f"Corpus {len(P):,} passage; bộ câu hỏi `{Path(a.qa).name}` ({sum(1 for q in qa if q['gold'])} câu có căn cứ).", "",
          "| Hệ thống | R@1 | R@5 | R@10 | MRR@10 | nDCG@10 | R@5 KTC 95% | p (R@5 > BM25) | Mã hoá corpus |",
          "|---|---|---|---|---|---|---|---|---|"]
    rows_all = {}
    for n, run in runs.items():
        m, rows = evaluate(run, qa)
        rows_all[n] = rows
        lo, hi = bootstrap_ci(rows, "R@5")
        p = "—" if n == "BM25" else f"{paired_bootstrap(rows, rows_all['BM25'], 'R@5')[1]:.3f}"
        md.append(f"| {n} | {m['R@1']:.3f} | {m['R@5']:.3f} | {m['R@10']:.3f} | {m['MRR@10']:.3f} | {m['nDCG@10']:.3f} | "
                  f"[{lo:.2f}; {hi:.2f}] | {p} | {gio.get(n, 0):.0f}s |" if n in gio or n == "BM25" else
                  f"| {n} | {m['R@1']:.3f} | {m['R@5']:.3f} | {m['R@10']:.3f} | {m['MRR@10']:.3f} | {m['nDCG@10']:.3f} | "
                  f"[{lo:.2f}; {hi:.2f}] | {p} | — |")
        safe = n.replace(" ", "").replace("(", "_").replace(")", "").replace(",", "_")
        (ROOT / "data" / "runs" / f"thu_dense_{safe}.json").write_text(json.dumps(run, ensure_ascii=False), encoding="utf-8")
    (OUT / "truy_hoi_dense.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
