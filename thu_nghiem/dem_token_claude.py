# -*- coding: utf-8 -*-
"""
dem_token_claude.py - Dem SO TOKEN THAT cua Claude cho cac prompt trong thu_nghiem/ket_qua/prompts_mau.jsonl
bang API count_tokens (mien phi, co gioi han toc do). Claude khong cong bo bo tach tu nen day la cach do chinh xac duy nhat.

Chay:  export ANTHROPIC_API_KEY=...        (KHONG ghi khoa vao ma nguon / notebook chia se)
       python thu_nghiem/dem_token_claude.py [--model claude-sonnet-5] [--gioi-han 0]
-> thu_nghiem/ket_qua/token_claude.csv (qid, cau_hinh, in_tok) + in bang TB theo cau hinh de thay cot cl100k tam tinh.
"""
import argparse
import csv
import json
import statistics as st
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from llm_backends import count_claude  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--model", default="claude-sonnet-5")
ap.add_argument("--gioi-han", type=int, default=0, help="chi dem N prompt dau (0 = tat ca)")
ap.add_argument("--nghi", type=float, default=0.3, help="giay nghi giua 2 lan goi (tranh vuot gioi han toc do)")
a = ap.parse_args()

src = ROOT / "thu_nghiem" / "ket_qua" / "prompts_mau.jsonl"
prompts = [json.loads(x) for x in src.read_text(encoding="utf-8").splitlines()]
if a.gioi_han:
    prompts = prompts[: a.gioi_han]
rows = []
for i, p in enumerate(prompts, 1):
    n = count_claude(a.model, p["system"], p["user"])
    rows.append({"qid": p["qid"], "cau_hinh": p["cau_hinh"], "model": a.model, "in_tok": n})
    print(f"\r{i}/{len(prompts)}", end="", flush=True)
    time.sleep(a.nghi)
print()
out = ROOT / "thu_nghiem" / "ket_qua" / "token_claude.csv"
with open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
for cfg in sorted({r["cau_hinh"] for r in rows}):
    xs = [r["in_tok"] for r in rows if r["cau_hinh"] == cfg]
    print(f"{cfg:10s} TB {st.mean(xs):7.0f}  max {max(xs):6d}  (n={len(xs)})")
print("->", out)
