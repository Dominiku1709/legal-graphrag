# -*- coding: utf-8 -*-
"""
r1_so_sanh_thay_doi_3.py - So sanh refs.csv / unresolved.csv TRUOC va SAU Thay doi 3 cua R1 (pham vi van ban cua
danh sach dan chieu). In MOI dong mat di (-) / them vao (+), theo khoa (nguon, dich, loai), va cac dong cung khoa
nhung doi rule_id / cum_goc. Dung de doc lai tung thay doi, xac nhan khong co dong nao doi ngoai y muon.
Truoc: reports/R1_refs_truoc_thay_doi_3.csv, reports/R1_unresolved_truoc_thay_doi_3.csv (ban luu co dinh).
Sau  : data/graph/refs.csv, data/graph/unresolved.csv (hien tai).
Chay: python scripts/r1_so_sanh_thay_doi_3.py
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAP = [("refs.csv", ROOT / "reports" / "R1_refs_truoc_thay_doi_3.csv"),
       ("unresolved.csv", ROOT / "reports" / "R1_unresolved_truoc_thay_doi_3.csv")]


def load(p):
    return list(csv.DictReader(open(p, encoding="utf-8-sig")))


def key(r):
    return r["nguon"], r["dich"], r["loai"]


def main():
    for name, truoc in CAP:
        a = {key(r): r for r in load(truoc)}
        b = {key(r): r for r in load(ROOT / "data" / "graph" / name)}
        mat, them = sorted(set(a) - set(b)), sorted(set(b) - set(a))
        print(f"\n##### {name}: truoc {len(a)} -> sau {len(b)} khoa (nguon, dich, loai) | mat {len(mat)} | them {len(them)}")
        for tag, ks, src in (("-", mat, a), ("+", them, b)):
            for k in ks:
                r = src[k]
                print(f"{tag} {r['nguon']:24} -> {r['dich']:26} {r['loai']:17} {r['rule_id']:20} "
                      f"{r.get('ly_do', '')[:12]:12} | {r['cum_goc'][:70]}")
        doi = sorted(k for k in set(a) & set(b) if (a[k]["rule_id"], a[k]["cum_goc"]) != (b[k]["rule_id"], b[k]["cum_goc"]))
        print(f"  (cung khoa nhung doi rule_id / cum_goc: {len(doi)})")
        for k in doi:
            print(f"  ~ {k[0]} -> {k[1]} | {a[k]['rule_id']} -> {b[k]['rule_id']} | {b[k]['cum_goc'][:60]}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
