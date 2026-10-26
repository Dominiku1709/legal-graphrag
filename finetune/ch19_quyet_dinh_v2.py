# -*- coding: utf-8 -*-
"""ch19_quyet_dinh_v2.py - Quy tac quyet dinh ngu canh v1/v2 (docs/ch19/bien_ban_ngu_canh_v2.md, muc 4), sau NB9c.

  python finetune/ch19_quyet_dinh_v2.py kiem     # tieu chi 1-3 (tu dong) + tao phieu doc cho tieu chi 4
  python finetune/ch19_quyet_dinh_v2.py dem docs/ch19/phieu_doc_v2_<nguoi>.xlsx [phieu_nguoi_2.xlsx]   # tieu chi 4

Dau vao (giai nen ket_qua_nb9c_ngu_canh_v2.zip vao repo): finetune/ket_qua/ch19/
  danh_gia_v2_qwen4b.json (v1, NB9 20/10)   danh_gia_v2nc_qwen4b.json (v2, NB9c)
  sinh_v2_qwen4b.jsonl                      sinh_v2nc_qwen4b.jsonl
Tieu chi (DAT CA BON -> dung ngu canh v2):
  1. loi E1-E8 o cau tra loi cuoi = 0/50      2. tu choi nham <= 3/48
  3. do chinh xac trich dan sau kiem tra >= 0,49
  4. nguoi doc: trong cac cau co cau tra loi cuoi KHAC nhau, so cau "sai / mat nghia" cua v2 KHONG nhieu hon v1.
     Phieu doc AN phien ban (A/B tron theo seed 2026), khoa luu rieng docs/ch19/phieu_doc_v2_khoa.json.
Script KHONG tu quyet: in ket qua tung tieu chi; nhom ghi quyet dinh vao bien ban.
"""
import argparse
import json
import random
import sys
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
K = ROOT / "finetune" / "ket_qua" / "ch19"
OUT = ROOT / "docs" / "ch19"
V1, V2 = "v2_qwen4b", "v2nc_qwen4b"


def doc(ten):
    return {json.loads(x)["qid"]: json.loads(x) for x in open(K / f"sinh_{ten}.jsonl", encoding="utf-8") if x.strip()}


def kiem():
    d1 = json.loads((K / f"danh_gia_{V1}.json").read_text(encoding="utf-8"))
    d2 = json.loads((K / f"danh_gia_{V2}.json").read_text(encoding="utf-8"))
    tc = [("1. Loi E1-E8 cau cuoi = 0", d2["sau"]["co_loi_bat_ky"], d1["sau"]["co_loi_bat_ky"], d2["sau"]["co_loi_bat_ky"] == 0),
          (f"2. Tu choi nham <= 3/{d2['tu_choi']['so_trong_pham_vi']}", d2["tu_choi"]["nham_trong_pham_vi"],
           d1["tu_choi"]["nham_trong_pham_vi"], d2["tu_choi"]["nham_trong_pham_vi"] <= 3),
          ("3. Do chinh xac trich dan sau >= 0,49", round(d2["trich_dan_sau"]["P"], 4), round(d1["trich_dan_sau"]["P"], 4),
           d2["trich_dan_sau"]["P"] >= 0.49)]
    print(f"{'Tieu chi':42s} {'v2 (NB9c)':>10s} {'v1 (NB9)':>10s}  Dat?")
    for t, a, b, ok in tc:
        print(f"{t:42s} {a!s:>10s} {b!s:>10s}  {'DAT' if ok else 'KHONG DAT'}")
    r1, r2 = doc(V1), doc(V2)
    khac = [q for q in r1 if q in r2 and r1[q]["final_answer"].strip() != r2[q]["final_answer"].strip()]
    print(f"4. Nguoi doc: {len(khac)}/{len(r1)} cau co cau tra loi cuoi khac nhau -> phieu doc")
    tao_phieu(khac, r1, r2)
    (OUT / "quyet_dinh_v2_tu_dong.json").write_text(json.dumps(
        {"tieu_chi": [{"ten": t, "v2": a, "v1": b, "dat": ok} for t, a, b, ok in tc], "so_cau_khac": len(khac),
         "cau_khac": khac}, ensure_ascii=False, indent=1), encoding="utf-8")


