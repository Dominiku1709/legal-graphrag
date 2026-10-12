# -*- coding: utf-8 -*-
"""
dong_goi_kaggle.py - Dong goi nhung file can de chay fine-tune tren Kaggle thanh MOT file zip (vai MB).
Upload zip nay len Kaggle thanh mot Dataset (Kaggle tu giai nen), roi mo notebook finetune/kaggle_finetune.ipynb.
Chay: python finetune/dong_goi_kaggle.py  -> finetune/kaggle_finetune_bundle.zip
"""
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = (["data/corpus/units.jsonl", "data/corpus/documents.json",
          "data/qa/qa_dev.jsonl", "data/qa/qa_test.jsonl", "data/qa/qa_bo_227.jsonl",
          "experiments/experiments.csv", "finetune/chia_dev_test.json"]
         + [f"src/{p.name}" for p in (ROOT / "src").glob("*.py")]
         + [f"finetune/{p.name}" for p in (ROOT / "finetune").glob("*.py")])
TUY_CHON = ["finetune/du_lieu_train/cau_hoi_sinh.jsonl", "finetune/du_lieu_train/train_pairs.jsonl"]


def main():
    z = ROOT / "finetune" / "kaggle_finetune_bundle.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in FILES + [t for t in TUY_CHON if (ROOT / t).exists()]:
            zf.write(ROOT / f, f"legal-graphrag/{f}")
        zf.writestr("legal-graphrag/data/runs/.giu", "")
    print(f"{z} ({z.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
