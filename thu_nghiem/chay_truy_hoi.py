# -*- coding: utf-8 -*-
"""
chay_truy_hoi.py - BASELINE TRUY HOI + GraphRAG tren bo cau hoi thu (49 cau) va corpus 12 van ban.

Phan 1 - baseline truy hoi (Chuong 13): BM25, TF-IDF, LSA-128, RRF(BM25, LSA). Do R@1/5/10, MRR@10, nDCG@10 + KTC 95%.
         (Bi-encoder PhoBERT / bkai / e5 can tai mo hinh tu HuggingFace -> chay tren Colab bang thu_nghiem/colab_dense.py.)
Phan 2 - GraphRAG "dinh kem" (Chuong 18): tang 1 = BM25, m=5 passage + toi da e=3 passage mo rong do thi, so voi
         doi chung BM25 CUNG SO PASSAGE cho tung cau. Do phu can cu chinh / day du trong ngu canh, theo nhom can_do_thi.
Chay: python thu_nghiem/chay_truy_hoi.py   -> thu_nghiem/ket_qua/truy_hoi.md + data/runs/thu_*.json
"""
import json
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from evaluate_retrieval import bootstrap_ci, by_group, covers, evaluate, load_qa, paired_bootstrap  # noqa: E402
from graph_api import NxGraph  # noqa: E402
from graph_retrieval import build_context  # noqa: E402
from passages import build_passages, load_units  # noqa: E402
from query_preprocess import analyze  # noqa: E402
from retrievers import BM25Retriever, LsaRetriever, TfidfRetriever, rrf  # noqa: E402

OUT = ROOT / "thu_nghiem" / "ket_qua"
RUNS = ROOT / "data" / "runs"


def phu(ctx, gold):
    return sum(any(covers(c, g) for c in ctx) for g in gold) / len(gold) if gold else None


