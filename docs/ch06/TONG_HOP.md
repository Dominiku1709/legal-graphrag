# Chương 6 – Tổng hợp đối chiếu bản text với bản gốc (PDF)

| Văn bản | Trang PDF | Ảnh quét (dpi) | Lớp chữ | CER | WER | Chỗ lệch | ocr_sai | trinh_bay | text_sai | khong_ro | Chưa KL | Dòng sửa |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [L116_2025](doi_chieu_L116_2025.md) | 37 | 300 | khong | 0.0091 | 0.0362 | 612 | 589 | 20 | 3 | 0 | 0 | 3 |
| [L91_2025](doi_chieu_L91_2025.md) | 23 | 200 | khong | 0.0121 | 0.0447 | 454 | 440 | 14 | 0 | 0 | 0 | 0 |
| [ND327_2026](doi_chieu_ND327_2026.md) | 20 | 300 | khong | 0.0084 | 0.0343 | 271 | 261 | 10 | 0 | 0 | 0 | 0 |
| [ND329_2026](doi_chieu_ND329_2026.md) | 20 | 110 | khong | 0.0125 | 0.0503 | 422 | 413 | 9 | 0 | 0 | 0 | 0 |
| [ND330_2026](doi_chieu_ND330_2026.md) | 104 | 130 | khong | 0.0114 | 0.0429 | 1693 | 1653 | 40 | 0 | 0 | 0 | 0 |
| [ND331_2026](doi_chieu_ND331_2026.md) | 44 | 300 | khong | 0.0081 | 0.0308 | 371 | 362 | 9 | 0 | 0 | 0 | 0 |
| [ND332_2026](doi_chieu_ND332_2026.md) | 53 | 200 | khong | 0.0071 | 0.0265 | 183 | 173 | 10 | 0 | 0 | 0 | 0 |
| [ND333_2026](doi_chieu_ND333_2026.md) | 39 | 300 | khong | 0.0082 | 0.0340 | 500 | 487 | 13 | 0 | 0 | 0 | 0 |
| [ND341_2026](doi_chieu_ND341_2026.md) | 35 | 200 | khong | 0.0077 | 0.0314 | 146 | 142 | 4 | 0 | 0 | 0 | 0 |
| [ND343_2026](doi_chieu_ND343_2026.md) | 29 | 200 | khong | 0.0084 | 0.0349 | 392 | 375 | 16 | 1 | 0 | 0 | 1 |
| [ND356_2025](doi_chieu_ND356_2025.md) | 71 | 200 | khong | 0.0119 | 0.0423 | 531 | 512 | 19 | 0 | 0 | 0 | 0 |
| [TT47_2026](doi_chieu_TT47_2026.md) | 47 | 110 | mot_phan | 0.0130 | 0.0267 | 5 | 4 | 1 | 0 | 0 | 0 | 0 |
| **Tổng** | 522 | | | | | 5580 | 5411 | 165 | 4 | 0 | 0 | 4 |

## Bản text sai so với bản gốc (đã sửa qua `data/corrections/`)

- **L116_2025**, trang PDF 17: bản text `c)` – chữ in KHÁC bản text – bản gốc in 'e)' (khoản 4 Điều 15) – đã có dòng sửa trong data/corrections/L116_2025.csv
- **L116_2025**, trang PDF 29: bản text `c)` – chữ in KHÁC bản text – bản gốc in 'e)' (khoản 1 Điều 36) – đã có dòng sửa trong data/corrections/L116_2025.csv
- **L116_2025**, trang PDF 34: bản text `90/2017/QH14,` – chữ in KHÁC bản text – bản gốc in 'Luật số 09/2017/QH14' (khoản 3 Điều 43) – đã thêm dòng sửa vào data/corrections/L116_2025.csv
- **ND343_2026**, trang PDF 15: bản text `BAO` – chữ in KHÁC bản text – bản gốc in 'BẢO ĐẢM' ở tên Mục 3 (trang 15) – đã thêm dòng sửa data/corrections/ND343_2026.csv

## Lỗi đánh máy của chính bản gốc (báo GVHD, corpus giữ theo bản text)

- **ND331_2026**, trang PDF 12: bản gốc in sai 'xây dựollollng' (lỗi đánh máy của chính bản gốc – LỖI ĐÁNH MÁY CỦA BẢN GỐC); bản text đã ghi đúng 'xây dựng' nên giữ bản text, không sửa corpus; báo GVHD

Cấu hình OCR:

- **Lần 1** (`data/interim/ocr/`): `ocr_pdf.py --dpi 300 --psm 4`, Tesseract 5, mô hình `vie` tessdata_fast (gói hệ thống).
- **Lần 2** (`data/interim/ocr2/`): `ocr_pdf.py --dpi 300 --psm 4 --denoise --tessdata <tessdata_best_int>`.
- **Đọc lại từng vùng chữ** (`soat_anh.py`): cắt đúng vùng chữ lệch, phóng to ×2/×3 (có/không nhị phân hoá), `--psm 7`, 3 động cơ: legacy `--oem 0`, LSTM best_int, LSTM fast.
- Mọi trang được dựng ở 300 dpi. Độ phân giải ảnh quét gốc của từng văn bản ghi ở bảng dưới/biên bản: bản quét 110–130 dpi (ND329, ND330, TT47) chữ nhỏ dễ mất dấu nên OCR lệch nhiều hơn, vì vậy mọi chỗ lệch đều được đọc lại hoặc soát ảnh, không kết luận chỉ dựa trên một lần OCR.

Quy tắc kết luận (theo Chương 6):

- `ocr_sai` khi **ít nhất một** lần OCR khác (toàn trang lần 2, hoặc đọc lại riêng vùng chữ) đọc ra **đúng nguyên văn** bản text ở chỗ đó: chữ in rõ đúng như bản text. Nếu bản text sai thì khó có lần OCR nào tình cờ đọc ra đúng chuỗi sai đó.
- Mọi chỗ còn lại được **soát bằng mắt** trên ảnh cắt từ PDF (`soat_anh.py`), ghi kết luận vào `ket_luan_soat.csv`.
- Chỉ khác chữ hoa/thường: `trinh_bay`, không sửa (không đổi nội dung). Số trang, ký hiệu lề: `trinh_bay`.
