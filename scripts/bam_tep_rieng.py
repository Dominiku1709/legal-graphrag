# -*- coding: utf-8 -*-
"""bam_tep_rieng.py - Ghi ma bam SHA-256 cua cac file KHONG dua len GitHub (tap test, ket qua tung cau tren test,
phieu cham, file loi Ch.22) vao docs/ch21/ma_bam_tep_rieng.txt de commit/push. Repo cong khai chi chua MA BAM; ban goc
luu rieng (o dia + ban sao luu rieng tu cua nhom). Ai cung kiem duoc ve sau: file goc phai cho dung ma bam.
  python scripts/bam_tep_rieng.py --ghi     # sau khi co file moi (G3, G4, G5); them dong, khong xoa dong cu
  python scripts/bam_tep_rieng.py --kiem    # kiem moi file da ghi con dung ma bam
"""
import argparse
import hashlib
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "ch21" / "ma_bam_tep_rieng.txt"
MAU = ["data/qa/qa_test.jsonl", "data/runs/*_test.*", "data/runs/TEST_DA_CHAY_*", "docs/ch21/phieu_cham*",
       "docs/ch22/*_test.csv", "docs/ch22/vi_du_test.md",
       "data/qa_bo_sung/qa_moi.jsonl", "data/qa_bo_sung/QA_bo_moi*.xlsx", "data/runs/*_bo_sung.*", "data/runs/BO_SUNG_DA_CHAY_*",
       "data/qa/phieu_duyet_test*.xlsx", "data/qa/qa_test_duyet*.jsonl", "data/qa/qa_test_goc*.jsonl",
       "data/qa_tu_nhien/*", "data/runs/*_tu_nhien*"]                       # P+ (docs/p_plus/ke_hoach.md muc 9)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def doc():
    d = {}
    if OUT.exists():
        for x in OUT.read_text(encoding="utf-8").splitlines():
            if x and not x.startswith("#"):
                h, ten = x.split("  ", 1)[0], x.split("  ", 1)[1].split("  #")[0]
                d.setdefault(ten, []).append(h)
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ghi", action="store_true")
    ap.add_argument("--kiem", action="store_true")
    a = ap.parse_args()
    cu = doc()
    files = sorted({p for m in MAU for p in ROOT.glob(m) if p.is_file()})
    if a.ghi:
        moi = []
        for p in files:
            ten = p.relative_to(ROOT).as_posix()
            h = sha256(p)
            if h not in cu.get(ten, []):
                moi.append(f"{h}  {ten}  # {time.strftime('%Y-%m-%d %H:%M')}")
        if not OUT.exists():
            OUT.write_text("# SHA-256 cua file khong dua len GitHub (scripts/bam_tep_rieng.py). Mot file co the co nhieu dong"
                           " neu duoc cap nhat (vi du phieu cham sau khi cham); dong moi nhat la ban hien tai.\n", encoding="utf-8")
        with open(OUT, "a", encoding="utf-8") as f:
            f.writelines(x + "\n" for x in moi)
        print(f"Them {len(moi)} dong -> {OUT.relative_to(ROOT)}")
        for x in moi:
            print(" ", x)
    if a.kiem:
        sai = 0
        for ten, hs in cu.items():
            p = ROOT / ten
            ok = p.exists() and sha256(p) == hs[-1]
            sai += not ok
            print(("OK   " if ok else "SAI  ") + ten + ("" if p.exists() else " (khong co file)"))
        sys.exit(1 if sai else 0)


if __name__ == "__main__":
    main()
