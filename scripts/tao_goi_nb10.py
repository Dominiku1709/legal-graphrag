# -*- coding: utf-8 -*-
"""tao_goi_nb10.py - Dong goi dataset Kaggle cho NB10 (Chuong 21, chay test) tu repo DA CHOT. Kiem dieu kien truoc:
qa_test.jsonl co mat, ke hoach co dong 'DA DUYET:', mau cham nguoi da chon, ma bam khop ban chot.
  python scripts/tao_goi_nb10.py  -> kaggle_nb10.zip (tao dataset Kaggle 'legal-graphrag-nb10' tu file nay)
Mo hinh F1-D2-s42 KHONG dong goi: gan output notebook2 Version 1 lam Input tren Kaggle."""
import subprocess
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GOM = ["src", "data/corpus", "data/graph", "data/qa/qa_dev.jsonl", "data/qa/qa_test.jsonl", "data/index/F1-D2-s42", "docs/ch21", "scripts/ma_bam_chot.py",
       "finetune/ch18_graphrag_dev.py", "finetune/ch19_sinh_dev.py", "finetune/ch20_kiem_tra_ai.py", "finetune/ch21_chay.py",
       "finetune/ch21_thong_ke.py", "finetune/ch21_chon_mau.py", "finetune/ch21_phieu_cham.py",
       "finetune/ket_qua/bm25_tham_so.json", "finetune/ket_qua/ch16", "finetune/ket_qua/ch18",
       "finetune/ket_qua/ch19/sinh_v2_qwen4b.jsonl"]


def main():
    loi = []
    if not (ROOT / "data/qa/qa_test.jsonl").exists():
        loi.append("thieu data/qa/qa_test.jsonl")
    kh = ROOT / "docs/ch21/ke_hoach.md"
    if not any(d.startswith("DA DUYET:") for d in kh.read_text(encoding="utf-8").splitlines()):
        loi.append("ke_hoach.md chua co dong 'DA DUYET:'")
    if not (ROOT / "docs/ch21/mau_cham_nguoi.txt").exists():
        loi.append("chua chon mau cham nguoi (finetune/ch21_chon_mau.py)")
    if subprocess.run([sys.executable, str(ROOT / "scripts/ma_bam_chot.py"), "--kiem"], capture_output=True).returncode:
        loi.append("ma bam khac ban chot / chua ghi (scripts/ma_bam_chot.py)")
    bs = ROOT / "data/qa_bo_sung/qa_moi.jsonl"                 # bo danh gia bo sung (tuy chon, ke hoach muc 'Danh gia bo sung')
    if bs.exists():
        chot = (ROOT / "docs/ch21/ma_bam_chot.txt")
        if not chot.exists() or "data/qa_bo_sung/qa_moi.jsonl" not in chot.read_text(encoding="utf-8"):
            loi.append("co data/qa_bo_sung/qa_moi.jsonl nhung chua nam trong ma bam chot (ma_bam_chot.py --ghi)")
        GOM.append("data/qa_bo_sung/qa_moi.jsonl")
    if loi:
        sys.exit("CHUA DONG GOI DUOC:\n- " + "\n- ".join(loi))
    out = ROOT / "kaggle_nb10.zip"
    commit = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("legal-graphrag/BAN_NB10.txt", f"NB10 (Ch.21 test) - dong goi {time.strftime('%Y-%m-%d %H:%M')} - commit {commit}\n")
        for g in GOM:
            p = ROOT / g
            for f in ([p] if p.is_file() else sorted(x for x in p.rglob("*") if x.is_file() and "__pycache__" not in x.parts)):
                z.write(f, "legal-graphrag/" + str(f.relative_to(ROOT)))
    print(f"-> {out} (commit {commit[:10]})")


if __name__ == "__main__":
    main()
