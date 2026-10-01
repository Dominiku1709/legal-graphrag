# -*- coding: utf-8 -*-
"""
clean_pairs.py - Lam sach va chia du lieu huan luyen retriever (Chuong 14).
  1. Bo trung lap (cau hoi da chuan hoa + dap an)
  2. Chong ro ri: bo cap co dap an thuoc mot Dieu trong data/qa/test_dieu.txt (Chuong 8, muc 8.13)
  3. Bo cau hoi qua ngan (< 4 tu) hoac chua ma dieu khoan ("Điều 23", "khoản 2")
  4. Chia train/dev THEO DIEU
Chay: python src/clean_pairs.py data/train/pairs_mau.jsonl [data/train/pairs_llm.jsonl ...] --dev 0.15
"""
import argparse
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from text_norm import normalize_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def dieu_of(uid):
    return ".".join(uid.split(".")[:2])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--dev", type=float, default=0.15)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--test_dieu", default=str(ROOT / "data" / "qa" / "test_dieu.txt"))
    a = ap.parse_args()
    test_dieu = set(Path(a.test_dieu).read_text(encoding="utf-8").split())
    pairs = [json.loads(x) for f in a.files for x in open(f, encoding="utf-8") if x.strip()]
    drop, seen, kept = Counter(), set(), []
    for p in pairs:
        key = (normalize_text(p["query"], lower=True), p["pos"])
        if key in seen:
            drop["trung_lap"] += 1
            continue
        seen.add(key)
        if dieu_of(p["pos"]) in test_dieu:
            drop["ro_ri_test"] += 1
            continue
        if len(p["query"].split()) < 4 or re.search(r"\b(Điều|khoản)\s+\d", p["query"]):
            drop["cau_hoi_khong_hop_le"] += 1
            continue
        kept.append(p)
    dieus = sorted({dieu_of(p["pos"]) for p in kept})
    random.Random(a.seed).shuffle(dieus)
    dev_d = set(dieus[:round(len(dieus) * a.dev)])
    out = {"train": [], "dev": []}
    for p in kept:
        out["dev" if dieu_of(p["pos"]) in dev_d else "train"].append(p)
    for k, rows in out.items():
        (ROOT / "data" / "train" / f"{k}_pairs.jsonl").write_text(
            "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    print(f"Dau vao {len(pairs)} | bo: {dict(drop)} | giu {len(kept)}")
    print(f"train {len(out['train'])} cap ({len(dieus) - len(dev_d)} Dieu) | dev {len(out['dev'])} cap ({len(dev_d)} Dieu)")


if __name__ == "__main__":
    main()
