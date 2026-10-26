# -*- coding: utf-8 -*-
"""eval_refs.py - Danh gia trich xuat canh (Chuong 10, nhiem vu 10.4): so data/graph/refs.csv voi dap an
data/gold/gold_refs.csv theo tung loai canh, tach van ban DUNG DE VIET QUY TAC (L91_2025, theo tai lieu Ch.10)
va van ban KIEM TRA (mau 15 Dieu cua ND356_2025 va L116_2025). Du doan chi tinh trong pham vi da lam dap an
(toan van L91; cac Dieu duoc chon cua ND356, L116).
Chay: python src/eval_refs.py  -> docs/ch10/danh_gia.md, docs/ch10/danh_gia.json"""
import csv
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# (ten nhom, file dap an, file pham vi, van ban)
NHOM = [("A. Văn bản viết quy tắc (Luật 91, toàn văn)", "gold_refs.csv", "kiem_toan_cau.json", ["L91_2025"]),
        ("B. Văn bản kiểm tra vòng 1 (NĐ 356 + Luật 116, mỗi văn bản 15 Điều; đã dùng để sửa quy tắc ở vòng 2)",
         "gold_refs.csv", "kiem_toan_cau.json", ["ND356_2025", "L116_2025"]),
        ("C. Văn bản kiểm tra độc lập (NĐ 330 + NĐ 333, mỗi văn bản 15 Điều; làm đáp án sau vòng 2)",
         "gold_refs_heldout.csv", "kiem_toan_cau_heldout.json", ["ND330_2026", "ND333_2026"]),
        ("D. Văn bản kiểm tra độc lập vòng 3 (NĐ 331 + NĐ 332, mỗi văn bản 15 Điều; chọn và làm đáp án sau khi đóng băng quy tắc v3)",
         "gold_refs_D.csv", "kiem_toan_cau_D.json", ["ND331_2026", "ND332_2026"])]


def trong_pham_vi(uid, pv):
    doc = uid.split(".")[0]
    if doc not in pv:
        return False
    if pv[doc] == "toan_van":
        return True
    return any(uid == d or uid.startswith(d + ".") for d in pv[doc])


def prf(g, p):
    tp = len(g & p)
    pr = tp / len(p) if p else (1.0 if not g else 0.0)
    rc = tp / len(g) if g else (1.0 if not p else 0.0)
    return tp, pr, rc, (2 * pr * rc / (pr + rc) if pr + rc else 0.0)


def main(pred_path=ROOT / "data/graph/refs.csv", ghi=True):
    kq, md = {}, []
    for ten, gf, pf, docs in NHOM:
        pv = json.load(open(ROOT / "data/gold" / pf, encoding="utf-8"))["pham_vi"]
        G = {(r["nguon"], r["dich"], r["loai"]) for r in csv.DictReader(open(ROOT / "data/gold" / gf, encoding="utf-8-sig"))}
        P = {(r["nguon"], r["dich"], r["loai"]) for r in csv.DictReader(open(pred_path, encoding="utf-8-sig"))
             if trong_pham_vi(r["nguon"], pv)}
        g = {x for x in G if x[0].split(".")[0] in docs}
        p = {x for x in P if x[0].split(".")[0] in docs}
        kq[ten] = {}
        md += [f"### {ten}", "", "| Loại cạnh | Đáp án | Dự đoán | Đúng | P | R | F1 |", "|---|---|---|---|---|---|---|"]
        for loai in sorted({x[2] for x in g | p}) + ["TẤT CẢ"]:
            gg = g if loai == "TẤT CẢ" else {x for x in g if x[2] == loai}
            pp = p if loai == "TẤT CẢ" else {x for x in p if x[2] == loai}
            tp, pr, rc, f1 = prf(gg, pp)
            kq[ten][loai] = {"dap_an": len(gg), "du_doan": len(pp), "dung": tp, "P": pr, "R": rc, "F1": f1,
                             "bo_sot": sorted(gg - pp), "thua": sorted(pp - gg)}
            f = lambda x: f"{x:.3f}".replace(".", ",")  # noqa: E731
            md.append(f"| {loai} | {len(gg)} | {len(pp)} | {tp} | {f(pr)} | {f(rc)} | {f(f1)} |")
        md += ["", "Bỏ sót (có trong đáp án, bộ trích xuất không ra):"]
        md += [f"- `{a}` → `{b}` ({c})" for a, b, c in sorted(g - p)] or ["- không có"]
        md += ["", "Thừa (bộ trích xuất ra, đáp án không có):"]
        md += [f"- `{a}` → `{b}` ({c})" for a, b, c in sorted(p - g)] or ["- không có"]
        md.append("")
    if ghi:
        (ROOT / "docs/ch10").mkdir(parents=True, exist_ok=True)
        (ROOT / "docs/ch10/danh_gia.json").write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding="utf-8")
    return kq, md


if __name__ == "__main__":
    kq, md = main()
    print("\n".join(md))
