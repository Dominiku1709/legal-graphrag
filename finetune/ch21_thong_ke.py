# -*- coding: utf-8 -*-
"""ch21_thong_ke.py - Chuong 21 (muc 21.4): bang ket qua RQ2, RQ3 tu data/runs/e2e_<he>_<tap>.jsonl (ch21_chay.py).

  RQ2 (do thi): P vs B1 (RAG cung ngan sach) - do phu can cu DAY DU trong ngu canh o NHOM MUC TIEU (needs_graph hoac
      hops >= 2, dinh nghia nhu Ch.18), them toan bo cau; bootstrap ghep cap (2.000 lan, seed 42): chenh lech, KTC 95%,
      p mot phia (ti le lan lay mau P KHONG hon B1 - giong Ch.18), thang/thua.
  RQ3 (kiem tra trich dan): trong P, ban nhap dau (truoc kiem tra) vs ban cuoi (sau 19.4): ti le cau co loi E1-E8,
      McNemar chinh xac (nhi thuc, hai phia); do chinh xac trich dan: bootstrap ghep cap.
  Moi he: do phu, do chinh xac / do phu trich dan, dat kiem tra, du phong, tu choi dung / nham, thoi gian.
  RQ1 lay tu Ch.15 (khong tinh lai). Diem nguoi cham: src/human_eval.py score.

  python finetune/ch21_thong_ke.py --tap dev [--he P B1 B1_5 B1v B0]
  python finetune/ch21_thong_ke.py --tap bo_sung --he P B1     # bo danh gia bo sung (88 cau AI luat VN)
-> docs/ch21/ket_qua_<tap>.json + .md
"""
import argparse
import json
import math
import random
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from evaluate_retrieval import paired_bootstrap, per_query  # noqa: E402

RUNS = ROOT / "data" / "runs"
OUT = ROOT / "docs" / "ch21"
LOI = ("E1", "E2", "E3", "E4", "E5", "E6", "E7", "E8")


def doc(he, tap):
    p = RUNS / f"e2e_{he}_{tap}.jsonl"
    return {json.loads(x)["qid"]: json.loads(x) for x in open(p, encoding="utf-8") if x.strip()} if p.exists() else None


def tb(xs):
    xs = [x for x in xs if x is not None]
    return round(st.mean(xs), 4) if xs else None


def ktc(xs, n=2000, seed=42):
    xs = [x for x in xs if x is not None]
    if not xs:
        return None
    rnd = random.Random(seed)
    m = sorted(sum(rnd.choice(xs) for _ in xs) / len(xs) for _ in range(n))
    return [round(m[int(0.025 * n)], 4), round(m[int(0.975 * n) - 1], 4)]


def p95(xs):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(round(0.95 * (len(xs) - 1))))] if xs else None


def so_cap(A, B, key, qs):
    """Bootstrap ghep cap A - B tren qs: chenh TB, KTC 95% cua chenh, p mot phia (A khong hon B), thang/thua."""
    qs = [q for q in qs if A[q].get(key) is not None and B[q].get(key) is not None]
    if not qs:
        return None
    a = {q: {"x": A[q][key]} for q in qs}
    b = {q: {"x": B[q][key]} for q in qs}
    chenh, p = paired_bootstrap(a, b, "x")
    d = [A[q][key] - B[q][key] for q in qs]
    return {"n": len(qs), "chenh": round(chenh, 4), "ktc95_chenh": ktc(d), "p_mot_phia": round(p, 4),
            "thang": sum(x > 0 for x in d), "thua": sum(x < 0 for x in d), "hoa": sum(x == 0 for x in d)}


