# -*- coding: utf-8 -*-
"""
csv_to_inventory.py - Ra soat bang kiem ke nhom dien (docs/inventory_goc_nhom.csv) va chuyen vao
inventory.xlsx (mau Chuong 5).

Nguyen tac: GIU NGUYEN gia tri nhom da dien; chi sua nhung o DOI CHIEU DUOC voi noi dung van ban goc
(so hieu, ten, ngay, dieu khoan hieu luc, so Dieu dem duoc...) hoac loi quy uoc ro rang. Moi o sua co ly do.
O trong ma khong xac minh duoc tu van ban thi GIU TRONG va dua vao danh sach viec nhom phai lam.

Dau ra:
  docs/inventory_hoan_chinh.csv   cung cot voi bang goc (dan lai vao Google Sheets / Excel cua nhom)
  inventory.xlsx                  sheet Kiem_ke (o da sua to cam + ghi chu), Ra_soat, Nhom_can_lam
  docs/sua_kiem_ke.md             bang cac o da sua + ly do
Chay: python src/csv_to_inventory.py
"""
import csv
import hashlib
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Font, PatternFill

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "docs" / "inventory_goc_nhom.csv"
SNAP = ROOT / "docs" / "inventory_goc_nhom_2026-09-30.csv"   # ban nhom gui ngay ra soat (khong sua file nay)
OUT_CSV = ROOT / "docs" / "inventory_hoan_chinh.csv"
INV = ROOT / "inventory.xlsx"
LOG = ROOT / "docs" / "sua_kiem_ke.md"
RAW = ROOT / "data" / "raw"

# Doi ma van ban (ap dung cho moi cot co nhac toi ma cu)
DOI_MA = {"TT47_2026_BCA": ("TT47_2026",
          "Quy ước mã văn bản <Loại><Số>_<Năm> (Hướng dẫn bước 1.2 mục 1.3; bảng mã mục 1.4). "
          "Nhóm đang ghi 'chờ đối chiếu Chương 4'. Phải chốt TRƯỚC khi phát hành vì mã không được đổi sau")}

SO_DIEU = {"L116_2025": 45, "ND356_2025": 42, "ND330_2026": 82, "ND333_2026": 32, "ND331_2026": 40,
           "ND332_2026": 22, "ND329_2026": 21, "ND341_2026": 19, "ND343_2026": 50, "ND327_2026": 16,
           "TT47_2026_BCA": 3}
LY_DO_SO_DIEU = ("Đếm trên bản text: Điều 1 → Điều cuối liên tục, không thiếu số. "
                 "Nên đối chiếu thêm mục lục bản PDF chính thức khi có")

