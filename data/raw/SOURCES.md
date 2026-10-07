# SOURCES – nguồn của từng file trong data/raw/

Quy ước Chương 5: `<doc_id>__text_<nguon>.docx` là **BẢN LÀM VIỆC** (bản text từ nguồn tra cứu), `<doc_id>.pdf` là **BẢN THAM CHIẾU** (bản quét văn bản gốc) dùng để đối chiếu ở Chương 6 (`docs/ch06/`). PDF nặng nên không nằm trong gói zip: chạy `python src/nap_pdf.py <thư mục PDF>` để đưa vào và kiểm mã băm.

## L91_2025__text_tvpl.docx
- Văn bản: Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15
- Vai trò: BẢN LÀM VIỆC (bản text từ thuvienphapluat.vn, định dạng .docx)
- Lấy từ: bộ file .docx nhóm gửi ngày 2026-09-30, `Data_docx/91_2025_QH15_625628.docx` (bản nhóm lưu trên Drive, link ở cột ghi_chu của bảng kiểm kê)
- So với file dùng ở bản rc3 (`unz/luật data/Luật Bảo vệ dữ liệu cá nhân/91_2025_QH15_625628.docx`, SHA-256 `9e1441434751da6c…`): Giống từng byte file dùng ở bản rc3
- URL bản text: https://thuvienphapluat.vn/van-ban/Bo-may-hanh-chinh/Luat-Bao-ve-du-lieu-ca-nhan-2025-so-91-2025-QH15-625628.aspx
- SHA-256 bản text: `9e1441434751da6cefa1f9d0178c5a4210806835007763a07f9d2042104a908b`
- Bản tham chiếu: `L91_2025.pdf` – PDF bản quét văn bản gốc do nhóm tải (tên file là mã văn bản 625628 của thuvienphapluat.vn); chưa phải PDF ký số trên Cổng TTĐT Chính phủ. File nhóm gửi: `Data_docx/625628.pdf`, SHA-256 `e03832ae41461df8274afbf935b91417278799689ec685ef1a53694e3293ec0f`
- URL PDF ký số trên Cổng TTĐT Chính phủ (theo bảng kiểm kê, chưa tải được): https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/7/91qh.signed.pdf
- Người tải / ngày: (nhóm điền) / (nhóm điền)
- Đối chiếu với bản tham chiếu: ĐÃ (Chương 6) – biên bản `docs/ch06/doi_chieu_L91_2025.md`

## L116_2025__text_tvpl.docx
- Văn bản: Luật An ninh mạng số 116/2025/QH15
- Vai trò: BẢN LÀM VIỆC (bản text từ thuvienphapluat.vn, định dạng .docx)
- Lấy từ: bộ file .docx nhóm gửi ngày 2026-09-30, `Data_docx/116_2025_QH15_666020.docx` (bản nhóm lưu trên Drive, link ở cột ghi_chu của bảng kiểm kê)
- So với file dùng ở bản rc3 (`unz/luật data/Luật An ninh mạng/116_2025_QH15_666020.docx`, SHA-256 `7f87b589e76bbdc3…`): Giống từng byte file dùng ở bản rc3
- URL bản text: https://thuvienphapluat.vn/van-ban/Cong-nghe-thong-tin/Luat-An-ninh-mang-2025-so-116-2025-QH15-666020.aspx
- SHA-256 bản text: `7f87b589e76bbdc30a0744e428df5308c1644895997f8f6c34ebdb5abb0f2df2`
- Bản tham chiếu: `L116_2025.pdf` – PDF bản quét văn bản gốc do nhóm tải (tên file là mã văn bản 666020 của thuvienphapluat.vn); chưa phải PDF ký số trên Cổng TTĐT Chính phủ. File nhóm gửi: `Data_docx/666020.pdf`, SHA-256 `471cb10760f1e686a6ea224f5194f5672e928ff29df3c070f06eb28c873f0b25`
- URL PDF ký số trên Cổng TTĐT Chính phủ (theo bảng kiểm kê, chưa tải được): https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/01/luat116-2025.pdf
- Người tải / ngày: (nhóm điền) / (nhóm điền)
- Đối chiếu với bản tham chiếu: ĐÃ (Chương 6) – biên bản `docs/ch06/doi_chieu_L116_2025.md`

