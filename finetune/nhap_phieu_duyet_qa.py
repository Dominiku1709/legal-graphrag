# -*- coding: utf-8 -*-
"""
nhap_phieu_duyet_qa.py - Nhap phieu duyet (finetune/phieu_duyet_207_cau.xlsx) DA DO NGUOI DIEN vao 3 file goc.
Chi dong co nguoi_duyet va ket_luan moi duoc nhap. ket_luan:
  dat -> nguoi_duyet = ten, trang_thai = da_duyet
  sua -> nhu dat + thay cau_hoi / tra_loi / can_cu_chinh bang cot _sua (o nao trong thi giu nguyen)
  bo  -> trang_thai = bo (gop_va_chia_bo_qa.py se loai cau nay)
Tu choi: nguoi_duyet trong, hoac la AI / Claude (nguoi duyet phai la nguoi trong nhom).
Chay: python finetune/nhap_phieu_duyet_qa.py [duong_dan_phieu.xlsx]   roi: python finetune/gop_va_chia_bo_qa.py
"""
import json
import shutil
import sys
from datetime import date
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
GOC = ROOT / "finetune" / "du_lieu_goc"
FILES = ["qa_bo_sung_AI.xlsx", "qa_batch2_AI.xlsx", "qa_batch3_AI.xlsx"]
KHONG_PHAI_NGUOI = {"ai", "ai_ho_tro", "claude", "llm", "gpt", "gemini", "chatgpt"}


def main():
    phieu = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "finetune" / "phieu_duyet_207_cau.xlsx"
    ws = load_workbook(phieu, data_only=True)["Phieu"]
    head = [c.value for c in ws[1]]
    rows = [dict(zip(head, r)) for r in ws.iter_rows(min_row=2, values_only=True) if r[1]]
    units = {json.loads(x)["id"] for x in open(ROOT / "data" / "corpus" / "units.jsonl", encoding="utf-8")}
    duyet, loi = {}, []
    for r in rows:
        ten, kl = str(r["nguoi_duyet"] or "").strip(), str(r["ket_luan"] or "").strip().lower()
        if not ten and not kl:
            continue
        if not ten or ten.lower() in KHONG_PHAI_NGUOI or kl not in ("dat", "sua", "bo"):
            loi.append(f"{r['qid']}: nguoi_duyet='{ten}', ket_luan='{kl}' khong hop le")
            continue
        for u in [x.strip() for x in str(r["can_cu_sua"] or "").split(";") if x.strip()]:
            if u not in units:
                loi.append(f"{r['qid']}: ma '{u}' trong can_cu_sua khong co trong corpus")
        duyet[r["qid"]] = r
    if loi:
        print("\n".join(loi))
        raise SystemExit("Sua phieu roi chay lai. Chua ghi gi.")
    n = 0
    for f in FILES:
        p = GOC / f
        shutil.copy(p, p.with_suffix(f".truoc_duyet_{date.today():%Y%m%d}.xlsx"))
        wb = load_workbook(p)
        ws2 = wb["QA"]
        h = [c.value for c in ws2[1]]
        col = {k: h.index(k) + 1 for k in h}
        for row in ws2.iter_rows(min_row=2):
            q = row[0].value
            if q not in duyet:
                continue
            r = duyet[q]
            ws2.cell(row[0].row, col["nguoi_duyet"]).value = str(r["nguoi_duyet"]).strip()
            ws2.cell(row[0].row, col["trang_thai"]).value = "bo" if r["ket_luan"] == "bo" else "da_duyet"
            if r["ket_luan"] == "sua":
                for src, dst in (("cau_hoi_sua", "cau_hoi"), ("dap_an_sua", "tra_loi"), ("can_cu_sua", "can_cu_chinh")):
                    if str(r[src] or "").strip():
                        ws2.cell(row[0].row, col[dst]).value = str(r[src]).strip()
            gc = str(r["ghi_chu_duyet"] or "").strip()
            if gc:
                cu = ws2.cell(row[0].row, col["ghi_chu"]).value
                ws2.cell(row[0].row, col["ghi_chu"]).value = (f"{cu} | " if cu else "") + f"Duyệt: {gc}"
            n += 1
        wb.save(p)
    print(f"Da nhap {n} cau (ban sao truoc khi nhap: *.truoc_duyet_*.xlsx). Chay tiep: python finetune/gop_va_chia_bo_qa.py")


if __name__ == "__main__":
    main()