# (doc_id GOC, cot, gia_tri_moi, ly_do)
SUA = [
    ("L116_2025", "bi_thay_the_boi", "",
     "Điền nhầm cột: Luật 116 THAY THẾ Luật 86/2015 và Luật 24/2018 (khoản 2 Điều 44 Luật 116), không phải bị thay thế"),
    ("L116_2025", "thay_the", "L86_2015; L24_2018", "Chuyển từ cột bi_thay_the_boi sang, viết bằng doc_id"),
    ("ND356_2025", "bi_thay_the_boi", "",
     "Điền nhầm cột: NĐ 356 THAY THẾ NĐ 13/2023 (khoản 2 điều hiệu lực của NĐ 356)"),
    ("ND356_2025", "thay_the", "ND13_2023", "Chuyển từ cột bi_thay_the_boi sang, viết bằng doc_id"),
    ("ND343_2026", "bi_thay_the_boi", "",
     "Điền nhầm cột: NĐ 343 THAY THẾ NĐ 142/2016 (khoản 1 điều hiệu lực của NĐ 343)"),
    ("ND343_2026", "thay_the", "ND142_2016", "Chuyển từ cột bi_thay_the_boi sang, viết bằng doc_id"),
    ("ND327_2026", "ten_day_du",
     "Nghị định số 327/2026/NĐ-CP quy định về phòng ngừa, xử lý thông tin và hành vi sử dụng công nghệ thông tin, "
     "mạng máy tính, mạng viễn thông, phương tiện điện tử xâm phạm an ninh quốc gia, trật tự, an toàn xã hội trên "
     "không gian mạng",
     "Tên cũ bị cắt và sai chữ ('thông tin vi phạm'); lấy nguyên văn tên ở đầu văn bản"),
    ("ND343_2026", "ten_day_du",
     "Nghị định số 343/2026/NĐ-CP quy định chi tiết một số điều của Luật An ninh mạng thuộc phạm vi quản lý của "
     "Bộ Quốc phòng và ngăn chặn xung đột thông tin trên không gian mạng",
     "Tên cũ viết lại ý ('hướng dẫn Luật…'); lấy nguyên văn tên ở đầu văn bản ('quy định chi tiết một số điều của Luật…')"),
    ("L116_2025", "ghi_chu",
     "Lĩnh vực: An ninh mạng; Lược đồ còn liệt kê NĐ 328/2026 và NĐ 174/2026 là văn bản hướng dẫn (chưa xác minh, "
     "chưa đưa vào bảng); 45 Điều (Điều 44 Hiệu lực thi hành, Điều 45 Điều khoản chuyển tiếp); Điều 43 sửa đổi, "
     "bổ sung một số luật khác",
     "Bỏ câu 'Số Điều theo bài tổng hợp: 58' – sai: văn bản có 45 Điều"),
    ("ND356_2025", "ghi_chu",
     "Lĩnh vực: Bảo vệ dữ liệu cá nhân; 42 Điều (khớp số ghi trước đây); có Phụ lục mẫu biểu (không đưa vào corpus)",
     "Xác nhận 42 Điều; ghi rõ phụ lục không vào corpus"),
    ("ND332_2026", "ghi_chu",
     "Lĩnh vực: An ninh mạng; ngày ban hành và hiệu lực đã đối chiếu điều khoản hiệu lực của văn bản; chưa xem lược đồ "
     "riêng; Phụ lục II là danh mục sản phẩm (báo GVHD)",
     "Ghi chú cũ nói 'ngày và hiệu lực để trống' nhưng các ô đó đã có giá trị (đúng với văn bản)"),
    ("ND329_2026", "ghi_chu",
     "Lĩnh vực: An ninh mạng; ngày ban hành và hiệu lực đã đối chiếu điều khoản hiệu lực của văn bản; chưa xem lược đồ riêng",
     "Ghi chú cũ nói 'ngày và hiệu lực để trống' nhưng các ô đó đã có giá trị (đúng với văn bản)"),
    ("ND341_2026", "ghi_chu",
     "Lĩnh vực: An ninh mạng; Phụ lục I, II là danh mục sản phẩm, dịch vụ mật mã dân sự (báo GVHD); "
     "Phụ lục III là mẫu biểu (không đưa vào corpus)",
     "Bỏ câu 'doc_id đề xuất … chờ đối chiếu Chương 4' vì mã ND341_2026 đúng quy ước <Loại><Số>_<Năm>; ghi rõ phụ lục"),
    ("ND343_2026", "ghi_chu",
     "Lĩnh vực: An ninh mạng; chưa xem lược đồ riêng",
     "Bỏ câu 'doc_id đề xuất … chờ đối chiếu Chương 4' vì mã ND343_2026 đúng quy ước <Loại><Số>_<Năm>"),
    ("ND327_2026", "ghi_chu",
     "Lĩnh vực: An ninh mạng; tên văn bản lấy nguyên văn ở đầu văn bản; chưa xem lược đồ riêng",
     "Bỏ câu 'doc_id đề xuất …' (mã đã đúng quy ước) và 'tên có thể bị cắt' (tên đã sửa theo nguyên văn văn bản)"),
    ("TT47_2026_BCA", "ghi_chu",
     "Lĩnh vực: An ninh mạng; ưu tiên thấp (quy chuẩn kỹ thuật); phần QCVN 12:2026/BCA kèm theo không chia theo Điều "
     "nên không vào corpus (báo GVHD); căn cứ gồm cả Luật 91 và Luật 116 – nhóm xem lại quan hệ 'hướng dẫn'",
     "Bỏ câu 'doc_id đề xuất … chờ đối chiếu Chương 4' vì đã chốt mã TT47_2026; ghi các điểm cần quyết"),
]
SUA += [(d, "expected_articles", str(n), LY_DO_SO_DIEU) for d, n in SO_DIEU.items()]

