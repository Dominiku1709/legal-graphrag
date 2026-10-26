# -*- coding: utf-8 -*-
"""xoa_log.py - Chuong 20.4: quan ly nhat ky chatbot (logs/qa_log.jsonl, logs/feedback.jsonl).

  python scripts/xoa_log.py --ra_soat              # tim dong con nghi co thong tin ca nhan (sau khi da che) -> ra soat bang mat
  python scripts/xoa_log.py --truoc 2026-11-15     # xoa cac dong ghi TRUOC ngay nay
  python scripts/xoa_log.py --het_han              # neu hom nay da qua HAN_XOA_LOG (src/chatbot.py) -> xoa toan bo nhat ky
Nhat ky that KHONG dua len GitHub (logs/ nam trong .gitignore).
"""
import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from chatbot import HAN_XOA_LOG, LOG_DIR  # noqa: E402

FILES = ("qa_log.jsonl", "feedback.jsonl")
# Mau nghi van rong hon bo che (de nguoi ra soat xem): day so dai, @, chuoi giong ten rieng sau "tôi là"/"tên"
NGHI = re.compile(r"\d[\d\s.-]{7,}\d|@|(?i:tôi là|tên tôi|tên là)\s+\S+")


def doc(p):
    return [json.loads(x) for x in open(p, encoding="utf-8") if x.strip()] if p.exists() else []


def ghi(p, rows):
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--ra_soat", action="store_true")
    g.add_argument("--truoc", help="YYYY-MM-DD")
    g.add_argument("--het_han", action="store_true")
    a = ap.parse_args()
    if a.ra_soat:
        n = 0
        for ten in FILES:
            for r in doc(LOG_DIR / ten):
                for k in ("cau_hoi", "cau_tra_loi", "ghi_chu"):
                    v = r.get(k) or ""
                    m = [x.group(0) for x in NGHI.finditer(v)]
                    if m and k != "cau_tra_loi":
                        n += 1
                        print(f"{ten} id={r.get('id')} [{k}] nghi: {m} | {v[:150]}")
        print(f"{n} dong can xem bang mat (cau tra loi khong quet: chua nhieu so tien / so hieu van ban).")
    elif a.truoc:
        for ten in FILES:
            p = LOG_DIR / ten
            rows = doc(p)
            giu = [r for r in rows if r.get("thoi_gian", "")[:10] >= a.truoc]
            ghi(p, giu) if p.exists() else None
            print(f"{ten}: xoa {len(rows) - len(giu)}, giu {len(giu)}")
    else:
        if date.today().isoformat() <= HAN_XOA_LOG:
            print(f"Chua toi han xoa ({HAN_XOA_LOG}). Khong xoa gi.")
            return
        for ten in FILES:
            p = LOG_DIR / ten
            if p.exists():
                p.unlink()
                print("Da xoa", p)


if __name__ == "__main__":
    main()
