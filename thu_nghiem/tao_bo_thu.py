# -*- coding: utf-8 -*-
"""
tao_bo_thu.py - Tao BO CAU HOI THU (pilot) de chay thu baseline va do token TRUOC KHI nhom co bo QA that (Chuong 8).

  - Q001-Q020: 20 cau mau cua tai lieu huong dan (data/qa/qa_mau.xlsx, chi ve Luat 91), giu nguyen;
    rieng Q001 bo sung can cu bo tro ND356_2025.D4.K1 vi corpus nay da co Nghi dinh 356.
  - T001-T028: 28 cau Claude soan them cho 11 van ban con lai, cau lien van ban, cau bay hieu luc (RQ4)
    va cau ngoai pham vi. Nguon = "llm_goi_y", trang thai = "nhap", CHUA co nguoi duyet.

KHONG duoc dung bo nay lam tap test (vi pham nguyen tac Ch.8: test do nhom tu soan, LLM <= 30%, 2 nguoi duyet).
Chi dung de: chay thu duong ong, do token, so sanh so bo cac baseline. Ket qua chi mang tinh minh hoa.

Chay: python thu_nghiem/tao_bo_thu.py  -> data/qa/qa_thu.xlsx  (roi validate_qa.py -> data/qa/qa_thu.jsonl)
"""
from pathlib import Path

from openpyxl import Workbook, load_workbook

ROOT = Path(__file__).resolve().parents[1]
HEAD = ["qid", "cau_hoi", "loai", "do_kho", "so_buoc", "can_do_thi", "can_cu_chinh", "can_cu_bo_tro", "tra_loi",
        "ngay_ap_dung", "nguoi_soan", "nguoi_duyet", "trang_thai", "ghi_chu", "nguon_cau_hoi"]
NGAY = "2026-10-03"
TAC_GIA = "Claude (ban thu)"

