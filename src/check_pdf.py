# -*- coding: utf-8 -*-
"""
check_pdf.py - Kiem tra PDF co lop chu hay chi la anh scan (Chuong 5, muc 5.6).
Chay:  python src/check_pdf.py data/raw/*.pdf                       # in ra man hinh
       python src/check_pdf.py data/raw/*.pdf --json docs/check_pdf.json   # + ghi ket qua (inventory_to_json doc file nay)
co_lop_chu: co (>= 90% trang co chu) | khong (<= 10%) | mot_phan (con lai).
"""
import datetime
import hashlib
import json
import sys
from pathlib import Path

import pymupdf  # pip install pymupdf


def inspect(path, min_chars=200):
    doc = pymupdf.open(path)
    text_pages, rows = 0, []
    for i, page in enumerate(doc, start=1):
        text = page.get_text("text")
        n_chars = len(text.strip())
        n_imgs = len(page.get_images(full=True))
        has_text = n_chars >= min_chars
        text_pages += has_text
        rows.append((i, n_chars, n_imgs, has_text))
    ratio = text_pages / max(len(doc), 1)
    verdict = "co" if ratio >= 0.9 else ("khong" if ratio <= 0.1 else "mot_phan")
    sample = doc[0].get_text("text").strip().replace("\n", " ")[:120] if len(doc) else ""
    return verdict, len(doc), rows, sample, doc.metadata


if __name__ == "__main__":
    args = sys.argv[1:]
    out = None
    if "--json" in args:
        i = args.index("--json")
        out, args = Path(args[i + 1]), args[:i] + args[i + 2:]
    ket_qua = {}
    for p in args:
        verdict, n, rows, sample, meta = inspect(p)
        ket_qua[Path(p).stem.split("__")[0]] = {
            "file": Path(p).name, "sha256": hashlib.sha256(Path(p).read_bytes()).hexdigest(), "so_trang": n,
            "trang_co_chu": [i for i, c, im, ok in rows if ok], "co_lop_chu": verdict,
            "producer": meta.get("producer", ""), "ngay_kiem": datetime.date.today().isoformat()}
        print(f"== {p}: {n} trang -> co_lop_chu = {verdict}")
        print(f"   producer: {meta.get('producer', '')!r}")
        for i, c, im, ok in rows[:5]:
            print(f"   trang {i}: {c} ky tu, {im} anh {'(co chu)' if ok else '(KHONG co chu)'}")
        if verdict != "khong":
            print(f"   mau chu trang 1: {sample!r}")
    if out:
        out.write_text(json.dumps(ket_qua, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"-> {out}")