## ND356_2025__text_tvpl.docx
- Văn bản: Nghị định số 356/2025/NĐ-CP quy định chi tiết một số điều và biện pháp thi hành Luật Bảo vệ dữ liệu cá nhân
- Vai trò: BẢN LÀM VIỆC (bản text từ thuvienphapluat.vn, định dạng .docx)
- Lấy từ: bộ file .docx nhóm gửi ngày 2026-09-30, `Data_docx/356_2025_ND-CP_m_687428.docx` (bản nhóm lưu trên Drive, link ở cột ghi_chu của bảng kiểm kê)
- So với file dùng ở bản rc3 (`unz/luật data/Luật Bảo vệ dữ liệu cá nhân/356_2025_ND-CP_m_687428.docx`, SHA-256 `837d7fd573757b35…`): Phần thân văn bản giống bản rc3; nhóm đã xoá Phụ lục (danh mục hồ sơ và biểu mẫu) khỏi file (mẫu biểu, vốn không vào corpus)
- URL bản text: https://thuvienphapluat.vn/van-ban/Quyen-dan-su/Nghi-dinh-356-2025-ND-CP-huong-dan-Luat-Bao-ve-du-lieu-ca-nhan-687428.aspx
- SHA-256 bản text: `3036ff1bf38c7a58529678ff2312a7dc346ce4f8e11073773bd593b60d884872`
- Bản tham chiếu: `ND356_2025.pdf` – PDF bản quét văn bản gốc do nhóm tải (tên file là mã văn bản 687428 của thuvienphapluat.vn); chưa phải PDF ký số trên Cổng TTĐT Chính phủ. File nhóm gửi: `Data_docx/687428.pdf`, SHA-256 `3bec96d557f4d4f3880a22101273902b9a9ca2ef1e559b6dd7cba7d630fff26d`
- URL PDF ký số trên Cổng TTĐT Chính phủ (theo bảng kiểm kê, chưa tải được): https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/01/356-nd.signed.pdf
- Người tải / ngày: (nhóm điền) / (nhóm điền)
- Đối chiếu với bản tham chiếu: ĐÃ (Chương 6) – biên bản `docs/ch06/doi_chieu_ND356_2025.md`

## ND330_2026__text_tvpl.docx
- Văn bản: Nghị định số 330/2026/NĐ-CP quy định xử phạt vi phạm hành chính trong lĩnh vực an ninh mạng và bảo vệ dữ liệu cá nhân
- Vai trò: BẢN LÀM VIỆC (bản text từ thuvienphapluat.vn, định dạng .docx)
- Lấy từ: bộ file .docx nhóm gửi ngày 2026-09-30, `Data_docx/330_2026_ND-CP_m_711716.docx` (bản nhóm lưu trên Drive, link ở cột ghi_chu của bảng kiểm kê)
- So với file dùng ở bản rc3 (`unz/luật data/Luật An ninh mạng/330_2026_ND-CP_m_711716.docx`, SHA-256 `f9629af9ed404e4b…`): Giống từng byte file dùng ở bản rc3
- URL bản text: https://thuvienphapluat.vn/van-ban/Cong-nghe-thong-tin/Nghi-dinh-330-2026-ND-CP-xu-phat-vi-pham-hanh-chinh-linh-vuc-an-ninh-mang-711716.aspx
- SHA-256 bản text: `f9629af9ed404e4be3ee760394ae2ecae2caf065aa98d9e19168702ead1d883c`
- Bản tham chiếu: `ND330_2026.pdf` – PDF bản quét văn bản gốc do nhóm tải (tên file là mã văn bản 711716 của thuvienphapluat.vn); chưa phải PDF ký số trên Cổng TTĐT Chính phủ. File nhóm gửi: `Data_docx/711716.pdf`, SHA-256 `564927d9241f69cf967df38794e8b3e7ff9ab0f493835b5a12e45f9277b26e1b`
- URL PDF ký số trên Cổng TTĐT Chính phủ (theo bảng kiểm kê, chưa tải được): https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/8/330_2026_nd-cp_19082026-signed.signed.pdf
- Người tải / ngày: (nhóm điền) / (nhóm điền)
- Đối chiếu với bản tham chiếu: ĐÃ (Chương 6) – biên bản `docs/ch06/doi_chieu_ND330_2026.md`