# (qid, cau hoi, loai, do kho, so buoc, can do thi, can cu chinh, can cu bo tro, tra loi mau)
MOI = [
    ("T001", "An ninh mạng được hiểu như thế nào?", "dinh_nghia", "de", 1, "khong",
     "L116_2025.D2.K1", "",
     "Là sự ổn định, an ninh, an toàn của không gian mạng; bảo vệ hệ thống thông tin và bảo đảm thông tin, dữ liệu, "
     "hoạt động trên không gian mạng không gây phương hại đến an ninh quốc gia, trật tự, an toàn xã hội, quyền và lợi ích "
     "hợp pháp của cơ quan, tổ chức, cá nhân [L116_2025.D2.K1]."),
    ("T002", "Công an yêu cầu mạng xã hội cung cấp thông tin người dùng để điều tra thì họ phải cung cấp trong bao lâu?",
     "thoi_han_con_so", "tb", 1, "khong", "L116_2025.D25.K2.Pa", "",
     "Chậm nhất là 24 giờ kể từ thời điểm có yêu cầu; trường hợp khẩn cấp đe dọa xâm hại an ninh quốc gia, đe dọa tính "
     "mạng con người thì chậm nhất là 03 giờ [L116_2025.D25.K2.Pa]."),
    ("T003", "Bài đăng vi phạm bị lực lượng chuyên trách yêu cầu gỡ thì nền tảng phải gỡ trong thời hạn nào?",
     "thoi_han_con_so", "tb", 1, "khong", "L116_2025.D25.K2.Pb", "",
     "Chậm nhất là 24 giờ kể từ thời điểm có yêu cầu của lực lượng chuyên trách bảo vệ an ninh mạng thuộc Bộ Công an; "
     "trường hợp khẩn cấp đe dọa xâm hại an ninh quốc gia thì chậm nhất là 06 giờ [L116_2025.D25.K2.Pb]."),
    ("T004", "Con tôi 10 tuổi muốn dùng mạng xã hội thì tài khoản phải đăng ký bằng thông tin của ai?",
     "quyen_nghia_vu", "de", 1, "khong", "L116_2025.D16.K2", "",
     "Cha, mẹ hoặc người giám hộ đăng ký tài khoản bằng thông tin của cha, mẹ hoặc người giám hộ và có trách nhiệm "
     "giám sát, quản lý nội dung trẻ em truy cập, đăng tải, chia sẻ [L116_2025.D16.K2]."),
    ("T005", "Công ty nước ngoài thu thập dữ liệu người dùng Việt Nam có phải lưu dữ liệu ở Việt Nam và mở văn phòng tại "
             "Việt Nam không?", "quyen_nghia_vu", "tb", 1, "khong", "L116_2025.D25.K3", "",
     "Có. Phải áp dụng biện pháp bảo vệ dữ liệu, lưu trữ dữ liệu tại Việt Nam trong thời gian theo quy định của Chính phủ "
     "và phải đặt chi nhánh hoặc văn phòng đại diện tại Việt Nam [L116_2025.D25.K3]."),
    ("T006", "Làm dự án số hóa bằng tiền ngân sách thì phải dành ít nhất mấy phần trăm cho bảo mật hệ thống?",
     "thoi_han_con_so", "tb", 1, "khong", "L116_2025.D38.K1", "",
     "Tối thiểu 15% tổng kinh phí thực hiện chương trình, đề án, dự án đầu tư chuyển đổi số, ứng dụng công nghệ thông tin "
     "[L116_2025.D38.K1]."),
    ("T007", "Hệ thống thông tin được chia làm mấy cấp độ và cấp cao nhất áp dụng khi nào?", "dinh_nghia", "tb", 1, "khong",
     "L116_2025.D8.K1", "",
     "5 cấp độ [L116_2025.D8.K1]. Cấp độ 5 là hệ thống có thể làm tổn hại đặc biệt nghiêm trọng tới an ninh quốc gia "
     "[L116_2025.D8.K1]."),
    ("T008", "Luật An ninh mạng mới năm 2025 bắt đầu có hiệu lực từ ngày nào?", "hieu_luc", "de", 1, "khong",
     "L116_2025.D44.K1", "", "Từ ngày 01/7/2026 [L116_2025.D44.K1]."),
    ("T009", "Luật An ninh mạng 2018 hiện nay còn được áp dụng không?", "hieu_luc", "tb", 1, "khong",
     "L116_2025.D44.K2", "L116_2025.D44.K1",
     "Không. Luật An ninh mạng số 24/2018/QH14 hết hiệu lực kể từ ngày Luật An ninh mạng 2025 có hiệu lực "
     "[L116_2025.D44.K2], tức từ ngày 01/7/2026 [L116_2025.D44.K1]."),
    ("T010", "Hệ thống đã phân loại cấp độ theo luật an toàn thông tin cũ thì nay có phải làm lại từ đầu không?",
     "hieu_luc", "kho", 1, "khong", "L116_2025.D45.K1", "",
     "Không phải xác định lại: hệ thống tiếp tục giữ cấp độ đã được xác định, nhưng trong 12 tháng kể từ ngày Luật có "
     "hiệu lực phải bảo đảm điều kiện, tiêu chuẩn, biện pháp bảo vệ tương ứng với cấp độ theo Luật mới [L116_2025.D45.K1]."),
    ("T011", "Giấy phép kinh doanh mật mã dân sự cấp theo luật cũ trước 01/7/2026 còn dùng được không?", "hieu_luc", "tb",
     1, "khong", "L116_2025.D45.K2", "",
     "Còn giá trị sử dụng đến hết thời hạn ghi trên giấy phép [L116_2025.D45.K2]."),
    ("T012", "Vị trí điện thoại và ảnh chụp thẻ căn cước của tôi có phải là dữ liệu cá nhân nhạy cảm không?",
     "dinh_nghia", "tb", 1, "khong", "ND356_2025.D4.K1.Ph; ND356_2025.D4.K1.Pi", "L91_2025.D2.K3",
     "Có. Vị trí của cá nhân được xác định qua dịch vụ định vị là dữ liệu nhạy cảm [ND356_2025.D4.K1.Ph]; hình ảnh thẻ "
     "căn cước, thẻ căn cước công dân cũng là dữ liệu nhạy cảm [ND356_2025.D4.K1.Pi]."),
    ("T013", "Tôi yêu cầu công ty áp dụng biện pháp bảo vệ dữ liệu của tôi thì họ phải phản hồi trong bao lâu?",
     "thoi_han_con_so", "tb", 1, "khong", "ND356_2025.D5.K5", "",
     "Phản hồi trong 02 ngày làm việc và thực hiện trong 15 ngày; nếu phức tạp được gia hạn tối đa 01 lần không quá "
     "15 ngày và phải thông báo lý do cho chủ thể dữ liệu [ND356_2025.D5.K5]."),
    ("T014", "Hộ kinh doanh nhỏ có bắt buộc lập hồ sơ đánh giá tác động xử lý dữ liệu cá nhân không?", "dieu_kien", "kho",
     2, "co", "L91_2025.D38.K3", "ND356_2025.D41.K2; L91_2025.D21.K1",
     "Không bắt buộc: hộ kinh doanh, doanh nghiệp siêu nhỏ không phải thực hiện Điều 21, Điều 22 và khoản 2 Điều 33, trừ "
     "trường hợp kinh doanh dịch vụ xử lý dữ liệu cá nhân, trực tiếp xử lý dữ liệu nhạy cảm hoặc xử lý dữ liệu của số "
     "lượng lớn chủ thể [L91_2025.D38.K3]. Nghị định 356 quy định chi tiết ngưỡng áp dụng [ND356_2025.D41.K2]."),
    ("T015", "Ngân hàng để lộ dữ liệu nhạy cảm của khách mà không báo trong 72 giờ thì bị phạt bao nhiêu?", "che_tai", "kho",
     2, "khong", "ND330_2026.D64.K1.Pa", "L91_2025.D23.K1",
     "Phạt tiền từ 50.000.000 đồng đến 70.000.000 đồng đối với hành vi không thông báo hoặc thông báo chậm quá 72 giờ cho "
     "cơ quan chuyên trách và chủ thể dữ liệu kể từ khi phát hiện sự cố lộ, mất dữ liệu cá nhân nhạy cảm "
     "[ND330_2026.D64.K1.Pa]."),
    ("T016", "Nền tảng chậm gỡ bài sai phạm quá một ngày sau khi công an yêu cầu thì bị phạt bao nhiêu?", "che_tai",
     "kho", 2, "khong", "ND330_2026.D29.K2.Pa", "L116_2025.D25.K2.Pb",
     "Phạt tiền từ 50.000.000 đồng đến 70.000.000 đồng [ND330_2026.D29.K2.Pa]."),
    ("T017", "Bán thông tin sức khỏe của 300 bệnh nhân cho bên khác thì bị phạt mức nào?", "che_tai", "kho", 2, "khong",
     "ND330_2026.D53.K3.Pb", "ND356_2025.D4.K1.Pd",
     "Tình trạng sức khỏe là dữ liệu cá nhân nhạy cảm [ND356_2025.D4.K1.Pd]. Mua, bán dữ liệu cá nhân nhạy cảm của từ 200 "
     "đến dưới 400 chủ thể bị phạt tiền từ 100.000.000 đồng đến 300.000.000 đồng [ND330_2026.D53.K3.Pb]."),
    ("T018", "Ngoài phạt tiền, vi phạm về an ninh mạng còn có thể bị áp dụng hình thức xử phạt bổ sung nào?", "che_tai",
     "tb", 1, "khong", "ND330_2026.D4.K2", "",
     "Tước quyền sử dụng giấy phép, chứng chỉ hành nghề hoặc đình chỉ hoạt động có thời hạn từ 01 đến 24 tháng; tịch thu "
     "tang vật, phương tiện vi phạm; trục xuất đối với người nước ngoài [ND330_2026.D4.K2]."),
    ("T019", "Hồ sơ phê duyệt cấp độ hệ thống thông tin được xử lý trong tối đa bao lâu?", "thoi_han_con_so", "de", 1,
     "khong", "ND331_2026.D24.K2", "",
     "Tối đa 07 ngày làm việc kể từ ngày nhận đủ hồ sơ hợp lệ [ND331_2026.D24.K2]."),
    ("T020", "Log hệ thống dùng cho việc điều tra phải giữ lại tối thiểu mấy tháng?", "thoi_han_con_so", "tb",
     2, "co", "ND333_2026.D20.K3", "L116_2025.D25.K2.Pb",
     "Tối thiểu 12 tháng [ND333_2026.D20.K3]."),
    ("T021", "Nhà mạng phải cung cấp thông tin định danh địa chỉ IP cho công an trong bao lâu?", "thoi_han_con_so", "tb",
     1, "khong", "ND333_2026.D23.K2.Pc", "",
     "Chậm nhất 24 giờ kể từ khi nhận được yêu cầu; trường hợp khẩn cấp liên quan an ninh quốc gia, khủng bố mạng, tấn công "
     "mạng hoặc tội phạm đặc biệt nghiêm trọng thì không quá 03 giờ [ND333_2026.D23.K2.Pc]."),
    ("T022", "Khi bị yêu cầu lưu trữ dữ liệu tại Việt Nam thì doanh nghiệp phải lưu tối thiểu bao lâu?", "thoi_han_con_so",
     "tb", 1, "khong", "ND333_2026.D20.K1", "",
     "Tối thiểu 24 tháng, tính từ khi nhận được yêu cầu lưu trữ đến khi kết thúc yêu cầu [ND333_2026.D20.K1]."),
    ("T023", "Giấy phép kinh doanh dịch vụ an ninh mạng sắp hết hạn thì xin kéo dài được mấy lần, mỗi lần bao lâu?", "dieu_kien",
     "tb", 1, "khong", "ND332_2026.D12.K1", "",
     "Được gia hạn một lần, thời gian gia hạn không quá 03 năm, nếu không vi phạm quy định; hồ sơ gửi Bộ Công an chậm nhất "
     "60 ngày trước khi giấy phép hết hạn [ND332_2026.D12.K1]."),
    ("T024", "Nộp đủ hồ sơ xin phép kinh doanh mật mã dân sự thì chờ bao lâu mới được cấp?",
     "thoi_han_con_so", "tb", 1, "khong", "ND341_2026.D5.K4", "",
     "Trong thời hạn 12 ngày kể từ ngày nhận đủ hồ sơ hợp lệ [ND341_2026.D5.K4]."),
    ("T025", "Sinh viên công nghệ muốn đăng ký vào lực lượng dự bị an ninh mạng cần đạt những yêu cầu gì?", "dieu_kien", "tb", 1,
     "khong", "ND329_2026.D8.K2", "",
     "Có phẩm chất chính trị, đạo đức, ý thức kỷ luật; không có xung đột lợi ích; có năng lực chuyên môn phù hợp; có ý thức "
     "tuân thủ quy định về bảo vệ bí mật nhà nước, bí mật công tác, bảo mật thông tin [ND329_2026.D8.K2]."),
    ("T026", "Quy chuẩn an ninh mạng cho hệ thống lưu trữ tài liệu điện tử của cơ quan Đảng, Nhà nước áp dụng từ khi nào?",
     "hieu_luc", "de", 1, "khong", "TT47_2026.D2", "",
     "Thông tư 47/2026/TT-BCA có hiệu lực từ ngày 01/7/2026 [TT47_2026.D2]."),
    ("T027", "Theo Nghị định 13/2023 thì doanh nghiệp làm lộ dữ liệu phải báo trong bao lâu?", "hieu_luc", "kho", 1,
     "khong", "ND356_2025.D42.K2", "ND356_2025.D42.K1; L91_2025.D23.K1",
     "Nghị định 13/2023/NĐ-CP đã hết hiệu lực từ ngày 01/01/2026 [ND356_2025.D42.K2][ND356_2025.D42.K1]. Theo quy định "
     "hiện hành, phải thông báo cho cơ quan chuyên trách chậm nhất 72 giờ kể từ khi phát hiện vi phạm có thể gây tổn hại "
     "[L91_2025.D23.K1]."),
    ("T028", "Thủ tục đăng ký kết hôn có yếu tố nước ngoài cần những giấy tờ gì?", "ngoai_pham_vi", "de", 0, "khong",
     "", "", "Không tìm thấy căn cứ trong phạm vi văn bản của hệ thống."),
    ("T029", "Doanh nghiệp cung cấp dịch vụ Internet tại Việt Nam phải làm gì khi Bộ Công an yêu cầu cung cấp thông tin "
             "và gỡ thông tin?", "quyen_nghia_vu", "kho", 2, "co", "L116_2025.D41.K7",
     "L116_2025.D25.K2.Pa; L116_2025.D25.K2.Pb",
     "Doanh nghiệp phải thực hiện trách nhiệm tại Điều 41 và khoản 2, khoản 3 Điều 25 Luật An ninh mạng [L116_2025.D41.K7]: "
     "cung cấp thông tin người dùng chậm nhất 24 giờ, khẩn cấp chậm nhất 03 giờ [L116_2025.D25.K2.Pa]; ngăn chặn, xóa bỏ "
     "thông tin vi phạm chậm nhất 24 giờ, khẩn cấp chậm nhất 06 giờ [L116_2025.D25.K2.Pb]."),
]


