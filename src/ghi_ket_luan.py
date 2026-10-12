# -*- coding: utf-8 -*-
"""
ghi_ket_luan.py - Ghi ket luan SOAT ANH cho mot anh luoi (docs/ch06/anh_soat/<doc>_<k>.png) vao
docs/ch06/ket_luan_soat.csv.
  python src/ghi_ket_luan.py <doc_id> <k> <nguoi_soat> [stt=ket_luan:ghi_chu ...]
Moi o trong anh khong duoc liet ke -> 'ocr_sai' (chu in tren anh giong ban text). O duoc liet ke -> ket luan rieng
(text_sai | trinh_bay | khong_ro | ocr_sai) kem ghi chu; 'bo_qua' = chua ket luan, soat rieng sau.
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KL = ROOT / "docs" / "ch06" / "ket_luan_soat.csv"
ANH = ROOT / "docs" / "ch06" / "anh_soat"


def main(doc_id, k, nguoi, ngoai_le):
    idx = [r for r in csv.DictReader(open(ANH / f"{doc_id}_chi_muc.csv", encoding="utf-8-sig"))
           if r["anh"] == f"{doc_id}_{int(k):02d}.png"]
    rieng = {}
    for x in ngoai_le:
        stt, rest = x.split("=", 1)
        kl, _, note = rest.partition(":")
        rieng[stt] = (kl, note)
    rows = list(csv.DictReader(open(KL, encoding="utf-8-sig"))) if KL.exists() else []
    co = {(r["doc_id"], r["vi_tri"]): r for r in rows}
    for r in idx:
        kl, note = rieng.get(r["stt"], ("ocr_sai", ""))
        if kl == "bo_qua":                       # chua ket luan duoc tu anh luoi -> soat rieng sau
            continue
        cc = (f"Soát ảnh PDF trang {r['trang_pdf']} ({nguoi}): "
              + {"ocr_sai": "chữ in giống bản text", "text_sai": "chữ in KHÁC bản text",
                 "trinh_bay": "không phải nội dung (số trang, dấu, lề)", "khong_ro": "ảnh không đọc rõ"}[kl]
              + (f" – {note}" if note else ""))
        co[(doc_id, r["vi_tri"])] = {"doc_id": doc_id, "vi_tri": r["vi_tri"], "ket_luan": kl, "can_cu": cc}
    with open(KL, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["doc_id", "vi_tri", "ket_luan", "can_cu"])
        w.writeheader()
        w.writerows(co.values())
    print(f"{doc_id} anh {k}: {len(idx)} o; rieng: {rieng or 'khong'}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:])