## ND333_2026__text_tvpl.docx
- Văn bản: Nghị định số 333/2026/NĐ-CP quy định chi tiết một số điều và biện pháp thi hành Luật An ninh mạng
- Vai trò: BẢN LÀM VIỆC (bản text từ thuvienphapluat.vn, định dạng .docx)
- Lấy từ: bộ file .docx nhóm gửi ngày 2026-09-30, `Data_docx/333_2026_ND-CP_m_721117.docx` (bản nhóm lưu trên Drive, link ở cột ghi_chu của bảng kiểm kê)
- So với file dùng ở bản rc3 (`unz/luật data/Luật An ninh mạng/333_2026_ND-CP_m_721117.docx`, SHA-256 `c5a44e75f0a22bff…`): Phần thân văn bản giống bản rc3; nhóm đã xoá Phụ lục (mẫu số 01–03) khỏi file (mẫu biểu, vốn không vào corpus)
- URL bản text: https://thuvienphapluat.vn/van-ban/Cong-nghe-thong-tin/Nghi-dinh-333-2026-ND-CP-huong-dan-Luat-An-ninh-mang-721117.aspx
- SHA-256 bản text: `b5dda15c8422f61dd9d023c6dce7a1b8abe444fbe6329820314b3079229338fb`
- Bản tham chiếu: `ND333_2026.pdf` – PDF bản quét văn bản gốc do nhóm tải (tên file là mã văn bản 721117 của thuvienphapluat.vn); chưa phải PDF ký số trên Cổng TTĐT Chính phủ. File nhóm gửi: `Data_docx/721117.pdf`, SHA-256 `739a10112e898c7d877d4b15e13dd9cf65f9d5abf3895704ac2c551e9775b5ce`
- URL PDF ký số trên Cổng TTĐT Chính phủ (theo bảng kiểm kê, chưa tải được): https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/8/333_2026_nd-cp_19082026-signed.signed.pdf
- Người tải / ngày: (nhóm điền) / (nhóm điền)
- Đối chiếu với bản tham chiếu: ĐÃ (Chương 6) – biên bản `docs/ch06/doi_chieu_ND333_2026.md`

## ND331_2026__text_tvpl.docx
- Văn bản: Nghị định số 331/2026/NĐ-CP về bảo vệ an ninh mạng đối với hệ thống thông tin
- Vai trò: BẢN LÀM VIỆC (bản text từ thuvienphapluat.vn, định dạng .docx)
- Lấy từ: bộ file .docx nhóm gửi ngày 2026-09-30, `Data_docx/331_2026_ND-CP_m_721115.docx` (bản nhóm lưu trên Drive, link ở cột ghi_chu của bảng kiểm kê)
- So với file dùng ở bản rc3 (`unz/luật data/Luật An ninh mạng/331_2026_ND-CP_m_721115.docx`, SHA-256 `519ad24a2de80a48…`): Phần thân văn bản giống bản rc3; nhóm đã xoá Phụ lục (mẫu văn bản xác định cấp độ) khỏi file (mẫu biểu, vốn không vào corpus)
- URL bản text: https://thuvienphapluat.vn/van-ban/Cong-nghe-thong-tin/Nghi-dinh-331-2026-ND-CP-bao-ve-an-ninh-mang-doi-voi-he-thong-thong-tin-721115.aspx
- SHA-256 bản text: `a28395613f104c6498cff22ce0f1c1d59fd69e699a8ca44d84868e3f64c61e2e`
- Bản tham chiếu: `ND331_2026.pdf` – PDF bản quét văn bản gốc do nhóm tải (tên file là mã văn bản 721115 của thuvienphapluat.vn); chưa phải PDF ký số trên Cổng TTĐT Chính phủ. File nhóm gửi: `Data_docx/721115.pdf`, SHA-256 `4ddb95b5f5d0a32fd1b4989a4a87292782c3b81516d0f5af65547460258bf362`
- URL PDF ký số trên Cổng TTĐT Chính phủ (theo bảng kiểm kê, chưa tải được): https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/8/331_2026_nd-cp_19082026-signed.signed.pdf
- Người tải / ngày: (nhóm điền) / (nhóm điền)
- Đối chiếu với bản tham chiếu: ĐÃ (Chương 6) – biên bản `docs/ch06/doi_chieu_ND331_2026.md`

