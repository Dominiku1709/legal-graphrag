# -*- coding: utf-8 -*-
"""
kiem_tra_thu_bac.py - Kiem tra thu bac trong corpus_cay.json theo Luat 64/2025:
    Phan > Chuong > Muc > Tieu muc > Dieu > Khoan > Diem
  (1) con luon o cap THAP HON cha (duoc bo qua cap khong co, vd Chuong -> Dieu khi khong co Muc);
  (2) cac con cung cha xep dung thu tu so (Dieu 1, 2, 3...; diem a, b, c, d, dd, e...).
In ra, moi van ban, chuoi cap thuc te xuat hien. Chay: python src/kiem_tra_thu_bac.py
"""
import json
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
LEVELS = ("phan", "chuong", "muc", "tieu_muc", "dieu", "khoan", "diem")
TEN = {"phan": "Phần", "chuong": "Chương", "muc": "Mục", "tieu_muc": "Tiểu mục", "dieu": "Điều",
       "khoan": "Khoản", "diem": "Điểm"}
VN = list("abcd") + ["đ"] + list("eghiklmnopqrstuvxy")
LA_MA = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}


def key(level, so):
    if level == "diem":
        return VN.index(so)
    if level == "chuong":
        v = [LA_MA[c] for c in so]
        return sum(-a if a < b else a for a, b in zip(v, v[1:] + [0]))
    return int("".join(ch for ch in so if ch.isdigit()))


def main():
    tree = json.loads((Path(__file__).resolve().parents[1] / "data" / "xem_cay" / "corpus_cay.json").read_text("utf-8"))
    loi, tong = [], 0
    for doc in tree:
        seen = set()

        def walk(n, level, depth):
            nonlocal tong
            tong += 1
            seen.add(level)
            for lv in LEVELS:
                ks = n.get(lv)
                if isinstance(ks, list):
                    if LEVELS.index(lv) <= LEVELS.index(level):
                        loi.append(f"{n['id']}: con '{lv}' khong thap hon cha '{level}'")
                    so = [key(lv, k["so"]) for k in ks]
                    if so != sorted(so):
                        loi.append(f"{n['id']}: {TEN[lv]} khong theo thu tu {[k['so'] for k in ks]}")
                    for k in ks:
                        walk(k, lv, depth + 1)
        for lv in LEVELS:
            for top in doc.get(lv, []) if isinstance(doc.get(lv), list) else []:
                walk(top, lv, 0)
        chuoi = " > ".join(TEN[lv] for lv in LEVELS if lv in seen)
        print(f"{doc['doc_id']:12s} {chuoi}")
    print(f"\nDa kiem {tong} don vi trong {len(tree)} van ban. So loi thu bac: {len(loi)}")
    for e in loi[:20]:
        print(" -", e)
    return not loi


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
