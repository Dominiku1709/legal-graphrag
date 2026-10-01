# -*- coding: utf-8 -*-
"""
check_pdf.py - Kiem tra PDF co lop chu hay chi la anh scan.
Chay:  python src/check_pdf.py data/raw/*.pdf
"""
import sys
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
    for p in sys.argv[1:]:
        verdict, n, rows, sample, meta = inspect(p)
        print(f"== {p}: {n} trang -> co_lop_chu = {verdict}")
        print(f"   producer: {meta.get('producer', '')!r}")
        for i, c, im, ok in rows[:5]:
            print(f"   trang {i}: {c} ky tu, {im} anh {'(co chu)' if ok else '(KHONG co chu)'}")
        if verdict != "khong":
            print(f"   mau chu trang 1: {sample!r}")