def main():
    out = ROOT / "data" / "qa" / "qa_thu.xlsx"
    ws0 = load_workbook(ROOT / "data" / "qa" / "qa_mau.xlsx").worksheets[0]
    rows = list(ws0.iter_rows(values_only=True))
    head0 = [str(h) for h in rows[0]]
    wb = Workbook()
    ws = wb.active
    ws.title = "QA"
    ws.append(HEAD)
    for r in rows[1:]:
        d = dict(zip(head0, r))
        if not d.get("qid"):
            continue
        if d["qid"] == "Q001":
            d["can_cu_bo_tro"] = "ND356_2025.D4.K1"
            d["ghi_chu"] = ((d.get("ghi_chu") or "") + " | ban thu: them can cu bo tro ND356_2025.D4.K1 (corpus da co ND 356)").strip(" |")
        ws.append([d.get(h) for h in HEAD])
    for q in MOI:
        qid, cau, loai, kho, buoc, dothi, chinh, botro, tl = q
        ws.append([qid, cau, loai, kho, buoc, dothi, chinh, botro, tl, NGAY, TAC_GIA, None, "nhap",
                   "ban thu - chua duyet, khong dung lam test", "llm_goi_y"])
    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)
    print(f"Da ghi {out.relative_to(ROOT)}: {len(rows) - 1} cau mau + {len(MOI)} cau moi")


if __name__ == "__main__":
    main()
