# -*- coding: utf-8 -*-
"""rq1_cham_lai.py - Cham lai RQ1 (Ch.15) tren tap TEST DA DUYET, KHONG chay lai NB3: dung lai xep hang top-50 da luu
(data/runs/ft_test_<he>.json trong ket_qua_nb3_test.zip, NB3 ngay 11/10) va chi doi can cu dung (gold).

Buoc 1 (tu kiem): cham lai voi ban goc qa_test.jsonl -> phai trung KHOP tung so trong eval_test_test.json da luu
        (neu khong khop -> dung, khong bao gi bao so).
Buoc 2: cham voi qa_test_duyet.jsonl -> R@k, MRR@10, nDCG@10 tung he + KTC 95% + bootstrap ghep cap (2.000 lan, seed 42).
Chi ghi SO TONG HOP (khong co cau hoi, khong co ket qua tung cau) -> docs/ch15/rq1_sau_duyet_test.json + .md.

  python scripts/rq1_cham_lai.py [--zip docs/ch15/bang_chung/v2_10_10/ket_qua_nb3_test.zip]
        [--goc data/qa/qa_test.jsonl] [--duyet data/qa/qa_test_duyet.jsonl]
"""
import argparse
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from evaluate_retrieval import bootstrap_ci, evaluate, paired_bootstrap  # noqa: E402

DO = ("R@1", "R@5", "R@10", "MRR@10", "nDCG@10")
SO_SANH = [("F1-D2-s42", "M0"), ("F1-D2-s42", "M2"), ("F1-D2-s42", "B1"),
           ("RRF(B1,F1-D2-s42)", "RRF(B1,M2)"), ("RRF(B1,F1-D2-s42)", "B1")]


def ten_file(he):
    return "ft_test_" + (he.replace("RRF(", "RRF_").replace(",", "_").replace(")", "") if he.startswith("RRF(") else he) + ".json"


def doc_zip(p):
    z = zipfile.ZipFile(p)
    ten = {Path(n).name: n for n in z.namelist()}
    ev = json.loads(z.read(ten["eval_test_test.json"]))
    runs = {}
    for he in ev["he"]:
        f = ten_file(he)
        if f in ten:
            runs[he] = json.loads(z.read(ten[f]))
    return ev, runs


def doc(p):
    return [json.loads(x) for x in open(p, encoding="utf-8") if x.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", default=str(ROOT / "docs/ch15/bang_chung/v2_10_10/ket_qua_nb3_test.zip"))
    ap.add_argument("--goc", default=str(ROOT / "data/qa/qa_test.jsonl"))
    ap.add_argument("--duyet", default=str(ROOT / "data/qa/qa_test_duyet.jsonl"))
    ap.add_argument("--ra", default=str(ROOT / "docs/ch15/rq1_sau_duyet_test"))
    a = ap.parse_args()
    ev, runs = doc_zip(a.zip)
    thieu = [h for h in ev["he"] if h not in runs]
    # Buoc 1: tu kiem tren ban goc
    goc = doc(a.goc)
    lech = []
    for he, run in runs.items():
        tb, _ = evaluate(run, goc, DO)
        for m in DO:
            luu = ev["he"][he]["tb"][m]
            if abs(tb[m] - luu) > 1e-9:
                lech.append(f"{he} {m}: cham lai {tb[m]:.6f} != da luu {luu:.6f}")
    print(f"Buoc 1 - tu kiem voi ban goc: {len(runs)} he co xep hang ({len(thieu)} he khong co file: {thieu}); "
          f"{'KHOP TOAN BO' if not lech else f'{len(lech)} chi so LECH'}")
    if lech:
        for x in lech[:20]:
            print("  [LECH]", x)
        sys.exit("DUNG: cham lai khong tai lap duoc so da luu -> khong bao so nao.")
    # Buoc 2: tap da duyet
    duyet = doc(a.duyet)
    q_goc = {q["qid"] for q in goc if q["gold"]}
    q_moi = {q["qid"] for q in duyet if q["gold"]}
    kq = {"nguon_xep_hang": Path(a.zip).name, "so_cau_co_can_cu_goc": len(q_goc), "so_cau_co_can_cu_sau_duyet": len(q_moi),
          "cau_bi_loai_hoac_thanh_ngoai_pham_vi": len(q_goc - q_moi), "cau_moi_co_can_cu": len(q_moi - q_goc),
          "he": {}, "so_sanh": {}}
    if q_moi - q_goc - set(next(iter(runs.values()))):
        sys.exit("DUNG: co cau khong co xep hang trong NB3")
    rows = {}
    for he, run in runs.items():
        tb_goc = ev["he"][he]["tb"]
        tb, r = evaluate(run, duyet, DO)
        rows[he] = r
        kq["he"][he] = {"goc": {m: round(tb_goc[m], 4) for m in DO}, "sau_duyet": {m: round(tb[m], 4) for m in DO},
                        "ktc95_R@5_sau_duyet": [round(x, 4) for x in bootstrap_ci(r, "R@5")]}
    for x, y in SO_SANH:
        if x in rows and y in rows:
            kq["so_sanh"][f"{x} vs {y}"] = {m: dict(zip(("chenh", "p_mot_phia"), map(lambda v: round(v, 4),
                                                   paired_bootstrap(rows[x], rows[y], m)))) for m in ("R@5", "MRR@10", "nDCG@10")}
    Path(a.ra).parent.mkdir(parents=True, exist_ok=True)
    Path(a.ra + ".json").write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding="utf-8")
    f = lambda v: f"{v:.4f}".replace(".", ",")
    L = ["# RQ1 chấm lại trên tập TEST đã duyệt (scripts/rq1_cham_lai.py)", "",
         f"Xếp hạng top-50 dùng lại từ `{Path(a.zip).name}` (NB3 11/10, không chạy lại). Bước tự kiểm: chấm lại trên bản gốc "
         "khớp toàn bộ số đã lưu.", "",
         f"Câu có căn cứ: gốc {kq['so_cau_co_can_cu_goc']}, sau duyệt {kq['so_cau_co_can_cu_sau_duyet']} "
         f"(bỏ/thành ngoài phạm vi {kq['cau_bi_loai_hoac_thanh_ngoai_pham_vi']}).", "",
         "| Hệ | R@5 gốc | R@5 sau duyệt | KTC 95% | MRR@10 gốc | MRR@10 sau duyệt | nDCG@10 gốc | nDCG@10 sau duyệt |",
         "|---|---|---|---|---|---|---|---|"]
    for he, v in kq["he"].items():
        L.append(f"| {he} | {f(v['goc']['R@5'])} | {f(v['sau_duyet']['R@5'])} | {v['ktc95_R@5_sau_duyet']} | "
                 f"{f(v['goc']['MRR@10'])} | {f(v['sau_duyet']['MRR@10'])} | {f(v['goc']['nDCG@10'])} | {f(v['sau_duyet']['nDCG@10'])} |")
    L += ["", "| So sánh (sau duyệt) | ΔR@5 | p | ΔMRR@10 | p | ΔnDCG@10 | p |", "|---|---|---|---|---|---|---|"]
    for k, v in kq["so_sanh"].items():
        L.append(f"| {k} | " + " | ".join(f"{f(v[m]['chenh'])} | {f(v[m]['p_mot_phia'])}" for m in ("R@5", "MRR@10", "nDCG@10")) + " |")
    L += ["", "p một phía = tỉ lệ lần bootstrap (2.000, seed 42) hệ thứ nhất KHÔNG hơn hệ thứ hai, như Ch.15."]
    Path(a.ra + ".md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
