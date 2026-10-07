# -*- coding: utf-8 -*-
"""
pipeline.py - Ghep toan bo he thong hoi-dap (Chuong 20):
  cau hoi -> tien xu ly (Ch.17) -> truy hoi tang 1 (Ch.13-16) -> mo rong do thi, dinh kem (Ch.18)
          -> sinh cau tra loi (Ch.19) -> kiem tra trich dan -> (neu khong dat) sinh lai 1 lan -> du phong trich nguyen van
Cau hinh qua dict CONFIG; moi lan tra loi ghi 1 dong vao logs/qa_log.jsonl.

DAU RA (dict, xem BAO_CAO_PHUONG_PHAP.md muc 3 - dac ta dau ra):
  trang_thai   : "tra_loi" (LLM, da qua kiem tra) | "du_phong" (trich nguyen van) | "tu_choi"
  answer       : cau tra loi, moi cau khang dinh co [ma] ; them dong mien tru o cuoi (tru khi tu choi)
  citations    : [{id, vi_tri, van_ban, text, status, hieu_luc_tu, nguon, ly_do}] - nguyen van doan duoc trich
  check        : {dat, loi, canh_bao, trich_dan} cua cau tra loi CUOI CUNG
  context      : ngu canh da dua LLM [{id, nguon, ly_do}] ; analysis: ket qua Ch.17 ; as_of ; tries ; fallback
  usage        : {model, in_tok, out_tok} cong don cac lan goi LLM ; ms : thoi gian
"""
import json
import time
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
import sys  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from answer_gen import DISCLAIMER, REFUSAL, build_prompt, generate_extractive  # noqa: E402
from citation_check import check, unit_texts  # noqa: E402
from graph_api import NxGraph  # noqa: E402
from graph_retrieval import build_context  # noqa: E402
from passages import build_passages, load_units  # noqa: E402
from query_preprocess import analyze  # noqa: E402
from retrievers import BM25Retriever, rrf  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CONFIG = {
    "generator": "extractive",        # "llm" khi co API key / may chu mo hinh mo
    "model": "gemini:gemini-2.5-flash",    # dang <cong>:<ten> (xem llm_backends.py); LLM-B: "vllm:Qwen/Qwen3-8B"
    "max_tokens": 600,
    "dense_model": None,              # duong dan retriever Chuong 15; None = chi BM25
    "m": 5, "e": 3, "n_seed": 3,      # ngu canh: 5 passage tang 1 + toi da 3 passage mo rong do thi
    "only_valid": True,               # loc van ban KHONG co hieu luc tai ngay ap dung (as_of)
    "regenerate": True,               # sinh lai 1 lan neu khong qua kiem tra
    "log": str(ROOT / "logs" / "qa_log.jsonl"),
}
STRICT = "\n(Lưu ý: CHỈ trích mã có trong ĐOẠN LUẬT; chép đúng con số và giữ nguyên chữ \"không\"/ngoại lệ như đoạn luật.)"


def vi_tri(uid, short):
    """L91_2025.D23.K1.Pa -> 'điểm a khoản 1 Điều 23 Luật BVDLCN 2025'."""
    parts = uid.split(".")
    out = []
    for p in reversed(parts[1:]):
        if p.startswith("P"):
            out.append("điểm " + ("đ" if p[1:] == "dd" else p[1:]))
        elif p.startswith("K"):
            out.append("khoản " + p[1:])
        elif p.startswith("D"):
            out.append("Điều " + p[1:])
        elif p.startswith("C"):
            out.append("Chương " + p[1:])
        elif p.startswith("M"):
            out.append("Mục " + p[1:])
    return " ".join(out + [short.get(parts[0], parts[0])])


