# -*- coding: utf-8 -*-
"""ma_bam_chot.py - Chuong 21 (muc 21.1): ghi / kiem ma bam SHA-256 cua MOI thu quyet dinh ket qua truoc khi chay test.
  python scripts/ma_bam_chot.py --ghi    # sau khi nhom chot (ngu canh v1/v2, ke hoach) -> docs/ch21/ma_bam_chot.txt
  python scripts/ma_bam_chot.py --kiem   # ch21_chay.py --tap test tu goi; khac 1 file -> dung (ma thoat 1)
Mo hinh PhoBERT (finetune/models/F1-D2-s42) va chi muc FAISS nam ngoai Git nhung VAN duoc bam: day la cach phan biet
ban V2 (10/10, chinh thuc) voi ban V2_5 trung ten."""
import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT / "docs" / "ch21" / "ma_bam_chot.txt"
DANH_SACH = [
    # code quyet dinh cau tra loi
    "src/pipeline.py", "src/answer_gen.py", "src/citation_check.py", "src/llm_backends.py", "src/retrievers.py",
    "src/graph_retrieval.py", "src/graph_api.py", "src/query_preprocess.py", "src/text_norm.py", "src/passages.py",
    "src/evaluate_retrieval.py", "src/build_index.py", "finetune/ch21_chay.py", "finetune/ch21_thong_ke.py",
    "finetune/ch18_graphrag_dev.py",
    # du lieu va cau hinh da chon tren dev
    "data/corpus/documents.json", "data/corpus/units.jsonl", "data/graph/nodes.csv", "data/graph/edges.csv",
    "finetune/ket_qua/bm25_tham_so.json", "finetune/ket_qua/ch16/chon_rrf.json",
    "data/index/F1-D2-s42/faiss.index", "data/index/F1-D2-s42/meta.json",
    "finetune/models/F1-D2-s42/model.safetensors", "finetune/models/F1-D2-s42/config.json",
    "finetune/models/F1-D2-s42/train_log.json",
    # bo cau hoi
    "data/qa/qa_dev.jsonl", "data/qa/qa_test.jsonl",
]
# Bam them NEU co luc --ghi: bo danh gia bo sung (88 cau AI luat VN, da duyet). ch21_chay --tap bo_sung doi file nay co trong ma bam.
TUY_CHON = ["data/qa_bo_sung/qa_moi.jsonl"]


def bam(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for k in iter(lambda: f.read(1 << 20), b""):
            h.update(k)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--ghi", action="store_true")
    g.add_argument("--kiem", action="store_true")
    a = ap.parse_args()
    if a.ghi:
        thieu = [f for f in DANH_SACH if not (ROOT / f).exists()]
        if thieu:
            sys.exit("Thieu file, chua ghi duoc: " + ", ".join(thieu))
        FILE.parent.mkdir(parents=True, exist_ok=True)
        ds = DANH_SACH + [f for f in TUY_CHON if (ROOT / f).exists()]
        FILE.write_text("".join(f"{bam(ROOT / f)}  {f}\n" for f in ds), encoding="utf-8")
        print(f"Da ghi {len(ds)} ma bam -> {FILE.relative_to(ROOT)}"
              + ("" if len(ds) > len(DANH_SACH) else " (CHUA co bo bo sung data/qa_bo_sung/qa_moi.jsonl)"))
        return
    if not FILE.exists():
        sys.exit("Chua co docs/ch21/ma_bam_chot.txt (chay --ghi sau khi chot)")
    sai = 0
    for dong in FILE.read_text(encoding="utf-8").splitlines():
        h, f = dong.split("  ", 1)
        p = ROOT / f
        ok = p.exists() and bam(p) == h
        sai += not ok
        print(("OK   " if ok else "KHAC ") + f)
    if sai:
        print(f"{sai} file khac ban chot")
        sys.exit(1)
    print("Tat ca khop ban chot")


if __name__ == "__main__":
    main()