## ND332_2026__text_tvpl.docx
- Văn bản: Nghị định số 332/2026/NĐ-CP quy định về hoạt động kinh doanh sản phẩm, dịch vụ an ninh mạng
- Vai trò: BẢN LÀM VIỆC (bản text từ thuvienphapluat.vn, định dạng .docx)
- Lấy từ: bộ file .docx nhóm gửi ngày 2026-09-30, `Data_docx/332_2026_ND-CP_721056.docx` (bản nhóm lưu trên Drive, link ở cột ghi_chu của bảng kiểm kê)
- So với file dùng ở bản rc3 (`unz/luật data/bên liên quan/an ninh mạng/Văn bản liên quan cùng nội dung/7/332_2026_ND-CP_721056.docx`, SHA-256 `b19928deb3d11700…`): Nội dung giống bản rc3 (chỉ khác mã băm do file được lưu lại)
- URL bản text: https://thuvienphapluat.vn/van-ban/Cong-nghe-thong-tin/Nghi-dinh-332-2026-ND-CP-kinh-doanh-san-pham-dich-vu-an-ninh-mang-721056.aspx
- SHA-256 bản text: `888be89a90aef0586eb5dcfd5471e30bbb69639a07d6ee27c742bdb368f772d4`
- Bản tham chiếu: `ND332_2026.pdf` – PDF bản quét văn bản gốc do nhóm tải (tên file là mã văn bản 721056 của thuvienphapluat.vn); chưa phải PDF ký số trên Cổng TTĐT Chính phủ. File nhóm gửi: `Data_docx/721056.pdf`, SHA-256 `154649cf0dab75d57fa2aa0a6ee2d5fe42b217dc014d61da7721a0f37f21ed9a`
- URL PDF ký số trên Cổng TTĐT Chính phủ (theo bảng kiểm kê, chưa tải được): https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/8/332_2026_nd-cp_19082026-signed.signed.pdf
- Người tải / ngày: (nhóm điền) / (nhóm điền)
- Đối chiếu với bản tham chiếu: ĐÃ (Chương 6) – biên bản `docs/ch06/doi_chieu_ND332_2026.md`

## ND329_2026__text_tvpl.docx
- Văn bản: Nghị định số 329/2026/NĐ-CP quy định về lực lượng bảo vệ an ninh mạng
- Vai trò: BẢN LÀM VIỆC (bản text từ thuvienphapluat.vn, định dạng .docx)
- Lấy từ: bộ file .docx nhóm gửi ngày 2026-09-30, `Data_docx/329_2026_ND-CP_720888.docx` (bản nhóm lưu trên Drive, link ở cột ghi_chu của bảng kiểm kê)
- So với file dùng ở bản rc3 (`unz/luật data/bên liên quan/an ninh mạng/Văn bản liên quan cùng nội dung/7/329_2026_ND-CP_720888.docx`, SHA-256 `321a22d4ed97d59d…`): Nội dung giống bản rc3 (chỉ khác mã băm do file được lưu lại)
- URL bản text: https://thuvienphapluat.vn/van-ban/Cong-nghe-thong-tin/Nghi-dinh-329-2026-ND-CP-quy-dinh-luc-luong-bao-ve-an-ninh-mang-720888.aspx
- SHA-256 bản text: `bc09b773478c24f1e73c5a577e089c9f91d34085cefe5145a504cdadd315d5d8`
- Bản tham chiếu: `ND329_2026.pdf` – PDF bản quét văn bản gốc do nhóm tải (tên file là mã văn bản 720888 của thuvienphapluat.vn); chưa phải PDF ký số trên Cổng TTĐT Chính phủ. File nhóm gửi: `Data_docx/720888.pdf`, SHA-256 `3c9d04fb6eadf00d638b502eb549fe3da271b2537e0a460065413385b1a68157`
- URL PDF ký số trên Cổng TTĐT Chính phủ (theo bảng kiểm kê, chưa tải được): https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/8/329_2026_nd-cp_19082026-signed.signed.pdf
- Người tải / ngày: (nhóm điền) / (nhóm điền)
- Đối chiếu với bản tham chiếu: ĐÃ (Chương 6) – biên bản `docs/ch06/doi_chieu_ND329_2026.md`