def tb(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else float("nan")


def main():
    qa = load_qa(ROOT / "data" / "qa" / "qa_thu.jsonl")
    units = load_units()
    P = build_passages(units)
    ids = {p["id"] for p in P}
    status = {p["id"]: p["status"] for p in P}
    co_cc = [q for q in qa if q["gold"]]
    md = ["# Baseline truy hồi trên bộ câu hỏi thử", "",
          f"Corpus-v1.0-rc6: {len(units)} đơn vị → **{len(P)} passage** (Khoản, Điểm, Điều có nội dung riêng; "
          "dùng `text_with_context`). Bộ thử: "
          f"{len(qa)} câu, {len(co_cc)} câu có căn cứ (bỏ {len(qa) - len(co_cc)} câu ngoài phạm vi khỏi độ đo truy hồi).", "",
          "> **Bộ câu hỏi thử chưa được duyệt** (20 câu mẫu của tài liệu + 29 câu Claude soạn). Số liệu chỉ để minh hoạ "
          "đường ống và so sánh sơ bộ, **không** dùng cho báo cáo RQ1/RQ2. KTC 95% rộng vì cỡ mẫu nhỏ.", ""]

    # ---------------- Phan 1: baseline truy hoi
    sys_ = {"BM25": BM25Retriever().index(P), "TF-IDF": TfidfRetriever().index(P), "LSA-128": LsaRetriever(128).index(P)}
    runs = {n: {q["qid"]: [d for d, _ in s.search(q["question"], 50)] for q in qa} for n, s in sys_.items()}
    runs["RRF(BM25, LSA)"] = {q["qid"]: [d for d, _ in rrf([sys_["BM25"].search(q["question"], 50),
                                                             sys_["LSA-128"].search(q["question"], 50)])] for q in qa}
    md += ["## 1. Baseline truy hồi (Chương 13)", "",
           "| Hệ thống | R@1 | R@5 | R@10 | MRR@10 | nDCG@10 | R@5 KTC 95% |", "|---|---|---|---|---|---|---|"]
    rows_all = {}
    RUNS.mkdir(parents=True, exist_ok=True)
    for n, run in runs.items():
        m, rows = evaluate(run, qa)
        rows_all[n] = rows
        lo, hi = bootstrap_ci(rows, "R@5")
        md.append(f"| {n} | {m['R@1']:.3f} | {m['R@5']:.3f} | {m['R@10']:.3f} | {m['MRR@10']:.3f} | {m['nDCG@10']:.3f} | "
                  f"[{lo:.2f}; {hi:.2f}] |")
        (RUNS / f"thu_{n.replace(' ', '').replace('(', '_').replace(')', '').replace(',', '_')}.json").write_text(
            json.dumps(run, ensure_ascii=False), encoding="utf-8")
    d, p = paired_bootstrap(rows_all["RRF(BM25, LSA)"], rows_all["BM25"], "R@5")
    md += ["", f"So sánh ghép cặp RRF(BM25, LSA) với BM25 trên R@5: chênh lệch {d:+.3f}, p một phía ≈ {p:.2f}.", ""]
    md += ["R@5 của BM25 theo nhóm câu:", "", "| Nhóm | Số câu | R@5 |", "|---|---|---|"]
    info = {q["qid"]: q for q in qa}
    for q in qa:
        q["nhom_vb"] = "Luật 91 (20 câu mẫu)" if q["qid"].startswith("Q") else "11 văn bản còn lại (câu mới)"
    for key in ("nhom_vb", "type", "hops"):
        for k, (n, v) in by_group(rows_all["BM25"], qa, key, "R@5").items():
            md.append(f"| {key} = {k} | {n} | {v:.3f} |")
    miss = [qid for qid, r in rows_all["BM25"].items() if r["R@10"] == 0]
    md += ["", f"Câu BM25 không tìm thấy căn cứ nào trong top-10: {', '.join(miss) or 'không có'}.", ""]

    # ---------------- Phan 2: GraphRAG dinh kem vs doi chung cung ngan sach
    g = NxGraph()
    bm = sys_["BM25"]

    def first_stage(q, k=50):
        return bm.search(q, k)

    rows = []
    for q in co_cc:
        a = analyze(q["question"])
        ctx = build_context(a["text_norm"], first_stage, g, ids, status, a["refs"], m=5, e=3, n_seed=3)
        cids = [c["id"] for c in ctx]
        same = [d for d, _ in bm.search(a["text_norm"], len(cids))]
        rows.append({"qid": q["qid"], "needs_graph": q["needs_graph"], "n": len(cids),
                     "do_thi": [c for c in ctx if c["nguon"] == "do_thi"],
                     "g_chinh": phu(cids, q["gold"]), "g_day": phu(cids, q["gold"] + q["support"]),
                     "b_chinh": phu(same, q["gold"]), "b_day": phu(same, q["gold"] + q["support"])})
    md += ["## 2. GraphRAG đính kèm so với BM25 cùng ngân sách (Chương 18)", "",
           "Tầng 1 = BM25 (kèm mã người dùng nhắc thẳng, Ch.17). Ngữ cảnh = 5 passage tầng 1 + tối đa 3 passage đi 1 bước theo "
           "cạnh `THAM_CHIEU`/`QUY_DINH_CHI_TIET` từ 3 hạt giống đầu. Đối chứng: BM25 lấy **đúng bằng** số passage đó.", "",
           "| Nhóm | Số câu | Passage TB | Phủ căn cứ chính: BM25 → +đồ thị | Phủ căn cứ đầy đủ: BM25 → +đồ thị |",
           "|---|---|---|---|---|"]
    for nhom, sub in (("Tất cả", rows), ("Cần đồ thị", [r for r in rows if r["needs_graph"]]),
                      ("Không cần đồ thị", [r for r in rows if not r["needs_graph"]])):
        md.append(f"| {nhom} | {len(sub)} | {tb([r['n'] for r in sub]):.2f} | {tb([r['b_chinh'] for r in sub]):.3f} → "
                  f"{tb([r['g_chinh'] for r in sub]):.3f} | {tb([r['b_day'] for r in sub]):.3f} → {tb([r['g_day'] for r in sub]):.3f} |")
    gioi = [r for r in rows if r["g_day"] > r["b_day"]]
    te = [r for r in rows if r["g_day"] < r["b_day"]]
    md += ["", f"Đồ thị làm **tăng** độ phủ đầy đủ ở {len(gioi)} câu, **giảm** ở {len(te)} câu "
           f"(trung bình {tb([len(r['do_thi']) for r in rows]):.2f} passage đính kèm/câu).", ""]
    for r in gioi[:6]:
        dt = "; ".join(f"{c['id']} (← {c['ly_do']['hat_giong']})" for c in r["do_thi"])
        md.append(f"- {r['qid']}: {r['b_day']:.2f} → {r['g_day']:.2f}; đính kèm: {dt}")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "truy_hoi.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (OUT / "graphrag_tung_cau.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
