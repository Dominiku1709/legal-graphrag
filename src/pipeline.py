# -*- coding: utf-8 -*-
"""
pipeline.py - Ghep toan bo he thong hoi-dap (Chuong 20):
  cau hoi -> tien xu ly (Ch.17) -> truy hoi tang 1 (Ch.13-16) -> mo rong do thi, dinh kem (Ch.18)
          -> sinh cau tra loi (Ch.19) -> kiem tra trich dan -> (neu khong dat) sinh lai 1 lan -> du phong trich nguyen van
Cau hinh qua dict CONFIG; moi lan tra loi ghi 1 dong vao logs/qa_log.jsonl.
"""
import json
import time
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
import sys  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from answer_gen import DISCLAIMER, REFUSAL, generate_extractive, generate_llm  # noqa: E402
from citation_check import check  # noqa: E402
from graph_api import NxGraph  # noqa: E402
from graph_retrieval import build_context  # noqa: E402
from passages import build_passages, load_units  # noqa: E402
from query_preprocess import analyze  # noqa: E402
from retrievers import BM25Retriever, rrf  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CONFIG = {
    "generator": "extractive",        # "llm" khi co API key
    "dense_model": None,              # duong dan retriever Chuong 15; None = chi BM25
    "m": 5, "e": 3, "n_seed": 3,      # ngu canh: 5 passage tang 1 + toi da 3 passage mo rong do thi
    "only_valid": True,
    "log": str(ROOT / "logs" / "qa_log.jsonl"),
}


class LegalQA:
    def __init__(self, config=None, graph=None):
        self.cfg = {**CONFIG, **(config or {})}
        units = load_units()
        self.P = build_passages(units)
        self.text = {p["id"]: p["text"] for p in self.P}
        self.raw = {u["id"]: u["text"] for u in units}
        self.status = {p["id"]: p["status"] for p in self.P}
        self.ids = set(self.text)
        self.bm25 = BM25Retriever().index(self.P)
        self.dense = None
        if self.cfg["dense_model"]:
            from retrievers import DenseRetriever
            self.dense = DenseRetriever(self.cfg["dense_model"]).index(self.P)
        self.g = graph or NxGraph()

    def first_stage(self, q, k=50):
        if not self.dense:
            return self.bm25.search(q, k)
        return rrf([self.bm25.search(q, k), self.dense.search(q, k)], top=k)

    def _generate(self, question, ctx, as_of, strict=False):
        if self.cfg["generator"] == "llm":
            q = question + ("\n(Lưu ý: CHỈ trích mã có trong ĐOẠN LUẬT; chép đúng con số.)" if strict else "")
            return generate_llm(q, ctx, as_of)
        return generate_extractive(question, ctx)

    def answer(self, question):
        t0 = time.perf_counter()
        info = analyze(question)
        ctx_ids = build_context(info["text_norm"], self.first_stage, self.g, self.ids, self.status, info["refs"],
                                m=self.cfg["m"], e=self.cfg["e"], n_seed=self.cfg["n_seed"],
                                cfg={"only_valid": self.cfg["only_valid"]})
        ctx = [{**c, "text": self.text[c["id"]]} for c in ctx_ids]
        t1 = time.perf_counter()
        ans = self._generate(info["text_norm"], ctx, info["as_of"])
        rep = check(ans, {c["id"] for c in ctx}, self.g, self.raw)
        tries = 1
        if not rep["dat"] and self.cfg["generator"] == "llm":
            ans = self._generate(info["text_norm"], ctx, info["as_of"], strict=True)
            rep = check(ans, {c["id"] for c in ctx}, self.g, self.raw)
            tries = 2
        fallback = False
        if not rep["dat"]:
            ans = generate_extractive(question, ctx)
            rep = check(ans, {c["id"] for c in ctx}, self.g, self.raw)
            fallback = True
        out = {
            "question": question, "answer": ans + ("" if REFUSAL in ans else f"\n\n{DISCLAIMER}"),
            "citations": [{"id": c, "text": self.raw.get(c, ""), "status": self.status.get(c)} for c in rep["trich_dan"]],
            "context": ctx_ids, "analysis": info, "check": rep, "tries": tries, "fallback": fallback,
            "ms": {"retrieval": round((t1 - t0) * 1000, 1), "total": round((time.perf_counter() - t0) * 1000, 1)},
        }
        if self.cfg["log"]:
            Path(self.cfg["log"]).parent.mkdir(parents=True, exist_ok=True)
            with open(self.cfg["log"], "a", encoding="utf-8") as f:
                f.write(json.dumps({k: out[k] for k in ("question", "answer", "tries", "fallback", "ms")} |
                                   {"cited": rep["trich_dan"], "loi": rep["loi"]}, ensure_ascii=False) + "\n")
        return out


if __name__ == "__main__":
    qa = LegalQA()
    r = qa.answer(" ".join(sys.argv[1:]) or "Bị lộ dữ liệu khách hàng thì phải báo cho ai trong bao lâu?")
    print(r["answer"])
    print("Can cu:", [c["id"] for c in r["citations"]], "| ms:", r["ms"])
