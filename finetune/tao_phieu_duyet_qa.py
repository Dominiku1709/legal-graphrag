# -*- coding: utf-8 -*-
"""
tao_phieu_duyet_qa.py - Phieu duyet 207 cau AI: moi dong co cau hoi, dap an va NGUYEN VAN can cu (gom ca don vi con)
dat canh nhau, de nguoi duyet doc tren mot man hinh, khong can mo PDF.
Nguoi duyet dien cac o vang: nguoi_duyet, ket_luan (dat / sua / bo), cau_hoi_sua, dap_an_sua, can_cu_sua, ghi_chu_duyet.
Chay: python finetune/tao_phieu_duyet_qa.py  -> finetune/phieu_duyet_207_cau.xlsx
Nhap lai sau khi duyet: python finetune/nhap_phieu_duyet_qa.py (cap nhat 3 file xlsx goc, roi chay lai gop_va_chia_bo_qa.py)
"""
import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "finetune" / "phieu_duyet_207_cau.xlsx"
DEV = {json.loads(x)["qid"] for x in open(ROOT / "data" / "qa" / "qa_dev.jsonl", encoding="utf-8")}
TEN_LOAI = {"dinh_nghia": "Định nghĩa", "quyen_nghia_vu": "Quyền/nghĩa vụ", "dieu_kien": "Điều kiện",
            "thoi_han_con_so": "Thời hạn/con số", "che_tai": "Chế tài", "hanh_vi_cam": "Hành vi cấm",
            "hieu_luc": "Hiệu lực", "so_sanh": "So sánh", "tong_hop": "Tổng hợp", "ngoai_pham_vi": "Ngoài phạm vi"}


def main():
    units = {json.loads(x)["id"]: json.loads(x) for x in open(ROOT / "data" / "corpus" / "units.jsonl", encoding="utf-8")}
    kids = {}
    for k in units:
        p = k.rsplit(".", 1)[0]
        kids.setdefault(p, []).append(k)

    def nguyen_van(uid):
        out, stack = [], [uid]
        while stack:
            u = stack.pop(0)
            t = (units[u].get("text") or "").strip()
            if t:
                out.append(t)
            stack = sorted(kids.get(u, []), key=lambda x: units[x]["order"]) + stack
        return "\n".join(out)

    items = [json.loads(x) for x in open(ROOT / "data" / "qa" / "qa_bo_227.jsonl", encoding="utf-8")]
    items = [i for i in items if not i["da_duyet"]]
    wb = Workbook()
    hd = wb.active
    hd.title = "HuongDan"
    for line in [
        "PHIẾU DUYỆT 207 CÂU HỎI–ĐÁP DO AI SOẠN (bộ đánh giá dev/test của fine-tune).",
        "Mỗi dòng: đọc câu hỏi → đọc nguyên văn căn cứ (cột căn cứ chính) → xem đáp án có đúng, đủ điều kiện/ngoại lệ không.",
        "Điền ô vàng:",
        "  nguoi_duyet: tên người duyệt (KHÔNG phải AI).",
        "  ket_luan: dat (giữ nguyên) / sua (có sửa, ghi vào các cột _sua) / bo (loại câu khỏi bộ).",
        "  cau_hoi_sua, dap_an_sua, can_cu_sua: chỉ điền khi sửa. Mã căn cứ cách nhau bằng dấu ;",
        "  ghi_chu_duyet: lý do sửa/bỏ.",
        "Tiêu chí 'dat': câu hỏi một ý, không nêu số Điều; căn cứ chính trả lời được câu hỏi; đáp án chỉ nói điều văn bản nói.",
        "Cột tap = DEV hay TEST. Duyệt xong mới được xem kết quả mô hình trên TEST.",
        "Câu 'Ngoài phạm vi' không có căn cứ: chỉ cần xác nhận đúng là ngoài phạm vi 12 văn bản.",
        "Duyệt xong: gửi file lại để nhập vào bộ câu hỏi (nhap_phieu_duyet_qa.py).",
    ]:
        hd.append([line])
    hd.column_dimensions["A"].width = 130
    ws = wb.create_sheet("Phieu")
    cols = ["stt", "qid", "tap", "loai", "do_kho", "so_buoc", "can_do_thi", "cau_hoi", "dap_an", "can_cu_chinh",
            "nguyen_van_can_cu_chinh", "can_cu_bo_tro", "nguyen_van_bo_tro",
            "nguoi_duyet", "ket_luan", "cau_hoi_sua", "dap_an_sua", "can_cu_sua", "ghi_chu_duyet"]
    ws.append(cols)
    for n, it in enumerate(items, 1):
        g, s = it["gold"], it["support"]
        ws.append([n, it["qid"], "DEV" if it["qid"] in DEV else "TEST", TEN_LOAI.get(it["type"], it["type"]),
                   it["difficulty"], it["hops"], "có" if it["needs_graph"] else "không", it["question"], it["answer"],
                   "; ".join(g), "\n\n".join(f"[{u}] {nguyen_van(u)}" for u in g),
                   "; ".join(s), "\n\n".join(f"[{u}] {nguyen_van(u)}" for u in s), "", "", "", "", "", ""])
    vang = PatternFill("solid", fgColor="FFF2CC")
    for c in ws[1]:
        c.font = Font(bold=True)
    widths = [5, 7, 6, 12, 6, 6, 7, 40, 50, 18, 70, 14, 40, 12, 9, 30, 30, 16, 25]
    for i, w in enumerate(widths):
        ws.column_dimensions[ws.cell(1, i + 1).column_letter].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
        for c in row[13:]:
            c.fill = vang
    dv = DataValidation(type="list", formula1='"dat,sua,bo"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"O2:O{ws.max_row}")
    ws.freeze_panes = "I2"
    wb.save(OUT)
    print(f"{OUT}: {len(items)} cau")


if __name__ == "__main__":
    main()
