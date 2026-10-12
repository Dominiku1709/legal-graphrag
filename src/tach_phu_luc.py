# -*- coding: utf-8 -*-
"""
tach_phu_luc.py - Luu rieng phan PHU LUC nam sau khoi chu ky (phan ket) cua moi van ban.
Theo huong dan (buoc 1.2 muc 5, Chuong 7 muc 7.6): phu luc KHONG dua vao units.jsonl.
  - mau_bieu  : mau don, mau quyet dinh... -> bo khoi corpus (chi luu de tra cuu)
  - danh_muc  : danh muc co tinh quy pham -> BAO GVHD quyet dinh xu ly rieng
  - quy_chuan : quy chuan ky thuat ban hanh kem theo -> BAO GVHD (cau truc 1.1, 2.1... khong theo Dieu)
Chay sau 'parse_legal.py extract':  python src/tach_phu_luc.py
Dau ra: data/phu_luc/<doc_id>__<PL>.txt, data/phu_luc/phu_luc.csv (NGOAI data/corpus: khong phai corpus)
"""
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import parse_legal as pl  # noqa: E402

OUT = pl.PHU_LUC
RE_PL = re.compile(r"^(PHỤ LỤC(\s+[IVX]+)?|QCVN\s+\d+:\d{4}/[A-ZĐ]+)$")


def loai(tieu_de):
    t = tieu_de.upper()
    if t.startswith("QCVN") or "QUY CHUẨN" in t:
        return "quy_chuan"
    if "MẪU" in t or "BIỂU MẪU" in t:
        return "mau_bieu"
    if "DANH MỤC" in t or "SẢN PHẨM" in t:
        return "danh_muc"
    return "mau_bieu"          # phu luc khong ten, chi gom 'Mau so ...'


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for f in sorted(pl.INTERIM.glob("*.txt")):
        lines = f.read_text(encoding="utf-8").split("\n")
        _, _, tail = pl.split_sections(lines)
        starts = [i for i, l in enumerate(tail) if RE_PL.match(l)]
        # QCVN: chi lay lan xuat hien dau tien (tieu de lap lai o trang bia)
        seen_qcvn = False
        keep = []
        for i in starts:
            if tail[i].startswith("QCVN"):
                if seen_qcvn:
                    continue
                seen_qcvn = True
            keep.append(i)
        for n, i in enumerate(keep):
            j = keep[n + 1] if n + 1 < len(keep) else len(tail)
            block = tail[i:j]
            ten = next((l for l in block[1:4] if not l.startswith("(Kèm theo")), "")
            if ten.startswith(("Mẫu số", "PHỤ LỤC", "QCVN")) and "SẢN PHẨM" not in ten:
                ten = "" if ten.startswith("Mẫu số") else ten
            ma = re.sub(r"\s+", "", block[0].replace("PHỤ LỤC", "PL")).replace(":", "_").replace("/", "_") or "PL"
            p = OUT / f"{f.stem}__{ma}.txt"
            p.write_text("\n".join(block), encoding="utf-8")
            rows.append({"doc_id": f.stem, "phu_luc": block[0], "tieu_de": ten, "loai": loai(ten or block[0]),
                         "so_dong": len(block), "file": p.name,
                         "xu_ly": {"mau_bieu": "bo khoi corpus", "danh_muc": "BAO GVHD",
                                   "quy_chuan": "BAO GVHD"}[loai(ten or block[0])]})
    with open(OUT / "phu_luc.csv", "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(f"{r['doc_id']:14s} {r['phu_luc']:18s} {r['loai']:10s} {r['so_dong']:4d} dong  {r['tieu_de'][:70]}")


if __name__ == "__main__":
    main()