NHOM_CAN_LAM = [
    ("Tất cả", "xac_nhan_hieu_luc_nguon_2",
     "Xác nhận hiệu lực trên nguồn thứ 2 (vanban.chinhphu.vn / vbpl.vn), ghi nguồn và ngày tra"),
    ("ND332_2026, ND329_2026, ND343_2026, ND327_2026", "xac_nhan_hieu_luc_nguon_1",
     "Ngày tra ghi 2026-08-19 / 2026-09-03 TRÙNG ngày ban hành của văn bản – có thể chép nhầm. Ghi lại ngày tra thật"),
    ("Tất cả", "nguoi_tai, ngay_tai",
     "Ghi người tải và ngày tải file gốc (cần cho quy tắc kiểm tra chéo review_sheet: người tải không kiểm văn bản của mình)"),
    ("Tất cả", "(xuất file)",
     "Gửi file .xlsx (không gửi .csv): CSV làm mất đường link gắn trong ô. Nếu dùng CSV thì ô URL phải chứa chính đường link"),
    ("12 văn bản", "data/corpus/review_sheet.csv",
     "Kiểm tra chéo 113 Điều mẫu (Chương 7): điền nguoi_kiem_tra, ket_qua (dat/loi), loai_loi, ghi_chu. "
     "Cột trang_pdf và doi_chieu_tu_dong đã điền sẵn để kiểm nhanh. Chạy python src/kiem_tra_truoc_tag.py trước khi gắn tag"),
    ("12 văn bản", "data/corrections/*.csv, docs/ch06/doi_chieu_*.md",
     "Người kiểm tra lại (nhóm) xác nhận 4 dòng sửa (cột nguoi_soat đang là 'Claude (soát ảnh PDF)') và ký mục 6 của 12 biên bản"),
    ("L91_2025, L116_2025, ND356_2025, ND330_2026", "(PDF ký số)",
     "Chương 6 đã đối chiếu với PDF bản quét nhóm tải từ thuvienphapluat.vn. Nếu GVHD yêu cầu đúng PDF ký số trên Cổng TTĐT "
     "Chính phủ: tải 4 file theo cột nguon_chinh_thuc_url, gửi để chạy check_pdf.py và so khớp với bản quét đã dùng"),
    ("(số văn bản)", "(báo cáo, tin nhắn)",
     "documents.json có 12 văn bản có toàn văn (+ 4 văn bản lịch sử chỉ có metadata). Nếu ở đâu đó ghi '13 văn bản' thì "
     "xác nhận văn bản thứ 13 là gì: nếu có, gửi .docx + PDF để bổ sung; nếu không, sửa con số thành 12"),
    ("ND332_2026, ND341_2026, TT47_2026", "(phụ lục)",
     "Báo GVHD: danh mục sản phẩm ANM (NĐ 332 PL II), danh mục mật mã dân sự (NĐ 341 PL I, II), QCVN 12:2026/BCA – "
     "có đưa vào corpus hay không, đưa theo cấu trúc nào"),
    ("TT47_2026", "huong_dan, can_cu",
     "Đã chốt theo văn bản: TT 47 hướng dẫn Luật 116 (thực hiện khoản 5 Điều 27 Luật 116: Bộ trưởng Bộ Công an ban hành "
     "quy chuẩn kỹ thuật quốc gia về an ninh mạng); Luật 91 chỉ là căn cứ ban hành (trường can_cu trong documents.json). "
     "Nhóm xác nhận lại trên lược đồ thuvienphapluat"),
    ("L24_2018, ND13_2023", "(lớp lịch sử – toàn văn)",
     "ĐÃ QUYẾT (nhóm, 2026-10-05): KHÔNG đưa toàn văn vì đã hết hiệu lực; lớp lịch sử chỉ giữ metadata "
     "(lop = lich_su, trang_thai = het_hieu_luc) cho quan hệ thay thế và lọc hiệu lực. Không cần làm thêm"),
    ("ND142_2016", "ngay_ban_hanh",
     "NĐ 343 (khoản 1 Điều 49) ghi 'Nghị định số 142/2016/NĐ-CP ngày 01 tháng 12 năm 2016' – trùng ngày HIỆU LỰC; "
     "caselaw.vn, luatvietnam.vn ghi ban hành 14/10/2016. Kiểm tra trên vbpl.vn"),
    ("ND330_2026, ND332_2026, ND333_2026, ND343_2026", "(không sửa)",
     "Bản text thiếu dấu chấm cuối ở 4 đơn vị (ND330 D82.K2, ND332 D22.K2, ND333 D16.K4.Pd, ND343 D26.K2). "
     "Theo hướng dẫn KHÔNG sửa dấu câu; chỉ sửa qua corrections nếu PDF chính thức có dấu chấm"),
]

