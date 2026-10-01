# -*- coding: utf-8 -*-
"""
checksum.py - Tinh SHA-256 cho moi file trong data/raw va ghi ra data/raw/SHA256SUMS.
Chay lai bat ky luc nao de phat hien file goc bi sua/thay.
  python src/checksum.py            # tao / cap nhat
  python src/checksum.py --verify   # kiem tra
"""
import hashlib
import sys
from pathlib import Path

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
SUMS = RAW / "SHA256SUMS"


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def files():
    return sorted(p for p in RAW.iterdir() if p.is_file() and p.name not in ("SHA256SUMS", ".gitkeep"))


if __name__ == "__main__":
    if "--verify" in sys.argv:
        old = dict(line.split("  ", 1)[::-1] for line in SUMS.read_text().splitlines() if line.strip())
        bad = 0
        for p in files():
            h = sha256(p)
            status = "OK" if old.get(p.name) == h else ("MOI" if p.name not in old else "BI THAY DOI")
            bad += status == "BI THAY DOI"
            print(f"{status:12s} {p.name}")
        sys.exit(1 if bad else 0)
    lines = [f"{sha256(p)}  {p.name}" for p in files()]
    SUMS.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
