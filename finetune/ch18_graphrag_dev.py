# -*- coding: utf-8 -*-
"""ch18_graphrag_dev.py - Chuong 18 (RQ2) tren DEV: luoi GraphRAG "dinh kem" voi tang 1 = truy hoi Phan IV.

CHI DEV. Quy tac chon ghi truoc: docs/ch18/quy_tac_chon.md. Khong chay test.
Tang 1: RRF(BM25 0.9/0.3, F1-D2-s42) k=10 n=50 w=2 lay tu finetune/ket_qua/ch16/xep_hang_dev.json (NB5) -> chay CPU.
Tien xu ly (Ch.17), ma nhac thang, loc hieu luc theo as_of: dung y pipeline.LegalQA.retrieve.
Moi cau, moi cau hinh: RAG (m=5) | GraphRAG (5 + <= e doan mo rong tu n hat giong) | RAG cung ngan sach (= so doan GraphRAG).
Chay: python finetune/ch18_graphrag_dev.py [--chi_kiem_tra]
-> finetune/ket_qua/ch18/{graphrag_dev.json, graphrag_dev.md, chon_graphrag.json, ngu_canh_dev.jsonl}
"""
import argparse
import itertools
import json
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from evaluate_retrieval import covers, evaluate, load_qa, paired_bootstrap  # noqa: E402
from graph_retrieval import build_context  # noqa: E402
from pipeline import LegalQA, cau_hinh_phan_iv  # noqa: E402
from query_preprocess import analyze  # noqa: E402

M = 5
LUOI_N, LUOI_E = (1, 3, 5), (2, 3, 5)
LOAI = {"a": (("THAM_CHIEU",), False), "b": (("THAM_CHIEU", "QUY_DINH_CHI_TIET"), False),
        "c": (("THAM_CHIEU", "QUY_DINH_CHI_TIET"), True)}
MAC_DINH = (3, 3, "b")
OUT = ROOT / "finetune" / "ket_qua" / "ch18"


def phu(ctx, gold):
    return sum(any(covers(c, g) for c in ctx) for g in gold) / len(gold) if gold else None


