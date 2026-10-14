# -*- coding: utf-8 -*-
"""
r7_anh_huong_r6.py - R7 muc 3.1: loi sua truoc dong bang lam doi ket qua R6 bao nhieu.
Chay script R6 cua Minh (KHONG sua) tren 3 phien ban do thi lay tu git (truoc R1 9cff513, sau Thay doi 2 59187b8,
kg-v1.0), so trang thai TU DONG cua cac diem uy quyen. Ghi reports/R7_anh_huong_r6.json.
Can goi R6 (mac dinh reports/phanhoi/R6_phan_tich_v4: src/r6_phan_tich.py, out/decree_scope_manual.csv,
out/goi_y_doc_tay.csv). Thu muc tam: --tam (mac dinh $TEMP/r7v).
Chay: python scripts/r7_anh_huong_r6.py [--r6 <thu muc goi R6>] [--tam <thu muc>]
"""
import argparse
import csv
import json
import os
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BAN = [("truoc_R1", "9cff513"), ("sau_thay_doi_2", "59187b8"), ("kg-v1.0", "kg-v1.0")]
FILES = ["data/graph/nodes.csv", "data/graph/edges.csv", "data/graph/refs.csv", "data/graph/unresolved.csv",
         "data/corpus/units.jsonl", "data/corpus/documents.json"]


def chay(r6, tam, ten, rev):
    d = tam / ten
    for f in FILES:
        p = d / f
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(subprocess.run(["git", "-C", str(ROOT), "show", f"{rev}:{f}"], capture_output=True, check=True).stdout)
    out = d / "out"
    subprocess.run([sys.executable, str(r6 / "src" / "r6_phan_tich.py"), "--graph", str(d / "data/graph"),
                    "--units", str(d / "data/corpus/units.jsonl"), "--documents", str(d / "data/corpus/documents.json"),
                    "--scope", str(r6 / "out/decree_scope_manual.csv"), str(r6 / "out/goi_y_doc_tay.csv"),
                    "--out", str(out)], capture_output=True, check=True, env={**os.environ, "PYTHONUTF8": "1"})
    B = json.loads((out / "analysis.json").read_text(encoding="utf-8"))["B"]
    bang = {r["ma"] if "ma" in r else r[next(iter(r))]: r for r in csv.DictReader(open(out / "delegation_table.csv",
                                                                                         encoding="utf-8-sig"))}
    qdct = [l for l in (d / "data/graph/edges.csv").read_text(encoding="utf-8-sig").splitlines() if ",QUY_DINH_CHI_TIET," in l]
    return {"commit": rev, "QUY_DINH_CHI_TIET": len(qdct), "QUY_DINH_CHI_TIET_toi_L91": sum(",L91_2025" in l for l in qdct),
            "diem_trong_hai_luat": B["trong_hai_luat"], "tong_tu_dong": B["tong_tu_dong"],
            "theo_van_ban_tu_dong": B["theo_van_ban_tu_dong"], "tong_tay": B["tong_tay"]}, bang


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--r6", default=str(ROOT / "reports" / "phanhoi" / "R6_phan_tich_v4"))
    ap.add_argument("--tam", default=str(Path(os.environ.get("TEMP", tempfile.gettempdir())) / "r7v"))
    a = ap.parse_args()
    r6, tam = Path(a.r6), Path(a.tam)
    kq, bang = {}, {}
    for ten, rev in BAN:
        kq[ten], bang[ten] = chay(r6, tam, ten, rev)
    t, s = bang["truoc_R1"], bang["kg-v1.0"]
    doi = [{"diem": k, "truoc_R1": t[k]["trang_thai_tu_dong"], "kg-v1.0": s[k]["trang_thai_tu_dong"],
            "tay": s[k]["trang_thai_tay"]} for k in sorted(s) if t[k]["trang_thai_tu_dong"] != s[k]["trang_thai_tu_dong"]]
    kq["doi_trang_thai_tu_dong_truoc_R1_sang_kg_v1"] = {"so_diem": len(doi), "theo_kieu": {
        f"{a_} -> {b_}": n for (a_, b_), n in Counter((x["truoc_R1"], x["kg-v1.0"]) for x in doi).items()}, "diem": doi}
    kq["khop_tu_dong_va_tay"] = {ten: sum(b[k]["trang_thai_tu_dong"] == b[k]["trang_thai_tay"] for k in b)
                                 for ten, b in bang.items()}
    kq["so_diem_trong_bang"] = len(s)
    kq["con_lech_tay_o_kg_v1"] = [{"diem": k, "tu_dong": s[k]["trang_thai_tu_dong"], "tay": s[k]["trang_thai_tay"]}
                                  for k in sorted(s) if s[k]["trang_thai_tu_dong"] != s[k]["trang_thai_tay"]]
    kq["goi_r6"] = str(r6.relative_to(ROOT)) if r6.is_relative_to(ROOT) else str(r6)
    out = ROOT / "reports" / "R7_anh_huong_r6.json"
    out.write_text(json.dumps(kq, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: (v["tong_tu_dong"] if isinstance(v, dict) and "tong_tu_dong" in v else v)
                      for k, v in kq.items() if k not in ("doi_trang_thai_tu_dong_truoc_R1_sang_kg_v1", "con_lech_tay_o_kg_v1")},
                     ensure_ascii=False))
    print(f"-> {out.relative_to(ROOT)}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
