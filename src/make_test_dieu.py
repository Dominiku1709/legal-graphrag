# -*- coding: utf-8 -*-
"""make_test_dieu.py - Liet ke moi Dieu co trong can cu cua tap test (Chuong 8, muc 8.13).
Chay: python src/make_test_dieu.py data/qa/qa_mau.jsonl"""
import json
import sys
from pathlib import Path

src = sys.argv[1] if len(sys.argv) > 1 else "data/qa/qa_test.jsonl"
qa = [json.loads(x) for x in open(src, encoding="utf-8") if x.strip()]
dieu = sorted({".".join(u.split(".")[:2]) for q in qa for u in q["gold"] + q["support"]})
out = Path(src).with_name("test_dieu.txt")
out.write_text("\n".join(dieu), encoding="utf-8")
print(f"{len(dieu)} Dieu -> {out}")
