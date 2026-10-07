# -*- coding: utf-8 -*-
"""vi_du_dau_ra.py - Sinh vi du DAU RA day du cua he de xuat cho 1 cau hoi (BAO_CAO_PHUONG_PHAP.md muc 3.2).
Chay: python thu_nghiem/vi_du_dau_ra.py ["cau hoi"] [--as-of YYYY-MM-DD]  -> thu_nghiem/ket_qua/vi_du_dau_ra.json
Mac dinh: cau T020 cua bo thu, bo sinh trich nguyen van (khong can LLM)."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from pipeline import LegalQA  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("cau_hoi", nargs="?", default="Log hệ thống dùng cho việc điều tra phải giữ lại tối thiểu mấy tháng?")
ap.add_argument("--as-of", default="2026-10-03")
a = ap.parse_args()
r = LegalQA({"log": None}).answer(a.cau_hoi, as_of=a.as_of)
r["analysis"] = {k: r["analysis"][k] for k in ("text_norm", "refs", "doc_hint", "as_of", "qtype", "no_diacritics")}
out = ROOT / "thu_nghiem" / "ket_qua" / "vi_du_dau_ra.json"
out.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({k: r[k] for k in ("trang_thai", "answer", "check", "tries", "fallback", "ms")}, ensure_ascii=False, indent=1))
print("->", out.relative_to(ROOT))
