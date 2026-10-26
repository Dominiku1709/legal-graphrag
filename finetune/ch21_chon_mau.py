# -*- coding: utf-8 -*-
"""ch21_chon_mau.py - Chuong 21 (muc 21.3.2): chon NGAU NHIEN ~100 cau test cho danh gia bang nguoi, PHAN TANG theo loai
cau hoi (type). Chi doc CAU HOI (qid, type) - khong doc ket qua. Chay TRUOC khi chay he thong tren test va commit ket qua,
de mau khong phu thuoc ket qua. Ti le moi loai = ti le trong tap; lam tron bang phuong phap so du lon nhat; seed co dinh.
  python finetune/ch21_chon_mau.py --n 100 [--seed 2026] -> docs/ch21/mau_cham_nguoi.txt (moi dong 1 qid)"""
import argparse
import json
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def chon(qa, n, seed):
    nhom = defaultdict(list)
    for q in qa:
        nhom[q["type"]].append(q["qid"])
    n = min(n, len(qa))
    quota = {t: n * len(v) / len(qa) for t, v in nhom.items()}
    so = {t: int(x) for t, x in quota.items()}
    for t in sorted(quota, key=lambda t: (-(quota[t] - so[t]), t))[: n - sum(so.values())]:
        so[t] += 1
    rnd = random.Random(seed)
    out = []
    for t in sorted(nhom):
        out += rnd.sample(sorted(nhom[t]), so[t])
    return sorted(out), so


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--qa", default=str(ROOT / "data" / "qa" / "qa_test.jsonl"))
    ap.add_argument("--ra", default=str(ROOT / "docs" / "ch21" / "mau_cham_nguoi.txt"))
    a = ap.parse_args()
    qa = [json.loads(x) for x in open(a.qa, encoding="utf-8") if x.strip()]
    mau, so = chon(qa, a.n, a.seed)
    Path(a.ra).parent.mkdir(parents=True, exist_ok=True)
    Path(a.ra).write_text("\n".join(mau) + "\n", encoding="utf-8")
    print(f"{len(mau)} cau, seed {a.seed}, theo loai: {dict(sorted(so.items()))} -> {a.ra}")


if __name__ == "__main__":
    main()
