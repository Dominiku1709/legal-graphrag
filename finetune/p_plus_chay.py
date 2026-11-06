# -*- coding: utf-8 -*-
"""p_plus_chay.py - chay P va P+ tren bo cau hoi tu nhien (docs/p_plus/ke_hoach.md muc 5, 7, 8).

  python finetune/p_plus_chay.py --tap dev --he P P+ [--qa data/qa_tu_nhien/qa_tu_nhien.jsonl] [--qid N001 N002]
  -> data/runs/e2e_<he>_tu_nhien_<tap>.jsonl + .meta.json   (nam trong .gitignore; chi commit ma bam)

  P  = LegalQA cau hinh chot Ch.18-19 (RRF BM25 + PhoBERT F1-D2-s42, GraphRAG m5/e3/n_seed3, prompt v2, max_tokens 600).
  P+ = pipeline_plus.LegalQAPlus(tach_cau = True, prompt = "v3") theo docs/p_plus/dac_ta.md.
  Ca hai: cung phien, cung Qwen3.5-4B, temperature 0, seed 42, num_ctx 8192, keep_alive 0; phien ban Ollama ghi vao meta.
  --tap test: TU CHOI neu chua co tag p-plus-chot (HEAD chua tag, file P+ khong doi tu tag), chua co dong "DA DUYET:"
  trong docs/p_plus/ke_hoach.md, ma_bam_chot --kiem khong dat, co --qid, thieu P hoac P+, hoac file ket qua da ton tai.
"""
import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
RUNS = ROOT / "data" / "runs"
QA_MAC_DINH = ROOT / "data" / "qa_tu_nhien" / "qa_tu_nhien.jsonl"
KE_HOACH = ROOT / "docs" / "p_plus" / "ke_hoach.md"
TAG = "p-plus-chot"
FILE_P_PLUS = ("src/pipeline_plus.py", "src/query_rewrite.py")
HE = ("P", "P+")
# Nhu NB10: seed 42, num_ctx 8192, keep_alive 0 (khong dung bo nho dem prompt giua cac cau). setdefault: dat khac truoc khi chay.
os.environ.setdefault("LLM_SEED", "42")
os.environ.setdefault("OLLAMA_NUM_CTX", "8192")
os.environ.setdefault("OLLAMA_REQ_KEEP_ALIVE", "0")


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)


def kiem_tap_test(a, ke_hoach=KE_HOACH):
    """Dieu kien chay test (ke_hoach.md muc 7.5, 8). Sai -> sys.exit voi ly do."""
    if a.qid:
        sys.exit("DUNG: --qid khong dung voi tap test (chay ca bo mot lan).")
    if set(a.he) != set(HE):
        sys.exit("DUNG: tap test phai chay P va P+ cung phien (--he P P+).")
    if not git("tag", "-l", TAG).stdout.strip():
        sys.exit(f"DUNG: chua co tag {TAG} - khoa P+ sau vong dev cuoi (ke_hoach.md muc 7.5) roi moi chay test.")
    if git("merge-base", "--is-ancestor", TAG, "HEAD").returncode != 0:
        sys.exit(f"DUNG: HEAD khong chua tag {TAG}.")
    if git("diff", "--quiet", TAG, "--", *FILE_P_PLUS).returncode != 0:
        sys.exit(f"DUNG: {', '.join(FILE_P_PLUS)} da doi so voi tag {TAG}.")
    if not ke_hoach.exists() or not any(d.startswith("DA DUYET:") for d in ke_hoach.read_text(encoding="utf-8").splitlines()):
        sys.exit(f"DUNG: {ke_hoach.relative_to(ROOT)} chua co dong 'DA DUYET:' (nhom tu ghi).")
    if subprocess.run([sys.executable, str(ROOT / "scripts" / "ma_bam_chot.py"), "--kiem"]).returncode != 0:
        sys.exit("DUNG: ma_bam_chot --kiem khong dat (file da chot bi sua).")
    for h in a.he:
        if out_path(h, a.tap).exists():
            sys.exit(f"DUNG: {out_path(h, a.tap).relative_to(ROOT)} da ton tai - tap test chi chay mot lan.")


def out_path(he, tap):
    return RUNS / f"e2e_{he}_tu_nhien_{tap}.jsonl"