def tao_phieu(khac, r1, r2, seed=2026):
    from chatbot import can_cu_day_du
    rnd = random.Random(seed)
    qa = {json.loads(x)["qid"]: json.loads(x) for x in open(ROOT / "data/qa/qa_dev.jsonl", encoding="utf-8") if x.strip()}
    wb = Workbook()
    ws = wb.active
    ws.title = "Doc"
    ws.append(["ma", "cau_hoi", "tra_loi_A", "tra_loi_B", "A_sai_mat_nghia (0/1)", "B_sai_mat_nghia (0/1)", "ghi_chu"])
    khoa, ids = {}, set()
    for i, q in enumerate(khac, 1):
        a, b = (r1[q], r2[q]) if rnd.random() < 0.5 else (r2[q], r1[q])
        khoa[f"D{i:02d}"] = {"qid": q, "A": "v1" if a is r1[q] else "v2", "B": "v1" if b is r1[q] else "v2"}
        ws.append([f"D{i:02d}", qa[q]["question"], a["final_answer"], b["final_answer"], None, None, None])
        ids |= set(a["check"]["trich_dan"]) | set(b["check"]["trich_dan"])
    dv = DataValidation(type="list", formula1='"0,1"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"E2:F{len(khac) + 1}")
    cc = wb.create_sheet("Can_cu")
    cc.append(["ma", "dieu", "cau_dan_khoan_cha", "noi_dung", "cac_muc_con"])
    for u in sorted(ids):
        d = can_cu_day_du(u)
        cc.append([u, d["dieu"], " | ".join(d["cau_dan"]), d["noi_dung"], "\n".join(d["muc_con"])])
    hd = wb.create_sheet("Huong_dan")
    hd.append(["1 = câu trả lời có ý sai so với căn cứ, áp dụng nhầm Điều, hoặc mất nghĩa (thiếu câu dẫn / điều kiện / con số "
               "làm hiểu sai); 0 = không. Đọc độc lập, không đoán A/B là bản nào."])
    for w in (ws, cc):
        for row in w.iter_rows():
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
                c.font = Font(name="Arial", size=10, bold=c.row == 1)
    for col, wd in zip("ABCDEFG", [6, 40, 70, 70, 12, 12, 30]):
        ws.column_dimensions[col].width = wd
    OUT.mkdir(parents=True, exist_ok=True)
    wb.save(OUT / "phieu_doc_v2.xlsx")
    (OUT / "phieu_doc_v2_khoa.json").write_text(json.dumps(khoa, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"-> docs/ch19/phieu_doc_v2.xlsx ({len(khac)} cau; moi nguoi doc 1 ban) + phieu_doc_v2_khoa.json (KHONG dua nguoi doc)")


def dem(files):
    khoa = json.loads((OUT / "phieu_doc_v2_khoa.json").read_text(encoding="utf-8"))
    for f in files:
        ws = load_workbook(f, data_only=True)["Doc"]
        n = {"v1": 0, "v2": 0}
        thieu = []
        for r in list(ws.iter_rows(values_only=True))[1:]:
            if not r[0]:
                continue
            if r[4] is None or r[5] is None:
                thieu.append(r[0])
                continue
            n[khoa[r[0]]["A"]] += int(r[4])
            n[khoa[r[0]]["B"]] += int(r[5])
        kl = "CHUA DU DIEM - chua ket luan" if thieu else ("DAT" if n["v2"] <= n["v1"] else "KHONG DAT")
        print(f"{Path(f).name}: sai/mat nghia v1 = {n['v1']}, v2 = {n['v2']} -> tieu chi 4 {kl}"
              + (f" | THIEU DIEM: {', '.join(thieu)}" if thieu else ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lenh", choices=("kiem", "dem"))
    ap.add_argument("phieu", nargs="*")
    a = ap.parse_args()
    kiem() if a.lenh == "kiem" else dem(a.phieu)


if __name__ == "__main__":
    main()
