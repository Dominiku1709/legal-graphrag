# -*- coding: utf-8 -*-
"""
compare_texts.py - Doi chieu ban text (lam viec) voi ban OCR (tham chieu chinh thuc).
In ra CER/WER va danh sach cho lech; ghi bao cao HTML de soat bang mat.
Chay:
  python src/compare_texts.py data/raw/L91_2025__text_vbpl.txt data/interim/L91_2025__ocr.txt \
         --report docs/ch06/L91_2025_diff.html --csv docs/ch06/L91_2025_lech.csv
"""
import argparse
import csv
import difflib
import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from text_norm import normalize_text  # noqa: E402


def prep(s):
    s = re.sub(r"<<<TRANG \d+>>>", " ", s)
    s = normalize_text(s)
    return re.sub(r"\s+", " ", s).strip()


def edit_distance(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def cer(ref, hyp):
    return edit_distance(ref, hyp) / max(len(ref), 1)


def wer(ref, hyp):
    return edit_distance(ref.split(), hyp.split()) / max(len(ref.split()), 1)


def word_diffs(ref, hyp, ctx=4):
    rw, hw = ref.split(), hyp.split()
    sm = difflib.SequenceMatcher(a=rw, b=hw, autojunk=False)
    out = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        out.append({
            "loai": {"replace": "thay", "delete": "thieu_trong_ocr", "insert": "thua_trong_ocr"}[op],
            "ban_text": " ".join(rw[i1:i2]), "ban_ocr": " ".join(hw[j1:j2]),
            "ngu_canh": " ".join(rw[max(0, i1 - ctx):i1]) + " [...] " + " ".join(rw[i2:i2 + ctx]),
        })
    return out


def html_report(ref, hyp, path):
    rw, hw = ref.split(), hyp.split()
    sm = difflib.SequenceMatcher(a=rw, b=hw, autojunk=False)
    parts = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        a, b = html.escape(" ".join(rw[i1:i2])), html.escape(" ".join(hw[j1:j2]))
        if op == "equal":
            parts.append(a)
        else:
            if a:
                parts.append(f'<del style="background:#fcebeb">{a}</del>')
            if b:
                parts.append(f'<ins style="background:#e1f5ee">{b}</ins>')
    Path(path).write_text("<meta charset='utf-8'><p style='font-family:serif;line-height:1.8'>"
                          + " ".join(parts) + "</p>", encoding="utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("ban_text")
    ap.add_argument("ban_ocr")
    ap.add_argument("--report")
    ap.add_argument("--csv")
    a = ap.parse_args()
    ref = prep(Path(a.ban_text).read_text(encoding="utf-8"))
    hyp = prep(Path(a.ban_ocr).read_text(encoding="utf-8"))
    diffs = word_diffs(ref, hyp)
    print(f"CER = {cer(ref, hyp):.4f}   WER = {wer(ref, hyp):.4f}   so cho lech = {len(diffs)}")
    for d in diffs[:30]:
        print(f"  [{d['loai']}] text='{d['ban_text']}'  ocr='{d['ban_ocr']}'   ...{d['ngu_canh']}...")
    if a.report:
        html_report(ref, hyp, a.report)
    if a.csv:
        with open(a.csv, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["loai", "ban_text", "ban_ocr", "ngu_canh", "ket_luan", "nguoi_soat"])
            w.writeheader()
            for d in diffs:
                w.writerow({**d, "ket_luan": "", "nguoi_soat": ""})
