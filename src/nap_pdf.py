# -*- coding: utf-8 -*-
"""
nap_pdf.py - Dua PDF ban goc (nhom tai, ten file = ma van ban thuvienphapluat, vd 625628.pdf) vao data/raw/<doc_id>.pdf
va kiem ma bam voi docs/nguon_pdf.json. PDF nang (~170 MB) nen KHONG nam trong goi zip; chay lenh nay sau khi giai nen.
  python src/nap_pdf.py <thu_muc_chua_pdf>
"""
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NGUON = json.loads((ROOT / "docs" / "nguon_pdf.json").read_text(encoding="utf-8"))

if __name__ == "__main__":
    src = Path(sys.argv[1])
    loi = 0
    for d, n in NGUON.items():
        f = src / f"{n['ma_tvpl']}.pdf"
        if not f.exists():
            print(f"[THIEU] {f.name} ({d})")
            loi += 1
            continue
        h = hashlib.sha256(f.read_bytes()).hexdigest()
        if h != n["sha256"]:
            print(f"[KHAC MA BAM] {f.name} ({d}) - khong phai file da doi chieu")
            loi += 1
            continue
        shutil.copyfile(f, ROOT / "data" / "raw" / f"{d}.pdf")
        print(f"[OK] {f.name} -> data/raw/{d}.pdf")
    sys.exit(1 if loi else 0)
