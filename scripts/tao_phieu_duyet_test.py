# -*- coding: utf-8 -*-
"""tao_phieu_duyet_test.py - Tao phieu de NGUOI duyet tap TEST (huong A, 28/10/2026): 157 cau llm_goi_y chua duyet.

Chay tren may nhom (Claude khong doc tap test). KHONG in noi dung cau hoi/dap an ra man hinh - chi in so luong.
  python scripts/tao_phieu_duyet_test.py                      # -> data/qa/phieu_duyet_test.xlsx
  python scripts/tao_phieu_duyet_test.py --qa <file> --out <file>   (dung cho test tu dong)

Phieu co sheet QA dung dinh dang src/validate_qa.py (sau khi duyet: validate_qa ... --out data/qa/qa_test_duyet.jsonl),
them cot duyet: ket_luan_duyet (giu / sua / loai), ly_do_duyet, va ban sao can cu goc (de so sanh). Cau da duyet
(20 cau tu_soan) giu nguyen nguoi_duyet va trang_thai da_duyet, to mau xam, khong can duyet lai.
Quy tac: KHONG sua cau hoi (RQ1 da chay tren cau hoi nay); cau hoi sai/khong ro -> ket_luan_duyet = loai.
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src")]

from openpyxl import Workbook  # noqa: E402
from openpyxl.styles import Alignment, Font, PatternFill  # noqa: E402
from openpyxl.utils import get_column_letter  # noqa: E402
from openpyxl.worksheet.datavalidation import DataValidation  # noqa: E402

COT = ["qid", "cau_hoi", "loai", "do_kho", "so_buoc", "can_do_thi", "can_cu_chinh", "can_cu_bo_tro", "tra_loi",
       "ngay_ap_dung", "nguoi_soan", "nguoi_duyet", "trang_thai", "nguon_cau_hoi",
       "ket_luan_duyet", "ly_do_duyet", "can_cu_chinh_GOC", "can_cu_bo_tro_GOC", "loai_GOC", "so_buoc_GOC", "can_do_thi_GOC"]
RONG = [7, 50, 14, 9, 7, 8, 30, 30, 70, 11, 11, 12, 12, 12, 12, 40, 26, 26, 12, 7, 8]

HUONG_DAN = [
    ["PHIẾU DUYỆT TẬP TEST – 28/10/2026 (hướng A)"], [],
    ["Vì sao", "157/177 câu TEST (nguồn llm_goi_y, AI gợi ý) ở bản 12/10 có trang_thai 'nhap', chưa có người duyệt. Phải được NGƯỜI duyệt trước khi chốt (G3) và chạy Ch.21."],
    ["KHÔNG ĐƯỢC", "Xem kết quả hệ thống trên test: ket_qua_nb3_test.zip, data/runs/*, eval_test_*.json, bảng RQ1 theo từng câu. Duyệt phải độc lập với kết quả, chỉ dựa trên câu hỏi + nguyên văn luật."],
    ["KHÔNG ĐƯỢC", "Sửa chữ trong cột cau_hoi (RQ1 đã chạy trên đúng câu hỏi này). Câu hỏi sai, mơ hồ, nhiều cách hiểu → ket_luan_duyet = loai, ghi lý do."],
    ["KHÔNG ĐƯỢC", "Đưa file này lên GitHub hay gửi ra ngoài nhóm (chứa câu hỏi và đáp án test). Không dán nội dung vào chatbot/AI."],
    [], ["CÁCH DUYỆT MỖI CÂU", ""],
    ["1", "Đọc câu hỏi. Mở sheet Nguyen_van_can_cu (lọc theo qid) đọc nguyên văn căn cứ."],
    ["2", "can_cu_chinh: có đúng là khoản/điểm trả lời trực tiếp câu hỏi không? Có thiếu khoản bắt buộc nào không? Văn bản còn hiệu lực ở ngay_ap_dung không?"],
    ["3", "can_cu_bo_tro: các khoản cần thêm để trả lời đầy đủ (định nghĩa, ngoại lệ, mức phạt…)."],
    ["4", "tra_loi: mọi ý phải có trong nguyên văn; mỗi [mã] phải nằm trong căn cứ chính hoặc bổ trợ; không thêm ý ngoài luật."],
    ["5", "loai, so_buoc (1 = một Điều, 2 = từ hai Điều), can_do_thi (co/khong) đúng chưa. Câu ngoai_pham_vi: kiểm tra đúng là corpus không có căn cứ."],
    ["6", "Ghi ket_luan_duyet: giu (đúng hết) / sua (đã sửa căn cứ, đáp án, loại… – ghi rõ sửa gì ở ly_do_duyet) / loai (bỏ câu khỏi test). Ghi tên vào nguoi_duyet (KHÁC nguoi_soan), trang_thai = da_duyet. Câu 'loai' thì trang_thai = loai."],
    [], ["SAU KHI DUYỆT", ""],
    ["a", "Lưu file. Claude Code chạy: python src/validate_qa.py data/qa/phieu_duyet_test.xlsx --out data/qa/qa_test_duyet.jsonl --cho_phep_llm \"tap test 12/10, AI goi y, nguoi duyet 28/10\""],
    ["b", "python scripts/so_sanh_duyet_test.py → chỉ báo SỐ câu giữ/sửa/loại và mã câu (không in nội dung)."],
    ["c", "Nhóm ghi biên bản docs/ch21/bien_ban_duyet_test.md (ai duyệt câu nào, ngày, số câu sửa/loại, lý do loại)."],
]


def ids(x):
    return "; ".join(x or [])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--qa", default=str(ROOT / "data/qa/qa_test.jsonl"))
    ap.add_argument("--out", default=str(ROOT / "data/qa/phieu_duyet_test.xlsx"))
    a = ap.parse_args()
    from chatbot import can_cu_day_du
    docs = {d["doc_id"]: d for d in json.load(open(ROOT / "data/corpus/documents.json", encoding="utf-8"))}
    qa = [json.loads(x) for x in open(a.qa, encoding="utf-8") if x.strip()]
    wb = Workbook()
    hd = wb.active
    hd.title = "Huong_dan"
    for d in HUONG_DAN:
        hd.append(d)
    hd.column_dimensions["A"].width = 16
    hd.column_dimensions["B"].width = 120
    for row in hd.iter_rows():
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.font = Font(name="Arial", size=10, bold=c.column == 1 or c.row == 1)

    ws = wb.create_sheet("QA")
    ws.append(COT)
    xam = PatternFill("solid", fgColor="DDDDDD")
    can_duyet = 0
    for q in qa:
        da = (q.get("status") == "da_duyet" or q.get("da_duyet") is True) and q.get("reviewer")
        can_duyet += not da
        ws.append([q["qid"], q["question"], q["type"], q.get("difficulty"), q.get("hops"),
                   "co" if q.get("needs_graph") else "khong", ids(q.get("gold")), ids(q.get("support")), q.get("answer"),
                   q.get("as_of"), q.get("author"), q.get("reviewer") if da else "", "da_duyet" if da else "nhap",
                   q.get("source"), "da_duyet_truoc" if da else "", "",
                   ids(q.get("gold")), ids(q.get("support")), q["type"], q.get("hops"), "co" if q.get("needs_graph") else "khong"])
        if da:
            for c in ws[ws.max_row]:
                c.fill = xam
    head = PatternFill("solid", fgColor="1F3A5F")
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF", name="Arial", size=10)
        c.fill = head
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    for i, w in enumerate(RONG, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = ws.dimensions
    dv = DataValidation(type="list", formula1='"giu,sua,loai,da_duyet_truoc"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"O2:O{ws.max_row}")
    dv2 = DataValidation(type="list", formula1='"nhap,da_duyet,loai"', allow_blank=False)
    ws.add_data_validation(dv2)
    dv2.add(f"M2:M{ws.max_row}")

    nv = wb.create_sheet("Nguyen_van_can_cu")
    nv.append(["qid", "ma_can_cu", "vai_tro", "van_ban", "hieu_luc", "ten_dieu", "cau_dan_khoan_cha", "noi_dung_nguyen_van",
               "cac_diem_khoan_con"])
    for q in qa:
        for vai, ds in (("chính", q.get("gold") or []), ("bổ trợ", q.get("support") or [])):
            for i in ds:
                d = can_cu_day_du(i)
                doc = docs.get(i.split(".")[0], {})
                nv.append([q["qid"], i, vai, doc.get("title", "KHONG CO TRONG CORPUS"),
                           f'{doc.get("effective_from")} → {doc.get("effective_to") or "nay"} ({doc.get("status")})',
                           d["dieu"], " | ".join(d["cau_dan"]), d["noi_dung"], "\n".join(d["muc_con"])[:30000]])
    for c in nv[1]:
        c.font = Font(bold=True, color="FFFFFF", name="Arial", size=10)
        c.fill = head
    for row in nv.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    for i, w in enumerate([7, 26, 8, 40, 26, 30, 40, 80, 70], 1):
        nv.column_dimensions[get_column_letter(i)].width = w
    nv.freeze_panes = "C2"
    nv.auto_filter.ref = nv.dimensions

    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    wb.save(a.out)
    print(f"Da tao {a.out}: {len(qa)} cau, can duyet {can_duyet}, da duyet truoc {len(qa) - can_duyet}; "
          f"theo nguon {dict(Counter(q.get('source') for q in qa))}; dong nguyen van {nv.max_row - 1}")


if __name__ == "__main__":
    main()