def tb(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else float("nan")


def he_thong():
    """LegalQA cau hinh Phan IV, vector gia lap bang xep hang NB5 (khoa theo cau hoi goc VA cau hoi da tien xu ly)."""
    xh = json.loads((ROOT / "finetune/ket_qua/ch16/xep_hang_dev.json").read_text(encoding="utf-8"))
    qa = load_qa(ROOT / "data/qa/qa_dev.jsonl")
    khoa = {}
    for q in qa:
        khoa[q["question"]] = q["qid"]
        khoa[analyze(q["question"])["text_norm"]] = q["qid"]
        khoa[analyze(q["question"])["text_truy_hoi"]] = q["qid"]
    he = LegalQA({**cau_hinh_phan_iv(), "dense_model": None, "dense_index": None, "log": None})
    he.dense = type("D", (), {"search": lambda self, q, k=50: [tuple(x) for x in xh["bi_encoder"][khoa[q]][:k]]})()
    # Tang 1 cua NB5 dung BM25 tren cau hoi GOC; o day pipeline dung cau hoi da tien xu ly -> BM25 tinh lai that,
    # vector lay theo qid (NB5 ma hoa cau hoi goc). Khac biet chi o cau co viet tat (dev: 1/50 cau).
    return he, qa


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chi_kiem_tra", action="store_true", help="chi kiem tra duong ong, khong chay luoi")
    a = ap.parse_args()
    he, qa = he_thong()
    g, ids = he.g, he.ids
    co_cc = [q for q in qa if q["gold"]]
    muc_tieu = {q["qid"] for q in co_cc if q["needs_graph"] or q["hops"] >= 2}
    print(f"DEV: {len(co_cc)} cau co can cu; nhom muc tieu (needs_graph hoac hops>=2): {len(muc_tieu)} cau", flush=True)

    # Kiem tra 1: tang 1 cua pipeline tai lap R@5 cua cau hinh da chon (tren cau hoi goc)
    run = {q["qid"]: [d for d, _ in he.first_stage(q["question"], 50)] for q in qa}
    m1, _ = evaluate(run, qa)
    chon16 = json.loads((ROOT / "finetune/ket_qua/ch16/chon_rrf.json").read_text(encoding="utf-8"))["chon"]
    assert abs(m1["R@5"] - chon16["R@5"]) < 1e-12, (m1["R@5"], chon16["R@5"])
    print(f"Kiem tra tang 1 = Phan IV: R@5 {m1['R@5']:.4f} (Ch16 {chon16['R@5']:.4f})", flush=True)

    # Chuan bi tung cau: tien xu ly + trang thai hieu luc tai as_of (nhu LegalQA.retrieve)
    cb = {}
    for q in co_cc:
        info = analyze(q["question"])
        info["as_of"] = q.get("as_of") or info["as_of"]
        st = he.status_at(info["as_of"])
        first = [d for d, _ in he.first_stage(info["text_truy_hoi"], 50) if st.get(d) != "het_hieu_luc"]
        direct = [r for r in info["refs"] if r in ids]
        cb[q["qid"]] = {"info": info, "st": st, "tang1": direct + [d for d in first if d not in direct]}

    def chay(n, e, loai_key):
        loai, vao = LOAI[loai_key]
        rows = {}
        for q in co_cc:
            c = cb[q["qid"]]
            ctx = build_context(c["info"]["text_truy_hoi"], he.first_stage, g, ids, c["st"], c["info"]["refs"], m=M, e=e,
                                n_seed=n, cfg={"only_valid": True, "loai": loai, "chieu_vao": vao})
            gr = [x["id"] for x in ctx]
            assert gr[:M] == c["tang1"][:M], q["qid"]           # GraphRAG giu nguyen 5 doan dau cua tang 1
            rag5, bang = c["tang1"][:M], c["tang1"][:len(gr)]
            day = q["gold"] + q["support"]
            rows[q["qid"]] = {"n_gr": len(gr), "n_dk": len(gr) - M, "dinh_kem": [x for x in ctx if x["nguon"] == "do_thi"],
                              **{f"{k}_{t}": phu(v, gg) for k, v in (("rag5", rag5), ("bang", bang), ("gr", gr))
                                 for t, gg in (("chinh", q["gold"]), ("day", day))}}
        return rows

    if a.chi_kiem_tra:
        r = chay(*MAC_DINH)
        assert all(v["rag5_chinh"] <= v["gr_chinh"] for v in r.values())
        print(f"Duong ong OK ({len(r)} cau). Chua chay luoi (--chi_kiem_tra).")
        return

    bang, chi_tiet = [], {}
    for n, e, lk in itertools.product(LUOI_N, LUOI_E, "abc"):
        rows = chay(n, e, lk)
        mt = [v for k, v in rows.items() if k in muc_tieu]
        al = list(rows.values())
        ten = f"n={n} e={e} canh={lk}"
        chi_tiet[ten] = rows
        bang.append({"ten": ten, "n": n, "e": e, "canh": lk, "mac_dinh": (n, e, lk) == MAC_DINH,
                     "mt_gr_day": tb([v["gr_day"] for v in mt]), "mt_bang_day": tb([v["bang_day"] for v in mt]),
                     "mt_rag5_day": tb([v["rag5_day"] for v in mt]),
                     "all_gr_chinh": tb([v["gr_chinh"] for v in al]), "all_rag5_chinh": tb([v["rag5_chinh"] for v in al]),
                     "all_bang_chinh": tb([v["bang_chinh"] for v in al]),
                     "all_gr_day": tb([v["gr_day"] for v in al]), "all_bang_day": tb([v["bang_day"] for v in al]),
                     "doan_tb": tb([v["n_gr"] for v in al]), "dinh_kem_tb": tb([v["n_dk"] for v in al]),
                     "mt_doan_tb": tb([v["n_gr"] for v in mt])})

    # ---- Ap quy tac (docs/ch18/quy_tac_chon.md)
    def gan_md(r):
        return (abs(r["n"] - 3) + abs(r["e"] - 3) + (r["canh"] != "b"), r["n"], r["e"], r["canh"])
    tot = sorted(bang, key=lambda r: (-r["mt_gr_day"], r["doan_tb"], gan_md(r)))[0]
    md_row = next(r for r in bang if r["mac_dinh"])
    buoc = [f"(1) cao nhat phu day du nhom muc tieu: {tot['ten']} ({tot['mt_gr_day']:.4f}; doan TB {tot['doan_tb']:.2f})"]
    nguong = 1 / len(muc_tieu)
    if tot["mt_gr_day"] - md_row["mt_gr_day"] <= nguong + 1e-12:
        buoc.append(f"(2) hon mac dinh {tot['mt_gr_day'] - md_row['mt_gr_day']:+.4f} <= nguong {nguong:.4f} -> GIU MAC DINH {md_row['ten']}")
        chon = md_row
    else:
        buoc.append(f"(2) hon mac dinh {tot['mt_gr_day'] - md_row['mt_gr_day']:+.4f} > nguong {nguong:.4f} -> giu {tot['ten']}")
        chon = tot
    rows = chi_tiet[chon["ten"]]
    so_sanh = {}
    for nhom, qs in (("muc_tieu", sorted(muc_tieu)), ("tat_ca", sorted(rows))):
        for doi in ("bang", "rag5"):
            for t in ("day", "chinh"):
                A = {q: {"x": rows[q][f"gr_{t}"]} for q in qs}
                B = {q: {"x": rows[q][f"{doi}_{t}"]} for q in qs}
                d, p = paired_bootstrap(A, B, "x")
                so_sanh[f"{nhom}|{doi}|{t}"] = {"chenh": d, "p": p, "thang": sum(A[q]["x"] > B[q]["x"] for q in qs),
                                               "thua": sum(A[q]["x"] < B[q]["x"] for q in qs), "n": len(qs)}
    s = so_sanh["muc_tieu|bang|day"]
    buoc.append(f"(3) so voi RAG cung ngan sach, nhom muc tieu, phu day du: chenh {s['chenh']:+.4f}, p {s['p']:.3f}, "
                f"thang {s['thang']} / thua {s['thua']} / {s['n']} cau (dev, sau khi chon -> lac quan)")
    if s["chenh"] <= 0:
        buoc.append("(4) GraphRAG KHONG hon RAG cung ngan sach tren dev -> van giu cau hinh da chon cho Ch.21, ghi ro ket qua")

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "graphrag_dev.json").write_text(json.dumps({"tap": "dev", "n_co_can_cu": len(co_cc), "n_muc_tieu": len(muc_tieu),
                                                        "muc_tieu": sorted(muc_tieu), "bang": bang, "so_sanh_cau_hinh_chon": so_sanh},
                                                       ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "chon_graphrag.json").write_text(json.dumps({"chon": {k: chon[k] for k in ("ten", "n", "e", "canh")},
                                                         "loai_canh": list(LOAI[chon["canh"]][0]), "chieu_vao": LOAI[chon["canh"]][1],
                                                         "m": M, "cac_buoc": buoc, "quy_tac": "docs/ch18/quy_tac_chon.md"},
                                                        ensure_ascii=False, indent=1), encoding="utf-8")
    with open(OUT / "ngu_canh_dev.jsonl", "w", encoding="utf-8") as f:
        for q in co_cc:
            f.write(json.dumps({"qid": q["qid"], "muc_tieu": q["qid"] in muc_tieu, **rows[q["qid"]]}, ensure_ascii=False) + "\n")
    L = [f"# Chương 18 – lưới GraphRAG trên DEV (tầng 1 = truy hồi Phần IV)", "",
         f"{len(co_cc)} câu có căn cứ; nhóm mục tiêu (needs_graph hoặc hops ≥ 2): {len(muc_tieu)} câu. m = {M}. "
         "\"Bằng NS\" = RAG cùng ngân sách (cùng số đoạn với GraphRAG ở từng câu). Phủ = tỉ lệ căn cứ có trong ngữ cảnh.", "",
         "| Cấu hình | MT: GraphRAG phủ đầy đủ | MT: RAG bằng NS | MT: RAG m=5 | Tất cả: GraphRAG phủ chính | Tất cả: RAG m=5 phủ chính | Đoạn TB | Đính kèm TB |",
         "|---|---|---|---|---|---|---|---|"]
    for r in bang:
        L.append(f"| {r['ten']}{' (mặc định)' if r['mac_dinh'] else ''}{' **(chọn)**' if r is chon else ''} | {r['mt_gr_day']:.3f} | "
                 f"{r['mt_bang_day']:.3f} | {r['mt_rag5_day']:.3f} | {r['all_gr_chinh']:.3f} | {r['all_rag5_chinh']:.3f} | "
                 f"{r['doan_tb']:.2f} | {r['dinh_kem_tb']:.2f} |")
    L += ["", "## Áp quy tắc chọn", ""] + [f"- {b}" for b in buoc] + ["", "## Cấu hình chọn so với đối chứng (dev)", "",
          "| Nhóm | Đối chứng | Độ đo | Chênh | p (một phía) | Thắng | Thua | Số câu |", "|---|---|---|---|---|---|---|---|"]
    for k, v in so_sanh.items():
        nhom, doi, t = k.split("|")
        L.append(f"| {nhom} | {'RAG cùng ngân sách' if doi == 'bang' else 'RAG m=5'} | phủ {'đầy đủ' if t == 'day' else 'chính'} | "
                 f"{v['chenh']:+.4f} | {v['p']:.3f} | {v['thang']} | {v['thua']} | {v['n']} |")
    (OUT / "graphrag_dev.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
