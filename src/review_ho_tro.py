# -*- coding: utf-8 -*-
"""
review_ho_tro.py - Ho tro KIEM TRA THU CONG review_sheet.csv (Chuong 7): voi moi Dieu duoc chon mau, tinh san
  trang_pdf          : Dieu nam o trang nao cua PDF ban goc (data/raw/<doc_id>.pdf) - de mo dung trang ma doi chieu
  doi_chieu_tu_dong  : tom tat ket qua Chuong 6 trong pham vi Dieu do (so cho lech giua ban text va OCR, theo ket luan)
Nguoi kiem tra VAN PHAI tu doc Dieu tren PDF va dien ket_qua - hai cot nay chi giup tim nhanh va biet cho nao da co
ket luan tu dong. Khong co OCR / bien ban Chuong 6 thi hai cot de trong.

Cach tinh: than van ban .docx (chua ap dung corrections, giong doi_chieu_pdf.py) duoc can theo tu voi OCR lan 1
(data/interim/ocr/<doc>__ocr.txt, co dau <<<TRANG n>>>); vi tri dau / cuoi cua Dieu trong ban text -> trang trong OCR.
Cho lech lay tu docs/ch06/<doc>_lech.csv (cot vi_tri = khoang tu trong ban text, ket_luan da chot).
"""
import csv
import difflib
import sys
from bisect import bisect_right
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import parse_legal as pl  # noqa: E402

ROOT = pl.ROOT
OCR1 = ROOT / "data" / "interim" / "ocr"
CH06 = ROOT / "docs" / "ch06"
TEN_KL = {"ocr_sai": "OCR đọc sai", "trinh_bay": "trình bày", "text_sai": "LỖI BẢN TEXT (đã sửa qua corrections)",
          "khong_ro": "không rõ", "can_soat": "CHƯA SOÁT"}


def _span_dieu(doc_id, so_dieu):
    """-> (danh sach tu cua than van ban, {so_dieu: (tu_dau, tu_cuoi)}). Quet dong 'Điều N.' theo dung thu tu cua corpus
    (bo qua 'Điều ...' trong doan trich dan sua doi luat khac vi so khong khop so dang cho)."""
    f = pl.RAW / f"{doc_id}__text_tvpl.docx"
    lines = pl.clean_text(pl.extract_docx(f)).split("\n")
    _, body, _ = pl.split_sections(lines)
    words, start, k = [], {}, 0
    for ln in body:
        m = pl.RE_DIEU.match(ln)
        if m and k < len(so_dieu) and m.group(1) == so_dieu[k]:
            start[so_dieu[k]] = len(words)
            k += 1
        words += ln.split()
    keys = [d for d in so_dieu if d in start]
    span = {d: (start[d], start[keys[i + 1]] if i + 1 < len(keys) else len(words)) for i, d in enumerate(keys)}
    return words, span


def _trang(ref, doc_id):
    """Moi tu cua ban text -> so trang PDF (theo can chinh voi OCR lan 1)."""
    import doi_chieu_pdf as dc
    p = OCR1 / f"{doc_id}__ocr.txt"
    if not p.exists():
        return None
    hyp, pages = dc.ban_ocr(p)
    if not hyp:
        return None
    anchors_i, anchors_p = [], []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(a=ref, b=hyp, autojunk=False).get_opcodes():
        if op == "equal":
            for t in range(i2 - i1):
                anchors_i.append(i1 + t)
                anchors_p.append(pages[j1 + t])
    if not anchors_i:
        return None

    def page_of(i):
        k = max(0, bisect_right(anchors_i, i) - 1)
        return anchors_p[k]
    return page_of


def _lech(doc_id):
    p = CH06 / f"{doc_id}_lech.csv"
    if not p.exists():
        return None
    out = []
    for r in csv.DictReader(open(p, encoding="utf-8-sig")):
        a, b = (int(x) for x in r["vi_tri"].split("-"))
        out.append((a, b, r["ket_luan"]))
    return out


def ho_tro(doc_id, so_dieu_can):
    """so_dieu_can: list so Dieu (chuoi, theo thu tu corpus). -> {so_dieu: (trang_pdf, doi_chieu_tu_dong)}."""
    from parse_legal import load_units
    so_dieu = [u["number"] for u in sorted(load_units(), key=lambda u: u["order"])
               if u["doc_id"] == doc_id and u["level"] == "dieu"]
    try:
        ref, span = _span_dieu(doc_id, so_dieu)
    except Exception:
        return {}
    page_of, lech = _trang(ref, doc_id), _lech(doc_id)
    out = {}
    for d in so_dieu_can:
        if d not in span:
            continue
        a, b = span[d]
        trang = ""
        if page_of:
            p1, p2 = page_of(a), page_of(max(a, b - 1))
            trang = str(p1) if p1 == p2 else f"{p1}–{p2}"
        tom = ""
        if lech is not None:
            c = Counter(kl for x, y, kl in lech if a <= x < b)
            tom = "0 chỗ lệch với OCR" if not c else f"{sum(c.values())} chỗ lệch với OCR: " + ", ".join(
                f"{n} {TEN_KL.get(k, k)}" for k, n in c.most_common())
        out[d] = (trang, tom)
    return out
