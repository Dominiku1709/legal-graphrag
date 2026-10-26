# -*- coding: utf-8 -*-
"""ch21_phieu_cham.py - Chuong 21 (muc 21.3): tao phieu cham AN DANH cho cac cau trong mau (ch21_chon_mau.py).
Goi src/human_eval.py make (an ten he thong, tron thu tu, khoa luu rieng) roi them sheet "Can_cu": nguyen van DAY DU
moi can cu duoc trich (ten Dieu, cau dan cua khoan cha, noi dung, cac diem con) de nguoi cham doi chieu khong can mo corpus.
  python finetune/ch21_phieu_cham.py --tap test --he P B1 --mau docs/ch21/mau_cham_nguoi.txt --out docs/ch21/phieu_cham.xlsx
-> phieu_cham.xlsx (gui 2 nguoi cham, moi nguoi 1 ban) + phieu_cham_khoa.json (KHONG gui nguoi cham)"""
import argparse
import json
import sys
import tempfile
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import human_eval  # noqa: E402
from chatbot import can_cu_day_du  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tap", choices=("dev", "test"), required=True)
    ap.add_argument("--he", nargs="+", default=["P", "B1"])
    ap.add_argument("--mau", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    mau = {x.strip() for x in open(a.mau, encoding="utf-8") if x.strip()}
    tmp = Path(tempfile.mkdtemp())
    files, ids = [], set()
    for h in a.he:
        rows = [json.loads(x) for x in open(ROOT / "data" / "runs" / f"e2e_{h}_{a.tap}.jsonl", encoding="utf-8") if x.strip()]
        rows = [r for r in rows if r["qid"] in mau]
        assert {r["qid"] for r in rows} == mau, f"{h}: thieu cau trong mau"
        p = tmp / f"e2e_{h}_{a.tap}.jsonl"
        p.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
        files.append(str(p))
        ids |= {c for r in rows for c in r["cited"]}
    human_eval.make(files, a.out)
    k = Path(str(a.out).replace(".xlsx", "_khoa.json"))
    khoa = json.loads(k.read_text(encoding="utf-8"))
    for v in khoa.values():                                       # ghi ten he that thay vi duong dan tam
        v["file"] = Path(v["file"]).name
    k.write_text(json.dumps(khoa, ensure_ascii=False, indent=1), encoding="utf-8")
    wb = load_workbook(a.out)
    ws = wb.create_sheet("Can_cu")
    ws.append(["ma", "dieu", "cau_dan_khoan_cha", "noi_dung", "cac_muc_con"])
    for i in sorted(ids):
        d = can_cu_day_du(i)
        ws.append([i, d["dieu"], " | ".join(d["cau_dan"]), d["noi_dung"], "\n".join(d["muc_con"])])
    for col, w in zip("ABCDE", [26, 40, 45, 70, 70]):
        ws.column_dimensions[col].width = w
    for row in ws.iter_rows():
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.font = Font(name="Arial", size=10, bold=c.row == 1)
    wb.save(a.out)
    print(f"Them sheet Can_cu: {len(ids)} can cu. Khoa: {k.name} (KHONG gui nguoi cham)")


if __name__ == "__main__":
    main()