## ND341_2026__text_tvpl.docx
- Văn bản: Nghị định số 341/2026/NĐ-CP quy định chi tiết một số điều và biện pháp thi hành Luật An ninh mạng về hoạt động mật mã dân sự
- Vai trò: BẢN LÀM VIỆC (bản text từ thuvienphapluat.vn, định dạng .docx)
- Lấy từ: bộ file .docx nhóm gửi ngày 2026-09-30, `Data_docx/341_2026_ND-CP_723218.docx` (bản nhóm lưu trên Drive, link ở cột ghi_chu của bảng kiểm kê)
- So với file dùng ở bản rc3 (`unz/luật data/Luật An ninh mạng/341_2026_ND-CP_723218.docx`, SHA-256 `bfd5cacc4d927e48…`): Phần thân văn bản giống bản rc3; nhóm đã xoá Phụ lục III (mẫu hồ sơ, thủ tục cấp phép – mẫu biểu, vốn không vào corpus) khỏi file; Phụ lục I, II (danh mục) còn giữ
- URL bản text: https://thuvienphapluat.vn/van-ban/Cong-nghe-thong-tin/Nghi-dinh-341-2026-ND-CP-huong-dan-Luat-An-ninh-mang-ve-hoat-dong-mat-ma-dan-su-723218.aspx
- SHA-256 bản text: `8e53a49751f73857f1d78836278104169d50c7f1022808e615554e047253f099`
- Bản tham chiếu: `ND341_2026.pdf` – PDF bản quét văn bản gốc do nhóm tải (tên file là mã văn bản 723218 của thuvienphapluat.vn); chưa phải PDF ký số trên Cổng TTĐT Chính phủ. File nhóm gửi: `Data_docx/723218.pdf`, SHA-256 `8159223f57bebe0b7a814c0631781cd74922e1bd9e96829c2984a110981cf5b9`
- URL PDF ký số trên Cổng TTĐT Chính phủ (theo bảng kiểm kê, chưa tải được): https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/9/341_2026_nd-cp_01092026-signed.signed.pdf
- Người tải / ngày: (nhóm điền) / (nhóm điền)
- Đối chiếu với bản tham chiếu: ĐÃ (Chương 6) – biên bản `docs/ch06/doi_chieu_ND341_2026.md`

## ND343_2026__text_tvpl.docx
- Văn bản: Nghị định số 343/2026/NĐ-CP quy định chi tiết một số điều của Luật An ninh mạng thuộc phạm vi quản lý của Bộ Quốc phòng và ngăn chặn xung đột thông tin trên không gian mạng
- Vai trò: BẢN LÀM VIỆC (bản text từ thuvienphapluat.vn, định dạng .docx)
- Lấy từ: bộ file .docx nhóm gửi ngày 2026-09-30, `Data_docx/343_2026_ND-CP_723674.docx` (bản nhóm lưu trên Drive, link ở cột ghi_chu của bảng kiểm kê)
- So với file dùng ở bản rc3 (`unz/luật data/bên liên quan/an ninh mạng/Văn bản liên quan cùng nội dung/13/343_2026_ND-CP_723674.docx`, SHA-256 `1d9758d1aa011c2a…`): Nội dung giống bản rc3 (chỉ khác mã băm do file được lưu lại)
- URL bản text: https://thuvienphapluat.vn/van-ban/Cong-nghe-thong-tin/Nghi-dinh-343-2026-ND-CP-huong-dan-Luat-An-ninh-mang-723674.aspx
- SHA-256 bản text: `6482f80c0f813370c7b059a2145a00e7cf6c74da49e32c2a1030ca4b749ff2af`
- Bản tham chiếu: `ND343_2026.pdf` – PDF bản quét văn bản gốc do nhóm tải (tên file là mã văn bản 723674 của thuvienphapluat.vn); chưa phải PDF ký số trên Cổng TTĐT Chính phủ. File nhóm gửi: `Data_docx/723674.pdf`, SHA-256 `18241dfa5eb8119c26a2a1dcc2a191be2607d2b4237c46d9c16ff28e8e0f2db9`
- URL PDF ký số trên Cổng TTĐT Chính phủ (theo bảng kiểm kê, chưa tải được): https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/9/343_2026_nd-cp_03092026-signed.signed.pdf
- Người tải / ngày: (nhóm điền) / (nhóm điền)
- Đối chiếu với bản tham chiếu: ĐÃ (Chương 6) – biên bản `docs/ch06/doi_chieu_ND343_2026.md`