def mcnemar(b, c):
    """McNemar chinh xac (nhi thuc, hai phia). b = chi truoc loi, c = chi sau loi."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return round(min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n), 6)


def tom_tat(R):
    rows = list(R.values())
    ans = [r for r in rows if r["gold"]]
    oos = [r for r in rows if not r["gold"]]
    mt = [r for r in ans if r.get("needs_graph") or (r.get("hops") or 0) >= 2]
    co_loi = lambda r, k: bool(r[k]["loi"]) if k == "first" else bool(r["loi"])
    return {
        "so_cau": len(rows), "co_can_cu": len(ans), "ngoai_pham_vi": len(oos), "nhom_muc_tieu": len(mt),
        "phu_chinh": tb([r["cov_chinh"] for r in ans]), "phu_day_du": tb([r["cov_day_du"] for r in ans]),
        "phu_day_du_muc_tieu": tb([r["cov_day_du"] for r in mt]), "ktc_phu_day_du_muc_tieu": ktc([r["cov_day_du"] for r in mt]),
        "doan_tb": tb([r["n_ctx"] for r in rows]),
        "trich_dan_P_nhap": tb([r["first"]["cite_p"] for r in ans]), "trich_dan_R_nhap": tb([r["first"]["cite_r"] for r in ans]),
        "trich_dan_P": tb([r["cite_p"] for r in ans]), "ktc_trich_dan_P": ktc([r["cite_p"] for r in ans]),
        "trich_dan_R": tb([r["cite_r"] for r in ans]), "ktc_trich_dan_R": ktc([r["cite_r"] for r in ans]),
        "co_loi_nhap": sum(co_loi(r, "first") for r in rows), "co_loi_cuoi": sum(co_loi(r, "cuoi") for r in rows),
        "loi_nhap_theo_loai": {e: sum(e in r["first"]["loi"] for r in rows) for e in LOI},
        "loi_cuoi_theo_loai": {e: sum(e in r["loi"] for r in rows) for e in LOI},
        "dat_kiem_tra": tb([float(r["dat"]) for r in rows]), "sinh_lai": sum(r["tries"] == 2 for r in rows),
        "du_phong": sum(bool(r["fallback"]) for r in rows),
        "tu_choi_dung": f"{sum(r['refused'] for r in oos)}/{len(oos)}", "tu_choi_nham": f"{sum(r['refused'] for r in ans)}/{len(ans)}",
        "giay_tb": round(tb([r["ms"] for r in rows]) / 1000, 2), "giay_p95": round(p95([r["ms"] for r in rows]) / 1000, 2),
        # chi so phu (chi co khi bo cau hoi co gold_equiv, vd bo bo_sung): chap nhan can cu tuong duong
        "phu_chinh_td": tb([r["cov_chinh_td"] if r.get("cov_chinh_td") is not None else r["cov_chinh"] for r in ans])
        if any(r.get("gold_equiv") for r in ans) else None,
        # truy hoi tang 1 (RRF BM25 + F1-D2-s42) tren chinh bo cau nay, tu tang1_top50 (P, B1): cung dinh nghia Ch.13/15
        **tang1(ans),
    }


def tang1(ans):
    rr = [per_query(r["tang1_top50"], r["gold"]) for r in ans if r.get("tang1_top50") is not None]
    if not rr:
        return {"tang1_R@5": None, "tang1_R@10": None, "tang1_MRR@10": None}
    return {f"tang1_{k}": tb([x[k] for x in rr]) for k in ("R@5", "R@10", "MRR@10")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tap", choices=("dev", "test", "bo_sung"), required=True)
    ap.add_argument("--he", nargs="+", default=["P", "B1", "B1v", "A1", "A2", "A3", "B0", "B1_5"])
    a = ap.parse_args()
    R = {h: doc(h, a.tap) for h in a.he}
    R = {h: v for h, v in R.items() if v}
    assert "P" in R, "Thieu ket qua he P"
    for v in R.values():
        for r in v.values():
            r["co_loi_cuoi_x"] = float(bool(r["loi"]))
    qs_all = sorted(R["P"])
    for h, v in R.items():
        assert sorted(v) == qs_all, f"{h} khong cung tap cau voi P"
    ans = [q for q in qs_all if R["P"][q]["gold"]]
    mt = [q for q in ans if R["P"][q].get("needs_graph") or (R["P"][q].get("hops") or 0) >= 2]
    kq = {"tap": a.tap, "he": list(R), "tom_tat": {h: tom_tat(v) for h, v in R.items()}, "rq2": {}, "rq3": {}, "so_sanh_khac": {}}

    if "B1" in R:
        P, B = R["P"], R["B1"]
        kq["rq2"] = {"nhom_muc_tieu|phu_day_du": so_cap(P, B, "cov_day_du", mt), "tat_ca|phu_day_du": so_cap(P, B, "cov_day_du", ans),
                     "tat_ca|phu_chinh": so_cap(P, B, "cov_chinh", ans), "tat_ca|trich_dan_R": so_cap(P, B, "cite_r", ans),
                     "tat_ca|trich_dan_P": so_cap(P, B, "cite_p", ans)}
    # Bang loai bo (Ch.22, muc 22.3): moi he tru P (chenh = he - P; am = thanh phan bi tat co dong gop)
    kq["loai_bo"] = {}
    for h in ("B1", "A1", "A2", "A3", "B1v", "B1_5", "B0"):
        if h in R:
            kq["loai_bo"][h] = {"dung_lai_tu_P": sum(bool(r.get("dung_lai_tu_P")) for r in R[h].values()),
                                "phu_day_du": so_cap(R[h], R["P"], "cov_day_du", ans) if h != "B0" else None,
                                "phu_day_du_muc_tieu": so_cap(R[h], R["P"], "cov_day_du", mt) if h != "B0" else None,
                                "trich_dan_P": so_cap(R[h], R["P"], "cite_p", ans),
                                "trich_dan_R": so_cap(R[h], R["P"], "cite_r", ans),
                                "ti_le_loi_cuoi": so_cap(R[h], R["P"], "co_loi_cuoi_x", qs_all)}
    P = R["P"]
    b = sum(bool(P[q]["first"]["loi"]) and not P[q]["loi"] for q in qs_all)     # nhap loi, cuoi het loi
    c = sum(not P[q]["first"]["loi"] and bool(P[q]["loi"]) for q in qs_all)     # nhap sach, cuoi loi
    nhap = {q: {"x": P[q]["first"]["cite_p"]} for q in ans}
    cuoi = {q: {"x": P[q]["cite_p"]} for q in ans}
    kq["rq3"] = {"cau_co_loi_nhap": sum(bool(P[q]["first"]["loi"]) for q in qs_all),
                 "cau_co_loi_cuoi": sum(bool(P[q]["loi"]) for q in qs_all), "n": len(qs_all),
                 "mcnemar_b_nhap_loi_cuoi_sach": b, "mcnemar_c_nhap_sach_cuoi_loi": c, "mcnemar_p_hai_phia": mcnemar(b, c),
                 "trich_dan_P_cuoi_tru_nhap": so_cap(cuoi, nhap, "x", ans)}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"ket_qua_{a.tap}.json").write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding="utf-8")

    f = lambda x: "–" if x is None else (str(x).replace(".", ",") if isinstance(x, float) else str(x))
    L = [f"# Kết quả Chương 21 – tập {a.tap.upper()} (sinh bởi finetune/ch21_thong_ke.py)", "",
         "## Tóm tắt theo hệ thống", "",
         "| Chỉ số | " + " | ".join(R) + " |", "|---|" + "---|" * len(R)]
    for k in ("so_cau", "co_can_cu", "nhom_muc_tieu", "doan_tb", "phu_chinh", "phu_day_du", "phu_day_du_muc_tieu",
              "trich_dan_P_nhap", "trich_dan_P", "trich_dan_R_nhap", "trich_dan_R", "co_loi_nhap", "co_loi_cuoi",
              "dat_kiem_tra", "sinh_lai", "du_phong", "tu_choi_dung", "tu_choi_nham", "giay_tb", "giay_p95",
              "phu_chinh_td", "tang1_R@5", "tang1_R@10", "tang1_MRR@10"):
        L.append(f"| {k} | " + " | ".join(f(kq['tom_tat'][h][k]) for h in R) + " |")
    if kq["rq2"]:
        L += ["", "## RQ2 – P (GraphRAG) so với B1 (RAG cùng ngân sách)", "",
              "| So sánh | n | Chênh P − B1 | KTC 95% | p một phía | Thắng/Thua/Hòa |", "|---|---|---|---|---|---|"]
        for k, v in kq["rq2"].items():
            if v:
                L.append(f"| {k} | {v['n']} | {f(v['chenh'])} | {v['ktc95_chenh']} | {f(v['p_mot_phia'])} | "
                         f"{v['thang']}/{v['thua']}/{v['hoa']} |")
    r3 = kq["rq3"]
    L += ["", "## RQ3 – Kiểm tra trích dẫn (trong P: bản nháp đầu vs bản cuối)", "",
          f"- Câu có lỗi E1–E8: nháp {r3['cau_co_loi_nhap']}/{r3['n']}, cuối {r3['cau_co_loi_cuoi']}/{r3['n']}; "
          f"McNemar b = {r3['mcnemar_b_nhap_loi_cuoi_sach']}, c = {r3['mcnemar_c_nhap_sach_cuoi_loi']}, p = {f(r3['mcnemar_p_hai_phia'])}.",
          f"- Độ chính xác trích dẫn, cuối − nháp: {r3['trich_dan_P_cuoi_tru_nhap']}"]
    TEN = {"B1": "− đồ thị (RAG cùng ngân sách)", "A1": "− BM25 (chỉ vector, có đồ thị)", "A2": "− fine-tune (M2 e5)",
           "A3": "− tiền xử lý câu hỏi (chỉ NFC)", "B1v": "− BM25 − đồ thị (RAG chỉ vector)", "B1_5": "RAG 5 đoạn",
           "B0": "− toàn bộ truy hồi (hỏi thẳng LLM)"}
    if kq["loai_bo"]:
        L += ["", "## Bảng loại bỏ (Ch.22) – chênh lệch so với P (hệ − P), KTC 95%", "",
              "| Cấu hình | Phủ đầy đủ | Phủ đầy đủ (mục tiêu) | Trích dẫn P | Trích dẫn R | Tỉ lệ câu còn lỗi | Dùng lại P |",
              "|---|---|---|---|---|---|---|"]
        g = lambda v: "–" if not v else f"{f(v['chenh'])} {v['ktc95_chenh']}"
        for h, v in kq["loai_bo"].items():
            L.append(f"| {TEN.get(h, h)} | {g(v['phu_day_du'])} | {g(v['phu_day_du_muc_tieu'])} | {g(v['trich_dan_P'])} | "
                     f"{g(v['trich_dan_R'])} | {g(v['ti_le_loi_cuoi'])} | {v['dung_lai_tu_P']} |")
        L.append("")
        L.append("Dòng \"− kiểm tra trích dẫn\" = RQ3 ở trên (bản nháp đầu của P).")
    L += ["", "Ghi chú: p một phía = tỉ lệ lần lấy mẫu bootstrap mà hệ thứ nhất KHÔNG hơn hệ thứ hai (như Ch.18). "
          "\"Đạt kiểm tra\" không có nghĩa là đúng; xem thêm điểm người chấm (human_eval.py)."]
    (OUT / f"ket_qua_{a.tap}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
