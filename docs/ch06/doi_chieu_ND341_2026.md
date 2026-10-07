# Biên bản đối chiếu – ND341_2026

## 1. Hai file đã so

| Vai trò | File | SHA-256 | Ghi chú |
|---|---|---|---|
| Bản làm việc (bản text) | `data/raw/ND341_2026__text_tvpl.docx` | `8e53a49751f73857…` | .docx thuvienphapluat.vn, bộ file nhóm gửi 30/09/2026 |
| Bản tham chiếu (bản gốc) | `data/raw/ND341_2026.pdf` | `8159223f57bebe0b…` | PDF bản quét văn bản gốc do nhóm tải (tên file là mã văn bản 723218 của thuvienphapluat.vn); chưa phải PDF ký số trên Cổng TTĐT Chính phủ; 35 trang; ảnh quét ~200 dpi; lớp chữ: `khong` |

## 2. Cấu hình OCR

- **Lần 1** (`data/interim/ocr/`): `ocr_pdf.py --dpi 300 --psm 4`, Tesseract 5, mô hình `vie` tessdata_fast (gói hệ thống).
- **Lần 2** (`data/interim/ocr2/`): `ocr_pdf.py --dpi 300 --psm 4 --denoise --tessdata <tessdata_best_int>`.
- **Đọc lại từng vùng chữ** (`soat_anh.py`): cắt đúng vùng chữ lệch, phóng to ×2/×3 (có/không nhị phân hoá), `--psm 7`, 3 động cơ: legacy `--oem 0`, LSTM best_int, LSTM fast.
- Mọi trang được dựng ở 300 dpi. Độ phân giải ảnh quét gốc của từng văn bản ghi ở bảng dưới/biên bản: bản quét 110–130 dpi (ND329, ND330, TT47) chữ nhỏ dễ mất dấu nên OCR lệch nhiều hơn, vì vậy mọi chỗ lệch đều được đọc lại hoặc soát ảnh, không kết luận chỉ dựa trên một lần OCR.

## 3. Kết quả so (phần thân văn bản: từ Chương/Điều đầu đến trước "Nơi nhận")

- So 4.970 từ của bản text với 4.974 từ OCR lần 1.
- **CER = 0.0077**, **WER = 0.0314** (OCR lần 1 so với bản text, đã qua `normalize_text`).
- Số chỗ lệch: **146**.

| Kết luận | Số chỗ | Ý nghĩa |
|---|---|---|
| `ocr_sai` | 142 | OCR đọc sai; chữ in trên PDF giống bản text → không làm gì |
| `trinh_bay` | 4 | Không phải nội dung (số trang, dấu lề, nhiễu) hoặc chỉ khác chữ hoa/thường → không sửa |
| `text_sai` | 0 | Bản text khác chữ in trên PDF → ghi `data/corrections/<doc_id>.csv` |
| `can_soat` | 0 | Chưa kết luận |

Kết luận được đưa ra bằng cách nào:

| Kết luận | Cách | Số chỗ |
|---|---|---|
| `ocr_sai` | OCR lần 2 | 58 |
| `ocr_sai` | soát ảnh | 35 |
| `ocr_sai` | đọc lại vùng chữ | 49 |
| `trinh_bay` | tự động (hoa/thường) | 1 |
| `trinh_bay` | tự động (số trang, ký hiệu lề) | 3 |

## 4. Chỗ bản text sai so với bản gốc

Không có.

## 5. Dòng sửa trong `data/corrections/ND341_2026.csv`: 0

Không có.

## 6. Người soát

- Người soát: Claude (so tự động, đọc lại vùng chữ, soát ảnh từng chỗ còn lại). Căn cứ từng chỗ ở cột `can_cu` của `docs/ch06/ND341_2026_lech.csv`; ảnh soát dựng lại bằng `python src/soat_anh.py ND341_2026 --xem-lai`.
- Người kiểm tra lại (nhóm): ………………  Ngày: ………………