## ND327_2026__text_tvpl.docx
- Văn bản: Nghị định số 327/2026/NĐ-CP quy định về phòng ngừa, xử lý thông tin và hành vi sử dụng công nghệ thông tin, mạng máy tính, mạng viễn thông, phương tiện điện tử xâm phạm an ninh quốc gia, trật tự, an toàn xã hội trên không gian mạng
- Vai trò: BẢN LÀM VIỆC (bản text từ thuvienphapluat.vn, định dạng .docx)
- Lấy từ: bộ file .docx nhóm gửi ngày 2026-09-30, `Data_docx/327_2026_ND-CP_721110.docx` (bản nhóm lưu trên Drive, link ở cột ghi_chu của bảng kiểm kê)
- So với file dùng ở bản rc3 (`unz/luật data/bên liên quan/an ninh mạng/Văn bản được hướng dẫn/5/327_2026_ND-CP_721110.docx`, SHA-256 `3f90023c03b0651a…`): Nội dung giống bản rc3 (chỉ khác mã băm do file được lưu lại)
- URL bản text: https://thuvienphapluat.vn/van-ban/Cong-nghe-thong-tin/Nghi-dinh-327-2026-ND-CP-phong-ngua-phuong-tien-dien-tu-xam-pham-an-ninh-quoc-gia-721110.aspx
- SHA-256 bản text: `a243b858abb6218eff14c594bfa41eb923a150d3226abbfc2689c2be11d3ca61`
- Bản tham chiếu: `ND327_2026.pdf` – PDF bản quét văn bản gốc do nhóm tải (tên file là mã văn bản 721110 của thuvienphapluat.vn); chưa phải PDF ký số trên Cổng TTĐT Chính phủ. File nhóm gửi: `Data_docx/721110.pdf`, SHA-256 `bde016bd6aad448779c0d6402c9c430e8c9d28eace1cb2236c401bb8fb135aaf`
- URL PDF ký số trên Cổng TTĐT Chính phủ (theo bảng kiểm kê, chưa tải được): https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/8/327_2026_nd-cp_19082026-signed.signed.pdf
- Người tải / ngày: (nhóm điền) / (nhóm điền)
- Đối chiếu với bản tham chiếu: ĐÃ (Chương 6) – biên bản `docs/ch06/doi_chieu_ND327_2026.md`

## TT47_2026__text_tvpl.docx
- Văn bản: Thông tư số 47/2026/TT-BCA ban hành quy chuẩn kỹ thuật quốc gia về an ninh mạng cho hệ thống thông tin lưu trữ tài liệu điện tử trong các cơ quan Đảng, Nhà nước
- Vai trò: BẢN LÀM VIỆC (bản text từ thuvienphapluat.vn, định dạng .docx)
- Lấy từ: bộ file .docx nhóm gửi ngày 2026-09-30, `Data_docx/47_2026_TT-BCA_705214.docx` (bản nhóm lưu trên Drive, link ở cột ghi_chu của bảng kiểm kê)
- So với file dùng ở bản rc3 (`unz/luật data/thông tư an ninh mạng/47_2026_TT-BCA_705214.docx`, SHA-256 `990f30c0e41a9159…`): Nội dung giống bản rc3 (chỉ khác mã băm do file được lưu lại)
- URL bản text: https://thuvienphapluat.vn/van-ban/Cong-nghe-thong-tin/Thong-tu-47-2026-TT-BCA-Quy-chuan-quoc-gia-an-ninh-mang-cho-he-thong-luu-tru-tai-lieu-dien-tu-705214.aspx
- SHA-256 bản text: `0dd0e4da259ce63e5fc526a725929240b62138cc0befc6d17a6d17c7c884dafb`
- Bản tham chiếu: `TT47_2026.pdf` – PDF bản quét văn bản gốc do nhóm tải (tên file là mã văn bản 705214 của thuvienphapluat.vn); chưa phải PDF ký số trên Cổng TTĐT Chính phủ. File nhóm gửi: `Data_docx/705214.pdf`, SHA-256 `4fc1088780044e06dca637362cc111285457d248a3abab974b7a041fc36f6a11`
- URL PDF ký số trên Cổng TTĐT Chính phủ (theo bảng kiểm kê, chưa tải được): https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/4/47-bca.pdf
- Người tải / ngày: (nhóm điền) / (nhóm điền)
- Đối chiếu với bản tham chiếu: ĐÃ (Chương 6) – biên bản `docs/ch06/doi_chieu_TT47_2026.md`
