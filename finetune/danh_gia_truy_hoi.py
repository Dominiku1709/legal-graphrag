# -*- coding: utf-8 -*-
"""
danh_gia_truy_hoi.py - Buoc 2 (baseline) va Buoc 6 (sau fine-tune): do truy hoi tren DEV hoac TEST, cung mot cach tinh
(src/evaluate_retrieval.py: R@1/5/10, MRR@10, nDCG@10; lay duoc don vi con cua can cu cung tinh la dung).
Moi he thong dense con duoc ghep voi BM25 bang RRF (k=60).

  python finetune/danh_gia_truy_hoi.py --tap dev --models bkai phobert                       # baseline
  python finetune/danh_gia_truy_hoi.py --tap dev --models bkai --them finetune/models/ft_bkai_v1
  python finetune/danh_gia_truy_hoi.py --tap test --models bkai phobert --them finetune/models/<ban_chon> --toi_chay_test_mot_lan
TEST chi chay khi them co --toi_chay_test_mot_lan (nhac de khong lo dung TEST de chon cau hinh). Bao cao TEST tach
nhom cau DA DUYET va TOAN BO.
-> finetune/ket_qua/danh_gia_<tap>.md (+ .json), data/runs/ft_<tap>_<he_thong>.json
"""
import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from evaluate_retrieval import bootstrap_ci, by_group, evaluate, load_qa, paired_bootstrap  # noqa: E402
from passages import build_passages, load_units  # noqa: E402
from retrievers import BM25Retriever, DenseRetriever, rrf  # noqa: E402

MODELS = {
    "bkai": dict(name="bkai-foundation-models/vietnamese-bi-encoder", segment_input=True, max_len=256),
    "e5": dict(name="intfloat/multilingual-e5-base", segment_input=False, q_prefix="query: ", p_prefix="passage: ", max_len=512),
    "bgem3": dict(name="BAAI/bge-m3", segment_input=False, max_len=512),
    "phobert": dict(name="vinai/phobert-base-v2", segment_input=True, max_len=256),
}
MET = ("R@1", "R@5", "R@10", "MRR@10", "nDCG@10")


def bang(runs, qa, tieu_de):
    md = [f"### {tieu_de} ({sum(1 for q in qa if q['gold'])} câu có căn cứ)", "",
          "| Hệ thống | " + " | ".join(MET) + " | R@10 KTC 95% | p (R@10 > BM25) |", "|---" * (len(MET) + 3) + "|"]
    res, rows_all = {}, {}
    for n, run in runs.items():
        m, rows = evaluate(run, qa)
        rows_all[n] = rows
        lo, hi = bootstrap_ci(rows, "R@10")
        p = "—" if n == "BM25" else f"{paired_bootstrap(rows, rows_all['BM25'], 'R@10')[1]:.3f}"
        md.append(f"| {n} | " + " | ".join(f"{m[k]:.3f}" for k in MET) + f" | [{lo:.2f}; {hi:.2f}] | {p} |")
        res[n] = {**m, "R@10_ktc": [lo, hi], "so_cau": len(rows)}
    return md, res, rows_all


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tap", choices=["dev", "test"], required=True)
    ap.add_argument("--models", nargs="*", default=["bkai", "phobert"])
    ap.add_argument("--them", nargs="*", default=[], help="duong dan mo hinh fine-tune")
    ap.add_argument("--batch", type=int, default=64)
    ap.add_argument("--toi_chay_test_mot_lan", action="store_true")
    a = ap.parse_args()
    if a.tap == "test" and not a.toi_chay_test_mot_lan:
        raise SystemExit("TEST chi chay MOT lan, sau khi da chon xong cau hinh tren DEV. Them --toi_chay_test_mot_lan neu dung.")
    qa = load_qa(ROOT / "data" / "qa" / f"qa_{a.tap}.jsonl")
    P = build_passages(load_units())
    bm = BM25Retriever().index(P)
    bm_run = {q["qid"]: bm.search(q["question"], 50) for q in qa}
    runs = {"BM25": {k: [d for d, _ in v] for k, v in bm_run.items()}}
    specs = {k: MODELS[k] for k in a.models} | {Path(p).name: dict(name=p, segment_input=True, max_len=256) for p in a.them}
    gio = {}
    for key, s in specs.items():
        t0 = time.time()
        r = DenseRetriever(s["name"], segment_input=s["segment_input"], q_prefix=s.get("q_prefix", ""),
                           p_prefix=s.get("p_prefix", ""), max_len=s["max_len"], batch=a.batch).index(P)
        dr = {q["qid"]: r.search(q["question"], 50) for q in qa}
        gio[key] = round(time.time() - t0)
        runs[key] = {k: [d for d, _ in v] for k, v in dr.items()}
        runs[f"RRF(BM25, {key})"] = {q["qid"]: [d for d, _ in rrf([bm_run[q["qid"]], dr[q["qid"]]])] for q in qa}
        print(f"{key}: {gio[key]}s", flush=True)
    md = [f"# Đánh giá truy hồi trên {a.tap.upper()} ({datetime.now():%Y-%m-%d %H:%M})", "",
          f"Corpus {len(P):,} đoạn. Thời gian mã hoá corpus + truy vấn: " + ", ".join(f"{k} {v}s" for k, v in gio.items()), ""]
    m1, res, rows_all = bang(runs, qa, "Toàn bộ")
    md += m1
    out = {"tap": a.tap, "toan_bo": res}
    if a.tap == "test":
        qd = [q for q in qa if q.get("da_duyet")]
        if qd:
            m2, res2, _ = bang(runs, qd, "Chỉ câu đã có người duyệt")
            md += [""] + m2
            out["da_duyet"] = res2
        md += ["", f"Câu chưa có người duyệt: {sum(1 for q in qa if not q.get('da_duyet'))}/{len(qa)}. "
               "Khi báo cáo phải ghi rõ."]
    # theo loai cau hoi, cho he thong tot nhat theo R@10
    khac = [n for n in res if n != "BM25"]
    best = max(khac, key=lambda n: res[n]["R@10"]) if khac else "BM25"
    md += ["", f"### R@10 theo loại câu hỏi ({best} và BM25)", "", "| Loại | Số câu | BM25 | " + best + " |", "|---|---|---|---|"]
    gb, gx = by_group(rows_all["BM25"], qa, "type", "R@10"), by_group(rows_all[best], qa, "type", "R@10")
    for t in gb:
        md.append(f"| {t} | {gb[t][0]} | {gb[t][1]:.3f} | {gx[t][1]:.3f} |")
    o = ROOT / "finetune" / "ket_qua"
    o.mkdir(parents=True, exist_ok=True)
    (o / f"danh_gia_{a.tap}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (o / f"danh_gia_{a.tap}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for n, run in runs.items():
        safe = n.replace(" ", "").replace("(", "_").replace(")", "").replace(",", "_").replace("/", "_")
        (ROOT / "data" / "runs" / f"ft_{a.tap}_{safe}.json").write_text(json.dumps(run, ensure_ascii=False), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