class LegalQA:
    def __init__(self, config=None, graph=None):
        self.cfg = {**CONFIG, **(config or {})}
        units = load_units()
        self.P = build_passages(units)
        self.text = {p["id"]: p["text"] for p in self.P}
        self.raw = {u["id"]: u["text"] for u in units}
        self.vt = unit_texts(units)                      # van ban doi chieu cho kiem tra trich dan
        self.status = {u["id"]: u["status"] for u in units}
        self.docs = {d["doc_id"]: d for d in json.loads((ROOT / "data" / "corpus" / "documents.json").read_text(encoding="utf-8"))}
        self.short = {k: d["short_title"] for k, d in self.docs.items()}
        self._status_t = {}
        self.ids = set(self.text)
        self.bm25 = BM25Retriever().index(self.P)
        self.dense = None
        if self.cfg["dense_model"]:
            from retrievers import DenseRetriever
            self.dense = DenseRetriever(self.cfg["dense_model"]).index(self.P)
        self.g = graph or NxGraph()

    def valid_at(self, uid, t):
        """Van ban chua ma `uid` co hieu luc tai ngay t (YYYY-MM-DD): hieu_luc_tu <= t < het_hieu_luc (neu co)."""
        d = self.docs.get(uid.split(".")[0])
        if not d or not t:
            return bool(d) and self.status.get(uid) != "het_hieu_luc"
        return (d.get("effective_from") or "0000") <= t and (not d.get("effective_to") or t < d["effective_to"])

    def status_at(self, t):
        """{passage_id: con_hieu_luc | het_hieu_luc} TAI NGAY t (luu dem theo ngay). Dung cho bo loc hieu luc (RQ4)."""
        if t not in self._status_t:
            self._status_t[t] = {pid: "con_hieu_luc" if self.valid_at(pid, t) else "het_hieu_luc" for pid in self.ids}
        return self._status_t[t]

    def luu_y_hieu_luc(self, info):
        """Cau hoi nhac toi van ban KHONG con hieu luc tai ngay ap dung (vd Luat ANM 2018, NĐ 13/2023 - lop lich su,
        chi co metadata) -> cau luu y neu ro ngay het hieu luc va van ban thay the (RQ4)."""
        d = self.docs.get(info.get("doc_hint") or "")
        t = info.get("as_of")
        if not d or not t or (d.get("effective_to") is None or t < d["effective_to"]):
            return ""
        moi = [self.docs[x]["title"] for x in d.get("replaced_by", []) if x in self.docs]
        return (f"Lưu ý: {d['title']} đã hết hiệu lực từ ngày {d['effective_to']}"
                + (f", được thay thế bởi {', '.join(moi)}" if moi else "") + ". Câu trả lời dưới đây theo văn bản đang có hiệu lực.")

    def first_stage(self, q, k=50):
        if not self.dense:
            return self.bm25.search(q, k)
        return rrf([self.bm25.search(q, k), self.dense.search(q, k)], top=k)

    def _generate(self, question, ctx, as_of, strict=False):
        """-> (text, usage | None)"""
        if self.cfg["generator"] == "llm":
            from llm_backends import call
            system, user = build_prompt(question + (STRICT if strict else ""), ctx, as_of)
            r = call(self.cfg["model"], system, user, self.cfg["max_tokens"])
            return r["text"], {"in_tok": r["in_tok"], "out_tok": r["out_tok"], "ms": r["ms"], "tham_so": r["tham_so"]}
        return generate_extractive(question, ctx), None

    def retrieve(self, question, as_of=None):
        info = analyze(question)
        if as_of:
            info["as_of"] = as_of
        status = self.status_at(info["as_of"]) if self.cfg["only_valid"] else self.status
        ctx_ids = build_context(info["text_norm"], self.first_stage, self.g, self.ids, status, info["refs"],
                                m=self.cfg["m"], e=self.cfg["e"], n_seed=self.cfg["n_seed"],
                                cfg={"only_valid": self.cfg["only_valid"]})
        return info, ctx_ids, [{**c, "text": self.text[c["id"]]} for c in ctx_ids]

    def answer(self, question, as_of=None):
        t0 = time.perf_counter()
        info, ctx_ids, ctx = self.retrieve(question, as_of)
        cset = {c["id"] for c in ctx}
        t1 = time.perf_counter()
        usage = {"model": self.cfg["model"] if self.cfg["generator"] == "llm" else "extractive", "in_tok": 0, "out_tok": 0,
                 "lan_goi": []}

        hl = (lambda uid: self.valid_at(uid, info["as_of"]))     # E3 theo ngay ap dung

        def gen(strict=False):
            text, u = self._generate(info["text_norm"], ctx, info["as_of"], strict)
            if u:
                usage["in_tok"] += u["in_tok"]
                usage["out_tok"] += u["out_tok"]
                usage["lan_goi"].append(u)
            return text, check(text, cset, self.g, self.vt, hl)

        if ctx:
            ans, rep = gen()
            tries = 1
        else:                                            # khong con passage nao co hieu luc tai as_of -> tu choi, khong goi LLM
            ans, rep, tries = REFUSAL, check(REFUSAL, cset, self.g, self.vt), 0
        first = {"answer": ans, "check": rep}           # ban nhap dau tien - de do "truoc kiem tra" (ablation)
        if not rep["dat"] and self.cfg["generator"] == "llm" and self.cfg["regenerate"]:
            ans, rep = gen(strict=True)
            tries = 2
        fallback = False
        if not rep["dat"]:
            ans = generate_extractive(question, ctx)
            rep = check(ans, cset, self.g, self.vt, hl)
            fallback = True
        luu_y = self.luu_y_hieu_luc(info)
        refused = REFUSAL in ans
        trang_thai = "tu_choi" if refused else ("du_phong" if fallback or self.cfg["generator"] != "llm" else "tra_loi")
        nguon = {c["id"]: c for c in ctx_ids}
        cits = []
        for cid in rep["trich_dan"]:
            doc = self.docs.get(cid.split(".")[0], {})
            c = nguon.get(cid, {})
            cits.append({"id": cid, "vi_tri": vi_tri(cid, self.short), "van_ban": doc.get("title"),
                         "text": self.raw.get(cid, ""), "status": self.status.get(cid),
                         "hieu_luc_tu": doc.get("effective_from"), "nguon": c.get("nguon"), "ly_do": c.get("ly_do")})
        out = {
            "question": question, "as_of": info["as_of"], "trang_thai": trang_thai,
            "answer": (luu_y + "\n\n" if luu_y else "") + ans + ("" if refused else f"\n\n{DISCLAIMER}"),
            "luu_y_hieu_luc": luu_y,
            "citations": cits, "context": ctx_ids, "analysis": info, "check": rep, "first": first,
            "tries": tries, "fallback": fallback, "usage": usage,
            "ms": {"retrieval": round((t1 - t0) * 1000, 1), "total": round((time.perf_counter() - t0) * 1000, 1)},
        }
        if self.cfg["log"]:
            Path(self.cfg["log"]).parent.mkdir(parents=True, exist_ok=True)
            with open(self.cfg["log"], "a", encoding="utf-8") as f:
                f.write(json.dumps({k: out[k] for k in ("question", "answer", "trang_thai", "tries", "fallback", "ms")} |
                                   {"cited": rep["trich_dan"], "loi": rep["loi"],
                                    "in_tok": usage["in_tok"], "out_tok": usage["out_tok"]}, ensure_ascii=False) + "\n")
        return out


if __name__ == "__main__":
    qa = LegalQA({"log": None})
    r = qa.answer(" ".join(sys.argv[1:]) or "Bị lộ dữ liệu khách hàng thì phải báo cho ai trong bao lâu?")
    print(json.dumps({k: r[k] for k in ("question", "as_of", "trang_thai", "answer", "citations", "check", "tries",
                                        "fallback", "usage", "ms")}, ensure_ascii=False, indent=1))