def phien_ban_ollama():
    import urllib.request
    base = os.environ.get("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
    base = base if base.startswith("http") else "http://" + base
    try:
        with urllib.request.urlopen(base + "/api/version", timeout=5) as f:
            return json.loads(f.read()).get("version")
    except Exception:  # noqa: BLE001
        try:
            return subprocess.run(["ollama", "--version"], capture_output=True, text=True).stdout.strip() or None
        except OSError:
            return None


def ban_ghi(q, r, he):
    """Mot dong ket qua: du lieu cua cau (y, gold theo y) + ket qua he; khong tinh do do (p_plus_thong_ke.py tinh)."""
    pp = r.get("p_plus") or {}
    return {"qid": q["qid"], "he": he, "tap": q["tap"], "question": q["question"], "kieu": q.get("kieu"),
            "kieu_phu": q.get("kieu_phu", []),
            "y": [{"y_id": y["y_id"], "trong_luat": y["trong_luat"], "gold": y.get("gold", []), "support": y.get("support", [])}
                  for y in q["y"]],
            "context": [{"id": c["id"], "nguon": c.get("nguon"), **({"y_id": c["y_id"]} if "y_id" in c else {})}
                        for c in r["context"]],
            "answer": r["answer"], "cited": r["check"]["trich_dan"], "dat": r["check"]["dat"],
            "loi": sorted({e[0] for e in r["check"].get("loi", [])}),
            "canh_bao": sorted({str(w[0]) for w in r["check"].get("canh_bao", [])}),
            "trang_thai": r["trang_thai"], "refused": r["trang_thai"] == "tu_choi", "tries": r["tries"],
            "fallback": r["fallback"], "usage": r.get("usage"), "ms": r["ms"]["total"],
            "first": {"answer": r["first"]["answer"], "cited": r["first"]["check"]["trich_dan"],
                      "loi": sorted({e[0] for e in r["first"]["check"].get("loi", [])})},
            "p_plus": {k: pp[k] for k in ("ke_hoach", "ke_hoach_du_phong", "truy_van_da_dung", "ngu_canh_theo_y", "kiem",
                                          "kiem_ban_nhap", "tim_lai", "sinh_lai_chat", "so_lan_goi_llm", "thoi_gian_ms",
                                          "bi_cat_max_tokens", "doan_bi_cat_num_ctx", "y_thieu_can_cu") if k in pp} or None}


def tao_he(model):
    import pipeline
    import pipeline_plus
    cfg = {**pipeline.cau_hinh_phan_iv("F1-D2-s42"), "generator": "llm", "model": model, "log": None, "only_valid": True}
    if not (Path(cfg["dense_model"]) / "config.json").exists() or not (Path(cfg["dense_index"]) / "faiss.index").exists():
        sys.exit("DUNG: can mo hinh finetune/models/F1-D2-s42 va chi muc data/index/F1-D2-s42 (cau hinh chot).")
    p = pipeline.LegalQA(cfg)
    return {"P": p, "P+": pipeline_plus.LegalQAPlus.tu(p, tach_cau=True, prompt="v3")}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--tap", choices=("dev", "test"), required=True)
    ap.add_argument("--he", nargs="+", choices=HE, default=list(HE))
    ap.add_argument("--qa", default=str(QA_MAC_DINH))
    ap.add_argument("--qid", nargs="*")
    ap.add_argument("--model", default="ollama:qwen3.5:4b")
    a = ap.parse_args(argv)
    if a.tap == "test":
        kiem_tap_test(a)
    qf = Path(a.qa)
    if not qf.exists():
        sys.exit(f"DUNG: khong co {qf}")
    qa = [q for q in (json.loads(x) for x in open(qf, encoding="utf-8") if x.strip()) if q.get("tap") == a.tap]
    if a.qid:
        qa = [q for q in qa if q["qid"] in a.qid]
    if not qa:
        sys.exit(f"DUNG: {qf} khong co cau nao tap {a.tap}")
    ban = phien_ban_ollama()
    if a.tap == "test" and not ban:
        sys.exit("DUNG: khong doc duoc phien ban Ollama (can ghi vao meta).")
    he = tao_he(a.model)
    commit = git("rev-parse", "HEAD").stdout.strip() or None
    for h in a.he:
        meta = {"tap": a.tap, "he": h, "so_cau": len(qa), "model": a.model, "ollama_version": ban, "git_commit": commit,
                "tag": TAG if git("tag", "-l", TAG).stdout.strip() else None,
                "qa_file": qf.relative_to(ROOT).as_posix() if qf.is_relative_to(ROOT) else str(qf),
                "qa_sha256": hashlib.sha256(qf.read_bytes()).hexdigest(), "qid": a.qid or None,
                "cau_hinh": {k: v for k, v in he[h].cfg.items() if k not in ("dense_model", "dense_index", "log")},
                "env": {k: os.environ.get(k) for k in ("LLM_SEED", "OLLAMA_NUM_CTX", "OLLAMA_REQ_KEEP_ALIVE")},
                "python": platform.python_version(), "bat_dau": time.strftime("%Y-%m-%d %H:%M:%S")}
        print(json.dumps(meta, ensure_ascii=False), flush=True)
        out = out_path(h, a.tap)
        RUNS.mkdir(parents=True, exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            for i, q in enumerate(qa, 1):
                r = he[h].answer(q["question"], as_of=q.get("as_of"))
                f.write(json.dumps(ban_ghi(q, r, h), ensure_ascii=False) + "\n")
                f.flush()
                print(f"[{h} {i}/{len(qa)}] {q['qid']} {r['trang_thai']} {r['ms']['total'] / 1000:.1f}s", flush=True)
        meta["ket_thuc"] = time.strftime("%Y-%m-%d %H:%M:%S")
        out.with_suffix(".meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Xong. Tinh do do: python finetune/p_plus_thong_ke.py --tap", a.tap)


if __name__ == "__main__":
    main()