# ------------------------------------------------------------ dot ra soat 3 (2026-10-05, theo bang gop y)
DOT3 = "[2026-10-05] "
CHECK_PDF = ROOT / "docs" / "check_pdf.json"
TONG_HOP_CH06 = ROOT / "docs" / "ch06" / "tong_hop.json"
# (doc_id, cum cu trong ghi_chu, cum moi, ly do)
DOI_CUM_GHI_CHU = [
    ("L91_2025", "URL, định dạng và lớp chữ theo mục 5.6 của thầy, cần chạy check_pdf.py xác nhận",
     "URL, định dạng và lớp chữ theo mục 5.6 của thầy; check_pdf.py (2026-10-05): PDF quét 23 trang, không có lớp chữ",
     "Đã chạy check_pdf.py cho 12 PDF (docs/check_pdf.json)"),
    ("L91_2025", "bản text chưa đối chiếu OCR (Chương 6)",
     "bản text đã đối chiếu PDF bản quét (Chương 6, docs/ch06/doi_chieu_L91_2025.md)",
     "Chương 6 đã làm cho cả 12 văn bản (corpus-v1.0-rc5); ghi chú cũ đã lỗi thời"),
    ("TT47_2026", "căn cứ gồm cả Luật 91 và Luật 116 – nhóm xem lại quan hệ 'hướng dẫn'",
     "quan hệ: hướng dẫn Luật 116 (khoản 5 Điều 27 Luật 116 giao Bộ trưởng Bộ Công an ban hành QCVN về an ninh mạng); "
     "Luật 91 chỉ là căn cứ ban hành (documents.json: can_cu)",
     "Chốt theo nội dung văn bản: Luật 116 có điều khoản giao quyền mà TT 47 thực hiện; Luật 91 không giao (khoản 3 Điều 34 "
     "Luật 91 dẫn về pháp luật tiêu chuẩn, quy chuẩn kỹ thuật). Giữ lop = tuy_chon theo góp ý"),
]
# 4 van ban lop lich su (chi metadata). Ngay het hieu luc lay tu dieu khoan hieu luc cua van ban THAY THE trong corpus;
# ngay ban hanh / hieu luc doi chieu caselaw.vn, thuvienphapluat.vn, luatvietnam.vn (tra 2026-10-05).
LICH_SU = [
    {"doc_id": "L24_2018", "ten_day_du": "Luật An ninh mạng số 24/2018/QH14", "so_hieu": "24/2018/QH14",
     "ten_rut_gon": "Luật ANM 2018", "loai": "Luật", "co_quan": "Quốc hội", "ngay_ban_hanh": "2018-06-12",
     "ngay_hieu_luc": "2019-01-01", "ngay_het_hieu_luc": "2026-07-01", "bi_thay_the_boi": "L116_2025",
     "nguon_ban_text_url": "https://thuvienphapluat.vn/van-ban/Cong-nghe-thong-tin/Luat-an-ninh-mang-2018-351416.aspx",
     "xac_nhan_hieu_luc_nguon_1": "Luật 116/2025 khoản 2 Điều 44: hết hiệu lực từ ngày Luật 116 có hiệu lực (01/7/2026)",
     "xac_nhan_hieu_luc_nguon_2": "thuvienphapluat.vn: ban hành 12/6/2018, hiệu lực 01/01/2019; tra 2026-10-05"},
    {"doc_id": "L86_2015", "ten_day_du": "Luật An toàn thông tin mạng số 86/2015/QH13", "so_hieu": "86/2015/QH13",
     "ten_rut_gon": "Luật ATTTM 2015", "loai": "Luật", "co_quan": "Quốc hội", "ngay_ban_hanh": "2015-11-19",
     "ngay_hieu_luc": "2016-07-01", "ngay_het_hieu_luc": "2026-07-01", "bi_thay_the_boi": "L116_2025",
     "nguon_ban_text_url": "https://thuvienphapluat.vn/van-ban/cong-nghe-thong-tin/Luat-an-toan-thong-tin-mang-2015-298365.aspx",
     "xac_nhan_hieu_luc_nguon_1": "Luật 116/2025 khoản 2 Điều 44: hết hiệu lực (kể cả phần sửa đổi bởi Luật 35/2018/QH14) "
                                  "từ 01/7/2026",
     "xac_nhan_hieu_luc_nguon_2": "caselaw.vn: thông qua 19/11/2015, hiệu lực 01/7/2016 (Điều 53); tra 2026-10-05"},
    {"doc_id": "ND13_2023", "ten_day_du": "Nghị định số 13/2023/NĐ-CP về bảo vệ dữ liệu cá nhân", "so_hieu": "13/2023/NĐ-CP",
     "ten_rut_gon": "NĐ 13/2023", "loai": "Nghị định", "co_quan": "Chính phủ", "ngay_ban_hanh": "2023-04-17",
     "ngay_hieu_luc": "2023-07-01", "ngay_het_hieu_luc": "2026-01-01", "bi_thay_the_boi": "ND356_2025",
     "nguon_ban_text_url": "https://thuvienphapluat.vn/van-ban/Cong-nghe-thong-tin/Nghi-dinh-13-2023-ND-CP-bao-ve-du-lieu-ca-nhan-465185.aspx",
     "xac_nhan_hieu_luc_nguon_1": "NĐ 356/2025 khoản 2 Điều 42: hết hiệu lực từ ngày NĐ 356 có hiệu lực (01/01/2026)",
     "xac_nhan_hieu_luc_nguon_2": "thuvienphapluat.vn: ban hành 17/4/2023, hiệu lực 01/7/2023 (khoản 1 Điều 43); tra 2026-10-05"},
    {"doc_id": "ND142_2016", "ten_day_du": "Nghị định số 142/2016/NĐ-CP quy định về ngăn chặn xung đột thông tin trên mạng",
     "so_hieu": "142/2016/NĐ-CP", "ten_rut_gon": "NĐ 142/2016", "loai": "Nghị định", "co_quan": "Chính phủ",
     "ngay_ban_hanh": "2016-10-14", "ngay_hieu_luc": "2016-12-01", "ngay_het_hieu_luc": "2026-09-03",
     "bi_thay_the_boi": "ND343_2026",
     "nguon_ban_text_url": "https://caselaw.vn/van-ban-phap-luat/116372-nghi-dinh-142-2016-nd-cp-ve-ngan-chan-xung-dot-thong-tin-tren-mang",
     "xac_nhan_hieu_luc_nguon_1": "NĐ 343/2026 khoản 1 Điều 49: hết hiệu lực từ khi NĐ 343 có hiệu lực (03/9/2026)",
     "xac_nhan_hieu_luc_nguon_2": "caselaw.vn, luatvietnam.vn: ban hành 14/10/2016, hiệu lực 01/12/2016; tra 2026-10-05"},
]
GHI_CHU_LICH_SU = ("Lớp lịch sử: CHỈ CÓ METADATA, không đưa toàn văn vào corpus (văn bản đã hết hiệu lực – nhóm quyết định "
                   "2026-10-05); không có file trong data/raw, không có đơn vị trong units.jsonl. Dùng cho cạnh THAY_THE trong "
                   "đồ thị và lọc hiệu lực (RQ4). Thêm theo góp ý rà soát corpus 2026-10-05")


