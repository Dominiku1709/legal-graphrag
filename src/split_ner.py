# -*- coding: utf-8 -*-
"""split_ner.py - Chia du lieu NER theo DIEU (khong chia ngau nhien theo don vi) de tranh ro ri (Chuong 11).
Chay: python src/split_ner.py data/ner/silver_bio.jsonl --dev 0.15 --test 0.15 --seed 42"""
import argparse
import json
import random
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("--dev", type=float, default=0.15)
ap.add_argument("--test", type=float, default=0.15)
ap.add_argument("--seed", type=int, default=42)
a = ap.parse_args()
rows = [json.loads(x) for x in open(a.src, encoding="utf-8")]
dieu = sorted({".".join(r["id"].split(".")[:2]) for r in rows})
random.Random(a.seed).shuffle(dieu)
n_dev, n_test = round(len(dieu) * a.dev), round(len(dieu) * a.test)
part = {d: "dev" for d in dieu[:n_dev]} | {d: "test" for d in dieu[n_dev:n_dev + n_test]}
out = {k: open(Path(a.src).with_name(f"{k}_bio.jsonl"), "w", encoding="utf-8") for k in ("train", "dev", "test")}
cnt = {k: 0 for k in out}
for r in rows:
    k = part.get(".".join(r["id"].split(".")[:2]), "train")
    out[k].write(json.dumps(r, ensure_ascii=False) + "\n")
    cnt[k] += 1
print({k: f"{cnt[k]} don vi" for k in cnt}, "| so Dieu:", len(dieu))
