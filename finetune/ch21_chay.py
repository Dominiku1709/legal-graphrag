# -*- coding: utf-8 -*-
"""ch21_chay.py - Chuong 21: chay danh gia dau-cuoi cho cac he thong, ghi ket qua TUNG CAU (data/runs/e2e_<he>_<tap>.jsonl).

He thong (cung LLM, cung prompt, cung bo kiem tra trich dan va chinh sach 19.4; chi khac phan duoc ghi):
  P      he de xuat: tang 1 RRF(BM25 + F1-D2-s42) 5 doan + dinh kem do thi toi da 3 doan (cau hinh chot Ch.18)
  B1     RAG CUNG NGAN SACH (RQ2 chinh, nhu Ch.18): KHONG do thi, lay dung so doan P da dung cho cau do tu tang 1
  B1_5   RAG 5 doan (khong do thi, e = 0) - phu
  B1v    RAG chi vector (PhoBERT F1-D2-s42, khong BM25, khong do thi), cung ngan sach P - dung chu "RAG truyen thong
         vector" cua proposal
  B0     hoi thang LLM, khong truy hoi (build_prompt_closed); kiem tra trich dan voi toan bo ma trong corpus
Thi nghiem loai bo (Ch.22, chay CUNG lan test voi Ch.21 de khong cham test lan hai) - moi he tat MOT thanh phan cua P:
  A1     - BM25: tang 1 chi PhoBERT F1-D2-s42, VAN dinh kem do thi (m 5, e 3)
  A2     - fine-tune: thay F1-D2-s42 bang M2 = intfloat/multilingual-e5-base (bi-encoder co san tot nhat Ch.13; tien to
         query:/passage:, khong tach tu, max_len 512 nhu finetune/danh_gia_truy_hoi.py), giu RRF k10 n50 w2 + do thi.
         Chi muc M2: --chuan_bi_m2 (ma hoa 4.056 doan, kiem R@5 dev cua M2 don le khop Ch.13 = 0,6146)
  A3     - tien xu ly cau hoi Ch.17: cau hoi chi chuan hoa NFC (khong mo rong viet tat, khong nhan dien dan chieu /
         thuc the); ngay ap dung lay tu bo cau hoi nhu moi he
  (- kiem tra trich dan = ban nhap dau cua P; - re-ranker va - loc hieu luc khong ap dung: he khong dung re-ranker, RQ4 da luoc)
RQ3 lay tu chinh P: ban nhap dau (truoc kiem tra) vs ban cuoi (sau 19.4) - cung mot lan chay.
DUNG LAI KET QUA P (mac dinh; tat bang --khong_dung_lai): voi B1 va A3, cau nao co prompt dua LLM GIONG HET P (B1: cung
ngu canh vi P khong dinh kem doan do thi nao; A3: tien xu ly Ch.17 khong doi gi so voi chi NFC) thi chep dong ket qua cua
P (ghi "dung_lai_tu_P": true) thay vi goi LLM lai. Hop le vi LLM tat dinh (temperature 0, seed 42, keep_alive 0: NB9b
20/10/2026 cho 50/50 cau giong het giua hai phien tren T4) - cung prompt thi cung cau tra loi; chenh lech giua he chi con
do thanh phan duoc tat. Tiet kiem phan lon thoi gian cua B1 va A3.

  python finetune/ch21_chay.py --tap dev --he P B1 --gia_vector --model gia:mau      # thu duong ong (khong LLM)
  python finetune/ch21_chay.py --tap dev --he P B1                                   # dev that (Kaggle)
  python finetune/ch21_chay.py --chuan_bi_m2                                         # tao chi muc M2 (truoc test)
  python finetune/ch21_chay.py --tap test --he P B1 B1v A1 A2 A3 B0 --ke_hoach docs/ch21/ke_hoach.md
TEST: chi chay khi (1) ke_hoach.md co dong "DA DUYET:" va (2) scripts/ma_bam_chot.py --kiem dat; moi he chi chay test
MOT lan (ghi data/runs/TEST_DA_CHAY_<he>.json; lan sau bi chan).
BO_SUNG (bo danh gia bo sung, data/qa_bo_sung/qa_moi.jsonl - 88 cau AI luat VN, them 28/10/2026): giu kin nhu TEST
(cung dieu kien DA DUYET + ma bam chot, chay MOT lan -> data/runs/BO_SUNG_DA_CHAY_<he>.json), them: moi cau phai
trang_thai da_duyet co nguoi duyet, va file phai co trong docs/ch21/ma_bam_chot.txt. Cot gold_equiv (can cu tuong duong)
chi dung cho chi so phu cov_chinh_td / cite_p_td; chi so chinh van tinh theo gold.
  python finetune/ch21_chay.py --tap bo_sung --he P B1 --ke_hoach docs/ch21/ke_hoach.md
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
sys.path.insert(0, str(ROOT / "finetune"))
import answer_gen  # noqa: E402
import llm_backends  # noqa: E402
import pipeline  # noqa: E402
from citation_check import check, citation_prf  # noqa: E402
from evaluate_retrieval import covers  # noqa: E402

RUNS = ROOT / "data" / "runs"
GIU_KIN = ("test", "bo_sung")                            # tap held-out: chay MOT lan, can ke hoach da duyet + ma bam chot
QA_FILE = {"dev": ROOT / "data/qa/qa_dev.jsonl", "test": ROOT / "data/qa/qa_test.jsonl",
           "bo_sung": ROOT / "data/qa_bo_sung/qa_moi.jsonl"}
HE = ("P", "B1", "B1_5", "B1v", "A1", "A2", "A3", "B0")
M2 = dict(name="intfloat/multilingual-e5-base", segment_input=False, q_prefix="query: ", p_prefix="passage: ", max_len=512)
M2_DIR = ROOT / "data" / "index" / "M2-e5"
M2_R5_CH13 = 0.6145833333333334          # R@5 dev cua M2 don le (eval_dev_baseline.json, NB2 10/10/2026)


class M2Dense:
    """Bi-encoder M2 + chi muc FAISS rieng (khong sua retrievers.py da chot)."""

    def __init__(self):
        from build_index import VectorIndex
        from retrievers import DenseRetriever
        self.enc = DenseRetriever(M2["name"], segment_input=False, q_prefix=M2["q_prefix"], p_prefix=M2["p_prefix"],
                                  max_len=M2["max_len"])
        self.vi = VectorIndex.load(M2_DIR)

    def search(self, q, k=50):
        return self.vi.search(self.enc.encode([q], self.enc.qp)[0], k=k, only_valid=False)


def chuan_bi_m2():
    """Ma hoa moi doan bang M2 -> data/index/M2-e5; kiem R@5 dev cua M2 don le (cau hoi goc) khop Ch.13."""
    from build_index import VectorIndex
    from evaluate_retrieval import evaluate
    from passages import build_passages, load_units
    from retrievers import DenseRetriever
    P = build_passages(load_units())
    if not (M2_DIR / "faiss.index").exists():
        enc = DenseRetriever(M2["name"], segment_input=False, q_prefix=M2["q_prefix"], p_prefix=M2["p_prefix"],
                             max_len=M2["max_len"])
        t0 = time.time()
        E = enc.encode([p["text"] for p in P], enc.pp)
        VectorIndex.build(E, P, out_dir=M2_DIR, info={"encoder": M2["name"], "so_doan": len(P), "chieu": int(E.shape[1]),
                                                       "giay_ma_hoa": round(time.time() - t0, 1), "ngay": time.strftime("%Y-%m-%d")})
    d = M2Dense()
    assert d.vi.meta["ids"] == [p["id"] for p in P], "chi muc M2 khong khop corpus"
    qa = [json.loads(x) for x in open(ROOT / "data/qa/qa_dev.jsonl", encoding="utf-8") if x.strip()]
    run = {q["qid"]: [i for i, _ in d.search(q["question"], 10)] for q in qa}
    m, _ = evaluate(run, qa)
    lech = abs(m["R@5"] - M2_R5_CH13)
    print(f"M2 don le tren dev: R@5 {m['R@5']:.4f} (Ch.13: {M2_R5_CH13:.4f}, lech {lech:.4f})")
    ok = lech <= 1 / 48 + 1e-9
    (M2_DIR / "kiem_dev.json").write_text(json.dumps({"r5_dev": m["R@5"], "r5_ch13": M2_R5_CH13, "lech": lech, "dat": ok,
                                                      "ngay": time.strftime("%Y-%m-%d %H:%M:%S")}, indent=1), encoding="utf-8")
    if not ok:
        sys.exit("DUNG: M2 lech Ch.13 qua 1 cau (1/48) -> kiem tra cach ma hoa truoc khi chay A2")
sha = lambda s: hashlib.sha1(s.encode("utf-8")).hexdigest()[:12]


def phu(ctx, gold):
    return sum(any(covers(c, g) for c in ctx) for g in gold) / len(gold) if gold else None


def loi_set(rep):
    return sorted({e[0] for e in rep.get("loi", [])})


def tao_he(gia_vector, model):
    """LegalQA cau hinh Phan IV (Ch.16/18). gia_vector: vector lay tu xep hang NB5 (chi cau dev, de thu duong ong)."""
    if gia_vector:
        from ch18_graphrag_dev import he_thong
        he, _ = he_thong()
    else:
        he = pipeline.LegalQA({**pipeline.cau_hinh_phan_iv(), "log": None})
        assert he.dense is not None, "Chua nap duoc PhoBERT F1-D2-s42 / chi muc FAISS"
    he.cfg.update(generator="llm", model=model, log=None)
    assert (he.cfg["m"], he.cfg["e"], he.cfg["n_seed"]) == (5, 3, 3) and he.cfg["regenerate"] and he.cfg["only_valid"]
    return he


def he_a2(model):
    """LegalQA cau hinh P nhung vector = M2 (A2)."""
    he = pipeline.LegalQA({**pipeline.cau_hinh_phan_iv(), "dense_model": None, "dense_index": None, "log": None})
    he.dense = M2Dense()
    he.cfg.update(generator="llm", model=model, log=None)
    return he


def chi_nfc(question, goc=None):
    """Ket qua 'tien xu ly' khi tat Ch.17: cau hoi chi NFC; khong mo rong viet tat, khong dan chieu, khong van ban goi y,
    khong thuc the. Giu as_of / qtype (as_of lay tu bo cau hoi; qtype khong dung khi sinh cau tra loi)."""
    import unicodedata
    info = (goc or pipeline.analyze)(question)
    t = unicodedata.normalize("NFC", question).strip()
    info.update(text_norm=t, text_truy_hoi=t, refs=[], doc_hint=None, entities=())
    return info


def a3_giong_p(question, khai_niem=False):
    """True neu tat Ch.17 KHONG doi gi den prompt / ngu canh / loi luu y: text_norm (cau hoi dua LLM), text_truy_hoi
    (tang 1), refs (dan chieu thang), doc_hint (loi luu y hieu luc). entities chi dung khi do_thi.khai_niem bat
    (cau hinh chot: tat) nen khong xet."""
    goc = pipeline.analyze(question)
    moi = chi_nfc(question)
    keys = ("text_norm", "text_truy_hoi", "refs", "doc_hint") + (("entities",) if khai_niem else ())
    return all((goc.get(k) or None) == (moi.get(k) or None) for k in keys)


def tang1_top50(he, question):
    """Top-50 tang 1 cua P (RRF BM25 + F1-D2-s42, cau hoi text_truy_hoi nhu LegalQA.retrieve) - CHI de quy loi Ch.22,
    khong anh huong cau tra loi. B1 cung tang 1 voi P nen dung chung."""
    return [d for d, _ in he.first_stage(pipeline.analyze(question)["text_truy_hoi"], 50)]


def tra_loi_a3(he, q):
    """A3: thay ket qua tien xu ly Ch.17 bang cau hoi chi chuan hoa NFC."""
    goc = pipeline.analyze
    pipeline.analyze = lambda question: chi_nfc(question, goc)
    try:
        return he.answer(q["question"], as_of=q.get("as_of"))
    finally:
        pipeline.analyze = goc


def tra_loi_voi(he, q, m, e, chi_vector=False):
    """Goi LegalQA.answer voi ngan sach (m, e) va (tuy chon) tang 1 chi vector; tra cfg ve nhu cu."""
    cu = {k: he.cfg.get(k) for k in ("m", "e", "chi_vector")}
    he.cfg.update(m=m, e=e, chi_vector=chi_vector)
    try:
        return he.answer(q["question"], as_of=q.get("as_of"))
    finally:
        he.cfg.update(cu)


def b0(he, q, docs):
    """Hoi thang LLM (khong truy hoi) + kiem tra trich dan voi moi ma trong corpus; chinh sach 19.4: sinh lai 1 lan,
    con loi -> cau tu choi chuan (khong co doan luat de trich nguyen van)."""
    t0 = time.perf_counter()
    system, user = answer_gen.build_prompt_closed(q["question"], docs, q.get("as_of"))
    hl = (lambda u: he.valid_at(u, q.get("as_of")))
    lan = []
    r = llm_backends.call(he.cfg["model"], system, user, he.cfg["max_tokens"])
    lan.append(r)
    rep = check(r["text"], he.ids, he.g, he.vt, hl, cau_hoi=q["question"])
    first = {"answer": r["text"], "check": rep}
    ans, tries, fb = r["text"], 1, False
    if not rep["dat"]:
        r = llm_backends.call(he.cfg["model"], system, user + pipeline.STRICT, he.cfg["max_tokens"])
        lan.append(r)
        rep, ans, tries = check(r["text"], he.ids, he.g, he.vt, hl, cau_hoi=q["question"]), r["text"], 2
    if not rep["dat"]:
        ans, fb = answer_gen.REFUSAL, True
        rep = check(ans, he.ids, he.g, he.vt, hl)
    return {"answer": ans, "check": rep, "first": first, "context": [], "tries": tries, "fallback": fb,
            "trang_thai": "tu_choi" if rep.get("tu_choi") else ("du_phong" if fb else "tra_loi"),
            "usage": {"in_tok": sum(x["in_tok"] for x in lan), "out_tok": sum(x["out_tok"] for x in lan),
                      "lan_goi": [{k: x[k] for k in ("in_tok", "out_tok", "ms", "tham_so")} for x in lan]},
            "ms": {"retrieval": 0.0, "total": round((time.perf_counter() - t0) * 1000, 1)}}


def phu_td(ctx, gold, td):
    """Do phu can cu chinh khi chap nhan can cu tuong duong (khoan trung nguyen van o van ban khac) thay cho gold."""
    if not gold:
        return None
    return sum(any(covers(c, g) for c in ctx) or any(covers(c, t) for c in ctx for t in td) for g in gold) / len(gold)


def dau_marker(tap):
    return "TEST_DA_CHAY" if tap == "test" else tap.upper() + "_DA_CHAY"


def dong(he_ten, q, r):
    ctx = [c["id"] for c in r["context"]]
    gold, day = q["gold"], q["gold"] + q.get("support", [])
    td = q.get("gold_equiv") or []
    p, rc = citation_prf(r["check"]["trich_dan"], gold) if gold else (None, None)
    p1, r1 = citation_prf(r["first"]["check"]["trich_dan"], gold) if gold else (None, None)
    return {"qid": q["qid"], "he": he_ten, "question": q["question"], "type": q["type"], "hops": q.get("hops"),
            "needs_graph": q.get("needs_graph"), "gold": gold, "support": q.get("support", []), "as_of": q.get("as_of"),
            "context": [{"id": c["id"], "nguon": c.get("nguon")} for c in r["context"]], "n_ctx": len(ctx),
            "cov_chinh": phu(ctx, gold) if ctx else (0.0 if gold else None),
            "cov_day_du": phu(ctx, day) if ctx else (0.0 if gold else None),
            "gold_equiv": td,
            "cov_chinh_td": (phu_td(ctx, gold, td) if ctx else (0.0 if gold else None)) if td else None,
            "cite_p_td": (citation_prf(r["check"]["trich_dan"], gold + td)[0] if gold else None) if td else None,
            "first": {"answer": r["first"]["answer"], "loi": loi_set(r["first"]["check"]), "dat": r["first"]["check"]["dat"],
                      "cited": r["first"]["check"]["trich_dan"], "cite_p": p1, "cite_r": r1,
                      "tu_choi": bool(r["first"]["check"].get("tu_choi"))},
            "answer": r["answer"], "cited": r["check"]["trich_dan"], "dat": r["check"]["dat"], "loi": loi_set(r["check"]),
            "canh_bao": sorted({w[0] for w in r["check"].get("canh_bao", [])}), "cite_p": p, "cite_r": rc,
            "trang_thai": r["trang_thai"], "refused": r["trang_thai"] == "tu_choi", "tries": r["tries"],
            "fallback": r["fallback"], "usage": r.get("usage"), "ms": r["ms"]["total"]}


def kiem_dieu_kien_test(a):
    kh = Path(a.ke_hoach) if a.ke_hoach else None
    if not kh or not kh.exists() or not any(d.startswith("DA DUYET:") for d in kh.read_text(encoding="utf-8").splitlines()):
        sys.exit("DUNG: chay TEST can --ke_hoach docs/ch21/ke_hoach.md co dong 'DA DUYET:' (ca nhom + GVHD, da commit).")
    rc = subprocess.run([sys.executable, str(ROOT / "scripts" / "ma_bam_chot.py"), "--kiem"]).returncode
    if rc != 0:
        sys.exit("DUNG: ma bam khac ban chot (scripts/ma_bam_chot.py --kiem) - code/du lieu da doi sau khi chot.")
    for h in a.he:
        mk = f"{dau_marker(a.tap)}_{h}.json"
        if (RUNS / mk).exists():
            sys.exit(f"DUNG: he {h} da chay {a.tap.upper()} (data/runs/{mk}). Tap giu kin chi chay MOT lan.")
    if a.tap == "bo_sung":
        kiem_bo_sung()
    return sha(kh.read_text(encoding="utf-8"))


def kiem_bo_sung():
    """Bo bo sung: file co trong ma bam chot + moi cau da duoc NGUOI duyet (khong phai ban nhap Claude)."""
    f = QA_FILE["bo_sung"]
    if not f.exists():
        sys.exit(f"DUNG: chua co {f.as_posix()} (xuat bang src/validate_qa.py tu file xlsx da duyet)")
    chot = ROOT / "docs" / "ch21" / "ma_bam_chot.txt"
    if not chot.exists() or "data/qa_bo_sung/qa_moi.jsonl" not in chot.read_text(encoding="utf-8"):
        sys.exit("DUNG: data/qa_bo_sung/qa_moi.jsonl chua co trong docs/ch21/ma_bam_chot.txt (chay ma_bam_chot.py --ghi sau khi duyet)")
    qa = [json.loads(x) for x in open(f, encoding="utf-8") if x.strip()]
    chua = [q["qid"] for q in qa if q.get("status") != "da_duyet" or not q.get("reviewer")
            or q.get("reviewer") == q.get("author")]
    if chua:
        sys.exit(f"DUNG: {len(chua)} cau bo sung chua duoc nguoi duyet (status da_duyet + reviewer khac author): {chua[:10]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tap", choices=("dev", "test", "bo_sung"))
    ap.add_argument("--he", nargs="+", choices=HE)
    ap.add_argument("--model", default="ollama:qwen3.5:4b")
    ap.add_argument("--gia_vector", action="store_true", help="vector tu xep hang NB5 (chi dev; thu duong ong)")
    ap.add_argument("--ke_hoach", help="docs/ch21/ke_hoach.md (bat buoc voi --tap test)")
    ap.add_argument("--qid", nargs="*")
    ap.add_argument("--chuan_bi_m2", action="store_true", help="tao chi muc M2 + kiem dev, roi thoat")
    ap.add_argument("--khong_dung_lai", action="store_true", help="B1, A3: luon goi LLM, khong chep ket qua P")
    a = ap.parse_args()
    if a.chuan_bi_m2:
        chuan_bi_m2()
        return
    if not a.tap or not a.he:
        ap.error("can --tap va --he (hoac --chuan_bi_m2)")
    if a.tap in GIU_KIN and a.gia_vector:
        sys.exit("--gia_vector chi dung cho dev")
    if a.tap in GIU_KIN and a.qid:
        sys.exit("--qid khong dung voi tap giu kin (phai chay ca bo mot lan)")
    sha_kh = kiem_dieu_kien_test(a) if a.tap in GIU_KIN else None
    if a.model.startswith("gia:"):
        from ch19_sinh_dev import call_co_gia
        llm_backends.call = call_co_gia
    qf = QA_FILE[a.tap]
    qa = [json.loads(x) for x in open(qf, encoding="utf-8") if x.strip()]
    if a.qid:
        qa = [q for q in qa if q["qid"] in a.qid]
    he = tao_he(a.gia_vector, a.model)
    if a.gia_vector and ({"B1v", "A1", "A2"} & set(a.he)):
        sys.exit("B1v, A1, A2 can mo hinh vector that (khong dung --gia_vector)")
    if "A2" in a.he:
        k = M2_DIR / "kiem_dev.json"
        if not (M2_DIR / "faiss.index").exists() or not k.exists() or not json.loads(k.read_text())["dat"]:
            sys.exit("A2 can chi muc M2 DA QUA kiem tra dev: chay --chuan_bi_m2 truoc")
    he2 = he_a2(a.model) if "A2" in a.he else None
    docs = json.loads((ROOT / "data" / "corpus" / "documents.json").read_text(encoding="utf-8"))
    RUNS.mkdir(parents=True, exist_ok=True)
    meta = {"tap": a.tap, "so_cau": len(qa), "model": a.model, "prompt_version": answer_gen.PROMPT_VERSION,
            "ngu_canh_version": answer_gen.NGU_CANH_VERSION, "trich_version": answer_gen.TRICH_VERSION,
            "sha_system": sha(answer_gen.SYSTEM), "sha_strict": sha(pipeline.STRICT), "gia_vector": a.gia_vector,
            "cau_hinh": {k: he.cfg[k] for k in ("m", "e", "n_seed", "rrf_k", "rrf_n", "rrf_w", "max_tokens", "only_valid")},
            "ollama_keep_alive": os.environ.get("OLLAMA_REQ_KEEP_ALIVE"), "llm_seed": os.environ.get("LLM_SEED"),
            "python": platform.python_version(), "ke_hoach_sha": sha_kh, "qa_file": qf.relative_to(ROOT).as_posix(), "qa_sha": sha(qf.read_text(encoding="utf-8")), "bat_dau": time.strftime("%Y-%m-%d %H:%M:%S")}
    try:
        meta["git_commit"] = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    except Exception:  # noqa: BLE001
        meta["git_commit"] = None
    ban = ROOT / "BAN_NB10.txt"                           # Kaggle khong co .git: commit ghi luc dong goi (tao_goi_nb10.py)
    if not meta["git_commit"] and ban.exists():
        meta["git_commit"] = ban.read_text(encoding="utf-8").rsplit("commit", 1)[-1].strip()
        meta["git_commit_nguon"] = "BAN_NB10.txt"
    print(json.dumps(meta, ensure_ascii=False), flush=True)

    ngan_sach = {}                                        # so doan P dung cho tung cau (cho B1, B1v)
    dong_p = {}                                           # ket qua P (de dung lai cho B1, A3 khi prompt giong het)
    fp = RUNS / f"e2e_P_{a.tap}.jsonl"
    if "P" not in a.he and fp.exists():
        dong_p = {json.loads(x)["qid"]: json.loads(x) for x in open(fp, encoding="utf-8") if x.strip()}
    for h in a.he:
        out = RUNS / f"e2e_{h}_{a.tap}.jsonl"
        if a.tap in GIU_KIN and out.exists():
            sys.exit(f"DUNG: {out} da ton tai")
        with open(out, "w", encoding="utf-8") as f:
            for i, q in enumerate(qa, 1):
                if h in ("B1", "B1v") and q["qid"] not in ngan_sach:
                    _, ids, _ = he.retrieve(q["question"], q.get("as_of"))
                    ngan_sach[q["qid"]] = len(ids)
                d = None
                p_row = dong_p.get(q["qid"])
                if not a.khong_dung_lai and p_row is not None and h in ("B1", "A3"):
                    if h == "B1":
                        giong = all(c["nguon"] == "tang1" for c in p_row["context"])
                    else:
                        giong = a3_giong_p(q["question"], he.cfg.get("do_thi", {}).get("khai_niem", False))
                    if giong:
                        d = {**p_row, "he": h, "dung_lai_tu_P": True}
                if d is not None:
                    pass
                elif h == "P":
                    r = he.answer(q["question"], as_of=q.get("as_of"))
                    ngan_sach[q["qid"]] = len(r["context"])
                elif h == "B1":
                    r = tra_loi_voi(he, q, m=max(ngan_sach[q["qid"]], 1), e=0)
                elif h == "B1_5":
                    r = tra_loi_voi(he, q, m=5, e=0)
                elif h == "B1v":
                    r = tra_loi_voi(he, q, m=max(ngan_sach[q["qid"]], 1), e=0, chi_vector=True)
                elif h == "A1":
                    r = tra_loi_voi(he, q, m=5, e=3, chi_vector=True)
                elif h == "A2":
                    r = he2.answer(q["question"], as_of=q.get("as_of"))
                elif h == "A3":
                    r = tra_loi_a3(he, q)
                else:
                    r = b0(he, q, docs)
                if d is None:
                    d = dong(h, q, r)
                if h in ("P", "B1") and "tang1_top50" not in d:          # cho Ch.22 (quy loi: truy_hoi_tang1 / xep_hang)
                    d["tang1_top50"] = (tang1_top50(he, q["question"]) if h == "P"
                                        else (dong_p.get(q["qid"]) or {}).get("tang1_top50") or tang1_top50(he, q["question"]))
                if h == "P":
                    dong_p[q["qid"]] = d
                f.write(json.dumps(d, ensure_ascii=False) + "\n")
                f.flush()
                print(f"[{h} {i}/{len(qa)}] {q['qid']} {d['trang_thai']:8s} doan={d['n_ctx']} lan={d['tries']} "
                      f"loi_nhap={d['first']['loi']} {d['ms'] / 1000:.1f}s" + (" (dung lai P)" if d.get("dung_lai_tu_P") else ""),
                      flush=True)
        m = {**meta, "he": h, "ket_thuc": time.strftime("%Y-%m-%d %H:%M:%S")}
        (RUNS / f"e2e_{h}_{a.tap}.meta.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
        if a.tap in GIU_KIN:
            (RUNS / f"{dau_marker(a.tap)}_{h}.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