def sha256(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


SRC_XLSX = ROOT / "docs" / "inventory_goc_nhom.xlsx"


def doc_bang_nhom():
    """Doc bang cua nhom. Uu tien file .xlsx (giu duoc DUONG LINK gan trong o - khi xuat CSV link bi mat,
    chi con chu hien thi). Tra ve (rows, head, links) voi links[(doc_id, cot)] = url."""
    import datetime
    if not SRC_XLSX.exists():
        rows = list(csv.DictReader(open(SRC, encoding="utf-8-sig")))
        return rows, list(rows[0].keys()), {}
    ws = load_workbook(SRC_XLSX).worksheets[0]
    head = [c.value for c in ws[1]]
    rows, links = [], {}

    def txt(v):
        if v is None:
            return ""
        if isinstance(v, datetime.datetime):
            return v.strftime("%Y-%m-%d")
        if isinstance(v, float) and v.is_integer():
            return str(int(v))
        return str(v).strip()
    for row in ws.iter_rows(min_row=2):
        r = {h: txt(c.value) for h, c in zip(head, row) if h}
        if not r.get("doc_id"):
            continue
        rows.append(r)
        for h, c in zip(head, row):
            if h and c.hyperlink and c.hyperlink.target:
                links[(r["doc_id"], h)] = c.hyperlink.target
    return rows, [h for h in head if h], links


def main():
    rows, head, links = doc_bang_nhom()
    snap = {r["doc_id"]: r for r in csv.DictReader(open(SNAP, encoding="utf-8-sig"))}
    log = []                                   # (doc_id_moi, cot, cu, moi, ly_do)
    for r in rows:
        d0 = r["doc_id"]
        for d, col, new, why in SUA:
            # chi sua khi nhom CHUA tu sua o do (gia tri van giong ban ngay ra soat)
            giu_nguyen = d0 in snap and r[col] == snap[d0][col]
            if d == d0 and r[col] != new and giu_nguyen:
                log.append([d0, col, r[col], new, why])
                r[col] = new
    # nguon: link ban text, link chinh thuc, dinh dang
    for r in rows:
        d0 = r["doc_id"]
        url_text = links.get((d0, "nguon_ban_text_url"))
        if url_text and not r["nguon_ban_text_url"].startswith("http"):
            log.append([d0, "nguon_ban_text_url", r["nguon_ban_text_url"], url_text,
                        "Ô chỉ chứa tiêu đề trang; lấy đường link gắn trong ô (file .xlsx). Cột này phải là URL"])
            r["nguon_ban_text_url"] = url_text
        goc_url = snap.get(d0, {}).get("nguon_chinh_thuc_url", "")
        cur = r["nguon_chinh_thuc_url"]
        if goc_url.startswith("https://datafiles.chinhphu.vn") and not cur.startswith("https://datafiles.chinhphu.vn"):
            drive = links.get((d0, "nguon_chinh_thuc_url"), "")
            log.append([d0, "nguon_chinh_thuc_url", cur + (f" ({drive})" if drive else ""), goc_url,
                        "Cột này là nguồn CHÍNH THỨC (Cổng TTĐT Chính phủ, Chương 5 mục 5.2). Bản .docx trên Drive là bản "
                        "sao từ thuvienphapluat (nguồn tra cứu), nên khôi phục URL chính thức nhóm đã ghi trước đó; "
                        "link Drive chuyển sang ghi_chu"])
            r["nguon_chinh_thuc_url"] = goc_url
            if drive and drive not in r["ghi_chu"]:
                old = r["ghi_chu"]
                r["ghi_chu"] = (old + "; " if old else "") + f"Bản .docx nhóm lưu trên Drive ({cur}): {drive}"
                log.append([d0, "ghi_chu", old, r["ghi_chu"], "Giữ link Drive của nhóm ở ghi chú"])
        if r["nguon_chinh_thuc_url"].lower().endswith(".pdf") and r["dinh_dang_goc"] != "pdf":
            log.append([d0, "dinh_dang_goc", r["dinh_dang_goc"], "pdf",
                        "dinh_dang_goc / co_lop_chu mô tả file CHÍNH THỨC (PDF ký số). Bản làm việc .docx đã ghi ở file_raw; "
                        "để 'docx' thì mâu thuẫn với co_lop_chu = 'khong'"])
            r["dinh_dang_goc"] = "pdf"
    # doi ma van ban o moi cot
    for r in rows:
        for col in head:
            for old, (new, why) in DOI_MA.items():
                if old in (r[col] or ""):
                    v = r[col].replace(old, new)
                    log.append([r["doc_id"], col, r[col], v, why])
                    r[col] = v
    # dot ra soat 3 (2026-10-05): ghi chu loi thoi, lop chu theo check_pdf.py, them lop lich su
    import json
    for r in rows:
        for d, cu, moi, why in DOI_CUM_GHI_CHU:
            if r["doc_id"] == d and cu in r["ghi_chu"]:
                v = r["ghi_chu"].replace(cu, moi)
                log.append([d, "ghi_chu", r["ghi_chu"], v, DOT3 + why])
                r["ghi_chu"] = v
    if CHECK_PDF.exists():
        kq = json.loads(CHECK_PDF.read_text(encoding="utf-8"))
        for r in rows:
            k = kq.get(DOI_MA.get(r["doc_id"], (r["doc_id"],))[0])
            if k and r["co_lop_chu"] != k["co_lop_chu"]:
                log.append([r["doc_id"], "co_lop_chu", r["co_lop_chu"], k["co_lop_chu"],
                            DOT3 + f"check_pdf.py ({k['ngay_kiem']}): {len(k['trang_co_chu'])}/{k['so_trang']} trang có lớp chữ "
                                   f"(trang {k['trang_co_chu'][0]}–{k['trang_co_chu'][-1]})" if k["trang_co_chu"] else
                            DOT3 + f"check_pdf.py ({k['ngay_kiem']})"])
                r["co_lop_chu"] = k["co_lop_chu"]
    co_san = {r["doc_id"] for r in rows}
    for x in LICH_SU:
        if x["doc_id"] in co_san:                  # nhom da tu them dong -> giu nguyen ban cua nhom
            continue
        r = {h: "" for h in head}
        r.update(x)
        r.update({"trang_thai": "het_hieu_luc", "lop": "lich_su", "ghi_chu": GHI_CHU_LICH_SU})
        rows.append(r)
        log.append([x["doc_id"], "(dòng mới)", "", f"{x['ten_rut_gon']}: hiệu lực {x['ngay_hieu_luc']} → "
                    f"hết {x['ngay_het_hieu_luc']}, bị thay thế bởi {x['bi_thay_the_boi']}",
                    DOT3 + "Góp ý rà soát corpus: thêm metadata lớp lịch sử để quan hệ thay thế hai chiều và đo được RQ4. "
                    + x["xac_nhan_hieu_luc_nguon_1"]])
    # file_raw + sha256 tu data/raw
    for r in rows:
        f = RAW / f"{r['doc_id']}__text_tvpl.docx"
        if f.exists():
            for col, v, why in (("file_raw", f.name, "Tên file bản làm việc trong data/raw (Chương 5 mục 5.3)"),
                                ("sha256", sha256(f), "Mã băm SHA-256 của file_raw (data/raw/SHA256SUMS)")):
                if r[col] != v:
                    log.append([r["doc_id"], col, r[col], v, why])
                    r[col] = v
    for L in log:                              # doc_id trong log -> ma moi
        L[0] = DOI_MA.get(L[0], (L[0],))[0]
    gop = {}                                   # gop nhieu lan sua cung mot o: giu gia tri cu dau tien
    for L in log:
        k = (L[0], L[1])
        if k in gop:
            gop[k][3], gop[k][4] = L[3], gop[k][4] + " + " + L[4]
        else:
            gop[k] = list(L)
    log = list(gop.values())

    with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=head)
        w.writeheader()
        w.writerows(rows)

    wb = load_workbook(INV)
    ws = wb["Kiem_ke"]
    assert [c.value for c in ws[1]] == head, "Cot CSV khac mau Chuong 5"
    ws.delete_rows(2, ws.max_row)
    cam = PatternFill("solid", fgColor="FCE4D6")
    changed = {(L[0], L[1]): L for L in log}
    for r in rows:
        ws.append([r[h] if r[h] != "" else None for h in head])
        for j, h in enumerate(head, start=1):
            v = r[h]
            if h in ("nguon_chinh_thuc_url", "nguon_ban_text_url") and v.startswith("http"):
                ws.cell(row=ws.max_row, column=j).hyperlink = v
            if (r["doc_id"], h) in changed or (r["doc_id"], "(dòng mới)") in changed:
                c = ws.cell(row=ws.max_row, column=j)
                c.fill = cam
                L = changed.get((r["doc_id"], h)) or changed[(r["doc_id"], "(dòng mới)")]
                lan = "2026-10-05" if L[4].startswith(DOT3) else "2026-09-30"
                c.comment = Comment(f"Rà soát {lan}: {L[4].replace(DOT3, '')}\nGiá trị cũ: {L[2] or '(trống)'}", "ra_soat")
    for name in ("Ra_soat", "Nhom_can_lam"):
        if name in wb.sheetnames:
            del wb[name]
    rs = wb.create_sheet("Ra_soat")
    rs.append(["doc_id", "cot", "gia_tri_cu", "gia_tri_moi", "ly_do"])
    for L in log:
        rs.append(L)
    nc = wb.create_sheet("Nhom_can_lam")
    nc.append(["van_ban", "cot / file", "viec_can_lam", "nguoi_lam", "xong"])
    for x in NHOM_CAN_LAM:
        nc.append(list(x) + ["", ""])
    for sh, widths in ((rs, [16, 22, 45, 45, 70]), (nc, [34, 30, 95, 14, 8])):
        for i, wdt in enumerate(widths):
            sh.column_dimensions[chr(65 + i)].width = wdt
        for row in sh.iter_rows():
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
        for c in sh[1]:
            c.font = Font(bold=True)
    wb.save(INV)

    md = ["# Rà soát bảng kiểm kê (2026-09-30, bản nhóm gửi lần 2; đợt 3 ngày 2026-10-05 theo góp ý rà soát corpus)", "",
          "Bảng gốc của nhóm: `docs/inventory_goc_nhom.csv` (giữ nguyên). Bảng đã rà soát: `docs/inventory_hoan_chinh.csv` "
          "và `inventory.xlsx` (ô sửa tô cam, di chuột xem lý do; sheet `Ra_soat`, `Nhom_can_lam`). "
          "Dòng có lý do mở đầu `[2026-10-05]` là đợt 3.", "",
          "## Các ô đã sửa", "", "| doc_id | cột | giá trị cũ | giá trị mới | lý do |", "|---|---|---|---|---|"]
    md += [f"| {a} | {b} | {(c or '(trống)').replace(chr(10), ' / ')[:80]} | {(d or '(trống)')[:80]} | {e} |" for a, b, c, d, e in log]
    md += ["", "## Việc nhóm phải làm (không sửa được từ văn bản)", "", "| văn bản | cột / file | việc cần làm |", "|---|---|---|"]
    md += [f"| {a} | {b} | {c} |" for a, b, c in NHOM_CAN_LAM]
    LOG.write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(rows)} van ban; {len(log)} o da sua -> {OUT_CSV.relative_to(ROOT)}, {INV.name}, {LOG.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
