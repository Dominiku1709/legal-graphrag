# -*- coding: utf-8 -*-
"""ch19_sinh_dev.py - Chuong 19 tren DEV: sinh cau tra loi bang LLM qua dung pipeline.LegalQA.answer (cau hinh da chot
o docs/ch18/chot_cau_hinh.md), ghi ca ban nhap dau (truoc kiem tra) va ban cuoi (sau chinh sach 19.4).

CHI DEV (data/qa/qa_dev.jsonl, 50 cau). Khong doc qa_test. Ke hoach ghi truoc: docs/ch19/ke_hoach_dev.md.
Tang 1 vector lay tu xep hang NB5 (giong Ch.18, chay CPU); chi LLM can GPU.

Chay:
  python finetune/ch19_sinh_dev.py --model ollama:qwen3.5:4b [--qid Q021 Q025] [--ra ten_file]
  python finetune/ch19_sinh_dev.py --model gia:mau      # thu duong ong khong can LLM (backend gia, xem duoi)
-> finetune/ket_qua/ch19/sinh_<ten>.jsonl (moi dong 1 cau; chay tiep duoc neu bi ngat) + sinh_<ten>.meta.json
"""
import argparse
import hashlib
import json
import platform
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "finetune"))
import answer_gen  # noqa: E402
import llm_backends  # noqa: E402
import pipeline  # noqa: E402
from ch18_graphrag_dev import he_thong  # noqa: E402

OUT = ROOT / "finetune" / "ket_qua" / "ch19"


def _gia(system, user, kieu="mau"):
    """Backend GIA de thu duong ong (khong phai ket qua): tra loi bang cau dau cua doan dau, trich dung ma.
    kieu "bia": trich ma khong ton tai (de thu nhanh sinh lai -> du phong). Chi dung cho --model gia:*."""
    blocks = user.split("ĐOẠN LUẬT:\n\n", 1)[1].split("\n\nCÂU HỎI:")[0].split("\n\n")
    ma = blocks[0].split("]")[0].lstrip("[")
    than = blocks[0].split("\n", 1)[1].split(": ", 1)[-1].split(". ")[0].rstrip(".;:")
    if kieu == "bia":
        ma = "L91_2025.D99.K9"
    return {"text": f"{than} [{ma}].", "in_tok": len(user) // 4, "out_tok": 30, "stop": "gia", "tham_so": {"gia": True}}


_CALL_THAT = llm_backends.call                           # giu ham goc truoc khi thay (tranh de quy vo han - loi NB9 v1 lan 1)


def call_co_gia(model, system, user, max_tokens=600):
    if model.startswith("gia:"):
        t0 = time.perf_counter()
        r = _gia(system, user, model.split(":", 1)[1])
        r.update(ms=round((time.perf_counter() - t0) * 1000, 1), model=model)
        return r
    return _CALL_THAT(model, system, user, max_tokens)


def sha(s):
    return hashlib.sha1(s.encode("utf-8")).hexdigest()[:12]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--qid", nargs="*", help="chi chay cac cau nay (mac dinh: ca 50 cau dev)")
    ap.add_argument("--ra", help="ten file ra (mac dinh: theo model)")
    ap.add_argument("--prompt", choices=("v1", "v2"), default=answer_gen.PROMPT_VERSION,
                    help="phien ban SYSTEM prompt (mac dinh = PROMPT_VERSION trong answer_gen.py)")
    ap.add_argument("--ngu_canh", choices=("v1", "v2"), default=answer_gen.NGU_CANH_VERSION,
                    help="cach trinh bay doan luat (answer_gen.NGU_CANH_VERSION; v1 = nhu Ch.19 20/10, v2 = 25/10)")
    ap.add_argument("--trich", choices=("v1", "v2"), default=answer_gen.TRICH_VERSION,
                    help="cach trich nguyen van khi du phong (answer_gen.TRICH_VERSION; v1 = nhu 20/10)")
    a = ap.parse_args()
    answer_gen.NGU_CANH_VERSION = a.ngu_canh
    answer_gen.TRICH_VERSION = a.trich
    answer_gen.SYSTEM = {"v1": answer_gen.SYSTEM_V1, "v2": answer_gen.SYSTEM_V2}[a.prompt]   # build_prompt doc bien toan cuc nay
    answer_gen.PROMPT_VERSION = a.prompt
    llm_backends.call = call_co_gia                       # pipeline goi llm_backends.call -> cho phep backend gia
    ten = a.ra or a.model.replace(":", "_").replace("/", "_")
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"sinh_{ten}.jsonl"

    he, qa = he_thong()
    he.cfg.update(generator="llm", model=a.model, log=None)
    assert he.cfg["m"] == 5 and he.cfg["e"] == 3 and he.cfg["n_seed"] == 3 and he.cfg["regenerate"] and he.cfg["only_valid"]
    da_co = {json.loads(x)["qid"] for x in open(out, encoding="utf-8")} if out.exists() else set()
    chon = [q for q in qa if (not a.qid or q["qid"] in a.qid) and q["qid"] not in da_co]
    meta = {"model": a.model, "prompt_version": answer_gen.PROMPT_VERSION, "ngu_canh_version": answer_gen.NGU_CANH_VERSION,
            "trich_version": answer_gen.TRICH_VERSION, "sha_system": sha(answer_gen.SYSTEM),
            "sha_strict": sha(pipeline.STRICT), "cau_hinh": {k: he.cfg[k] for k in ("m", "e", "n_seed", "rrf_k", "rrf_n",
                                                                                   "rrf_w", "max_tokens", "regenerate", "only_valid")},
            "python": platform.python_version(), "bat_dau": time.strftime("%Y-%m-%d %H:%M:%S")}
    print(json.dumps(meta, ensure_ascii=False), flush=True)
    print(f"{len(chon)} cau can chay ({len(da_co)} cau da co trong {out.name})", flush=True)
    with open(out, "a", encoding="utf-8") as f:
        for i, q in enumerate(chon, 1):
            r = he.answer(q["question"], as_of=q["as_of"])
            sys_p, user_p = answer_gen.build_prompt(r["analysis"]["text_norm"],
                                                    [{**c, "text": he.text[c["id"]]} for c in r["context"]], r["as_of"])
            rec = {"qid": q["qid"], "type": q["type"], "as_of": r["as_of"], "gold": q["gold"], "support": q["support"],
                   "context": [{"id": c["id"], "nguon": c.get("nguon")} for c in r["context"]],
                   "prompt_user_sha": sha(user_p), "first": r["first"], "final_answer": r["answer"], "check": r["check"],
                   "trang_thai": r["trang_thai"], "tries": r["tries"], "fallback": r["fallback"], "usage": r["usage"],
                   "ms": r["ms"], "prompt_version": answer_gen.PROMPT_VERSION, "ngu_canh_version": answer_gen.NGU_CANH_VERSION,
                   "model": a.model}
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            f.flush()
            loi = sorted({e[0] for e in r["first"]["check"]["loi"]})
            print(f"[{i}/{len(chon)}] {q['qid']} {r['trang_thai']:8s} lan={r['tries']} loi_lan1={loi} "
                  f"{r['ms']['total'] / 1000:.1f}s", flush=True)
    meta["ket_thuc"] = time.strftime("%Y-%m-%d %H:%M:%S")
    (OUT / f"sinh_{ten}.meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
