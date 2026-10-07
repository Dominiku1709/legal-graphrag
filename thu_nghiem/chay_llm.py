# -*- coding: utf-8 -*-
"""
chay_llm.py - CHAY 2 BASELINE + HE DE XUAT tren 1 hoac nhieu LLM (Chuong 21, RQ3).

Cau hinh (cung bo cau hoi, cung SYSTEM prompt cho B1/P de chi khac o phan truy hoi va kiem tra):
  B0        Hoi thang LLM, khong truy hoi (SYSTEM_CLOSED + danh sach 12 van ban). Do LLM "tu nho" luat den dau.
  B1        RAG chuan: 5 passage dau cua retriever tang 1 -> LLM. Khong do thi, khong loc hieu luc, khong kiem tra.
  P-đồ thị  He de xuat bo phan do thi (e=0): co ngay ap dung, kiem tra trich dan, sinh lai 1 lan, du phong.  (ablation)
  P         He de xuat day du: tang 1 + dinh kem do thi (m=5, e=3) + ngay ap dung + kiem tra + sinh lai + du phong.
Moi cau tra loi (ca B0, B1) deu duoc chay citation_check DE DO - nhung chi P/P-do thi DUNG ket qua do de sua/tu choi.

Mo hinh: dang "<cong>:<ten>" (xem src/llm_backends.py), vd
  --models gemini:gemini-2.5-flash vllm:Qwen/Qwen3-8B
  --models extractive          (khong goi LLM: B1/P dung bo sinh trich nguyen van - chay duoc ngay, de thu duong ong)
Chay lai an toan: cau nao da co trong file ket qua thi bo qua (API loi giua chung chi can chay lai lenh cu).

  python thu_nghiem/chay_llm.py --qa data/qa/qa_thu.jsonl --models extractive
  python thu_nghiem/chay_llm.py --qa data/qa/qa_test.jsonl --models gemini:gemini-2.5-flash vllm:Qwen/Qwen3-8B
  python thu_nghiem/danh_gia_llm.py --runs data/runs/llm      -> bang ket qua + KTC 95% + McNemar
"""
import argparse
import json
import re
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from answer_gen import REFUSAL, build_prompt, build_prompt_closed, generate_extractive  # noqa: E402
from citation_check import check  # noqa: E402
from evaluate_retrieval import load_qa  # noqa: E402
from pipeline import LegalQA  # noqa: E402

CONFIGS = ["B0", "B1", "P-đồ thị", "P"]


TEN_FILE = {"B0": "B0", "B1": "B1", "P-đồ thị": "P_khong_do_thi", "P": "P"}


def slug(x):
    return TEN_FILE.get(x) or re.sub(r"[^A-Za-z0-9._-]+", "_", x)


def run_one(cfg, model, q, sysP, sysN, docs, dense):
    """Tra ve 1 dong ket qua. sysP / sysN: LegalQA cho P va P-do thi (dung chung chi muc)."""
    from llm_backends import call
    llm = model != "extractive"
    base = {"qid": q["qid"], "cau_hinh": cfg, "model": model, "question": q["question"]}
    if cfg == "B0":
        if not llm:
            return None
        s, u = build_prompt_closed(q["question"], docs, q.get("as_of"))
        r = call(model, s, u)
        rep = check(r["text"], None, sysP.g, sysP.vt, lambda u: sysP.valid_at(u, q.get("as_of")))   # bo qua E2
        return base | {"context": [], "answer": r["text"], "check": rep, "trang_thai": "tra_loi", "tries": 1,
                       "fallback": False, "in_tok": r["in_tok"], "out_tok": r["out_tok"], "ms": r["ms"],
                       "tham_so": r["tham_so"]}
    if cfg == "B1":
        hits = (sysP.first_stage(q["question"], 5) if dense else sysP.bm25.search(q["question"], 5))
        ctx = [{"id": d, "text": sysP.text[d]} for d, _ in hits]
        if llm:
            s, u = build_prompt(q["question"], ctx)
            r = call(model, s, u)
            ans, tok = r["text"], (r["in_tok"], r["out_tok"], r["ms"], r["tham_so"])
        else:
            ans, tok = generate_extractive(q["question"], ctx), (0, 0, 0, {})
        rep = check(ans, {c["id"] for c in ctx}, sysP.g, sysP.vt, lambda u: sysP.valid_at(u, q.get("as_of")))
        return base | {"context": [c["id"] for c in ctx], "answer": ans, "check": rep, "trang_thai": "tra_loi",
                       "tries": 1, "fallback": False, "in_tok": tok[0], "out_tok": tok[1], "ms": tok[2], "tham_so": tok[3]}
    sysX = sysP if cfg == "P" else sysN
    r = sysX.answer(q["question"], as_of=q.get("as_of"))
    calls = r["usage"]["lan_goi"]
    return base | {"context": [c["id"] for c in r["context"]], "answer": r["answer"], "check": r["check"],
                   "first": r["first"], "trang_thai": r["trang_thai"], "tries": r["tries"], "fallback": r["fallback"],
                   "in_tok": r["usage"]["in_tok"], "out_tok": r["usage"]["out_tok"],
                   "ms": r["ms"]["total"], "tham_so": calls[0]["tham_so"] if calls else {}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--qa", default=str(ROOT / "data" / "qa" / "qa_thu.jsonl"))
    ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--configs", nargs="+", default=CONFIGS)
    ap.add_argument("--dense_model", help="bi-encoder cho tang 1 (Chuong 15). Bo trong = BM25")
    ap.add_argument("--out", default=str(ROOT / "data" / "runs" / "llm"))
    ap.add_argument("--gioi-han", type=int, default=0)
    a = ap.parse_args()
    qa = load_qa(a.qa)[: a.gioi_han or None]
    docs = json.loads((ROOT / "data" / "corpus" / "documents.json").read_text(encoding="utf-8"))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for model in a.models:
        gen = "extractive" if model == "extractive" else "llm"
        sysP = LegalQA({"generator": gen, "model": model, "dense_model": a.dense_model, "log": None})
        sysN = LegalQA({"generator": gen, "model": model, "e": 0, "log": None}, graph=sysP.g)
        sysN.bm25, sysN.dense = sysP.bm25, sysP.dense                       # dung chung chi muc
        for cfg in a.configs:
            f = out / f"{slug(cfg)}__{slug(model)}.jsonl"
            done = {json.loads(x)["qid"] for x in f.read_text(encoding="utf-8").splitlines()} if f.exists() else set()
            n_new = 0
            for q in qa:
                if q["qid"] in done:
                    continue
                row = run_one(cfg, model, q, sysP, sysN, docs, bool(a.dense_model))
                if row is None:
                    break
                row |= {"gold": q["gold"], "support": q["support"], "type": q["type"], "hops": q["hops"],
                        "needs_graph": q["needs_graph"], "gold_answer": q["answer"],
                        "refused": REFUSAL in row["answer"], "cited": row["check"]["trich_dan"]}   # "cited": cho human_eval.py
                with open(f, "a", encoding="utf-8") as fh:
                    fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                n_new += 1
            print(f"{cfg:9s} {model:30s} +{n_new} cau -> {f.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
