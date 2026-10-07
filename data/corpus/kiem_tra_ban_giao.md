# Kiểm tra bàn giao corpus (độc lập với parse_legal.py)

Chạy: `python src/kiem_tra_ban_giao.py`. Đọc file .docx gốc bằng zipfile + XML (không dùng bộ trích xuất của parser), tự duyệt bản xem dạng cây `data/xem_cay/corpus_cay.json`.

- **Thứ bậc**: Phần > Chương > Mục > Tiểu mục > Điều > Khoản > Điểm; cấp con luôn thấp hơn cấp cha.
- **Thứ tự**: số liên tục, không nhảy, không lặp (Điều 1..N trên cả văn bản; Điểm a, b, c, d, đ, e…).
- **Số Điều** bằng `expected_articles` trong bảng kiểm kê.
- **Cây = phẳng**: bản xem `corpus_cay.json` và `units.jsonl` cùng mã, thứ tự, cấp, số, tên, nội dung, cha.
- **Nguyên văn**: tên và nội dung của mọi đơn vị có nguyên văn trong file gốc (sau chuẩn hoá `text_norm` và các dòng sửa trong `data/corrections/`).
- **Định dạng** (theo GVHD): corpus chính thức là **một** `units.jsonl` + **một** `documents.json`; `data/corpus` không có file tách theo từng văn bản; văn bản nào có toàn văn thì có đơn vị trong `units.jsonl`.
- **Metadata**: quan hệ thay thế/hướng dẫn khai báo hai chiều, không trỏ ra ngoài `documents.json`; văn bản lớp lịch sử có `status = het_hieu_luc` và ngày hết hiệu lực. Kết quả 6–7: ĐẠT (16 văn bản trong documents.json, 4 văn bản lịch sử chỉ có metadata).

| Văn bản | Phần | Chương | Mục | Tiểu mục | Điều | Điều (kiểm kê) | Khoản | Điểm | Tổng đơn vị | Nguyên văn | Dòng sửa | Mã băm | Kết quả |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L91_2025 | 0 | 5 | 2 | 0 | 39 | 39 | 170 | 119 | 335 | 338/338 | 0 | OK | ĐẠT |
| L116_2025 | 0 | 8 | 0 | 0 | 45 | 45 | 207 | 282 | 542 | 543/543 | 3 | OK | ĐẠT |
| ND356_2025 | 0 | 5 | 0 | 0 | 42 | 42 | 195 | 182 | 424 | 427/427 | 0 | OK | ĐẠT |
| ND330_2026 | 0 | 4 | 6 | 0 | 82 | 82 | 344 | 910 | 1346 | 1348/1348 | 0 | OK | ĐẠT |
| ND333_2026 | 0 | 6 | 0 | 0 | 32 | 32 | 150 | 221 | 409 | 413/413 | 0 | OK | ĐẠT |
| ND331_2026 | 0 | 6 | 0 | 0 | 40 | 40 | 149 | 171 | 366 | 379/379 | 0 | OK | ĐẠT |
| ND332_2026 | 0 | 4 | 0 | 0 | 22 | 22 | 82 | 80 | 188 | 195/195 | 0 | OK | ĐẠT |
| ND329_2026 | 0 | 4 | 0 | 0 | 21 | 21 | 96 | 89 | 210 | 213/213 | 0 | OK | ĐẠT |
| ND341_2026 | 0 | 5 | 0 | 0 | 19 | 19 | 46 | 45 | 115 | 121/121 | 0 | OK | ĐẠT |
| ND343_2026 | 0 | 5 | 8 | 0 | 50 | 50 | 163 | 135 | 361 | 366/366 | 1 | OK | ĐẠT |
| ND327_2026 | 0 | 5 | 0 | 0 | 16 | 16 | 76 | 89 | 186 | 191/191 | 0 | OK | ĐẠT |
| TT47_2026 | 0 | 0 | 0 | 0 | 3 | 3 | 2 | 0 | 5 | 6/6 | 0 | OK | ĐẠT |
| **Tổng** | 0 | 57 | 16 | 0 | 411 | | 1680 | 2323 | 4487 | 4540/4540 | 4 | | ĐẠT |

## Lỗi

Không có lỗi.
