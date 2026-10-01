# -*- coding: utf-8 -*-
"""
ocr_pdf.py - Nhan dang chu (OCR) cho PDF anh scan bang Tesseract (tieng Viet).
Chay:
  python src/ocr_pdf.py data/raw/L91_2025.pdf --out data/interim/L91_2025__ocr.txt
Tuy chon:
  --dpi 300          do phan giai khi chuyen trang PDF thanh anh (khuyen nghi 300)
  --psm 4            che do phan trang cua Tesseract (4 = mot cot van ban; 6 = mot khoi)
  --binarize         nhi phan hoa anh (den/trang) truoc khi OCR
  --denoise          loc trung vi 3x3 de xoa cham nhieu
  --tessdata DIR     thu muc chua vie.traineddata (neu khong cai goi he thong)
"""
import argparse
import io
from pathlib import Path

import pymupdf
import pytesseract
from PIL import Image, ImageFilter, ImageOps


def page_images(pdf_path, dpi=300):
    doc = pymupdf.open(pdf_path)
    for page in doc:
        pix = page.get_pixmap(dpi=dpi)
        yield Image.open(io.BytesIO(pix.tobytes("png")))


def preprocess(img, binarize=False, denoise=False):
    g = ImageOps.grayscale(img)
    if denoise:
        g = g.filter(ImageFilter.MedianFilter(3))   # xoa cham nhieu (muoi tieu)
    g = ImageOps.autocontrast(g)
    if binarize:
        g = g.point(lambda v: 255 if v > 170 else 0)
    return g


def ocr_pdf(pdf_path, dpi=300, psm=4, binarize=False, tessdata=None, denoise=False):
    cfg = f"--psm {psm}" + (f' --tessdata-dir "{tessdata}"' if tessdata else "")
    pages = []
    for i, img in enumerate(page_images(pdf_path, dpi), start=1):
        text = pytesseract.image_to_string(preprocess(img, binarize, denoise), lang="vie", config=cfg)
        pages.append(f"<<<TRANG {i}>>>\n{text.strip()}")
    return "\n".join(pages)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--out", required=True)
    ap.add_argument("--dpi", type=int, default=300)
    ap.add_argument("--psm", type=int, default=4)
    ap.add_argument("--binarize", action="store_true")
    ap.add_argument("--tessdata")
    ap.add_argument("--denoise", action="store_true")
    a = ap.parse_args()
    txt = ocr_pdf(a.pdf, a.dpi, a.psm, a.binarize, a.tessdata, a.denoise)
    Path(a.out).write_text(txt, encoding="utf-8")
    print(f"Da OCR {a.pdf} -> {a.out} ({len(txt)} ky tu)")
