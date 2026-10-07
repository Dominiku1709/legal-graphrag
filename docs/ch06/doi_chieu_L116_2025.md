# Biên bản đối chiếu – L116_2025

## 1. Hai file đã so

| Vai trò | File | SHA-256 | Ghi chú |
|---|---|---|---|
| Bản làm việc (bản text) | `data/raw/L116_2025__text_tvpl.docx` | `7f87b589e76bbdc3…` | .docx thuvienphapluat.vn, bộ file nhóm gửi 30/09/2026 |
| Bản tham chiếu (bản gốc) | `data/raw/L116_2025.pdf` | `471cb10760f1e686…` | PDF bản quét văn bản gốc do nhóm tải (tên file là mã văn bản 666020 của thuvienphapluat.vn); chưa phải PDF ký số trên Cổng TTĐT Chính phủ; 37 trang; ảnh quét ~300 dpi; lớp chữ: `khong` |

## 2. Cấu hình OCR

- **Lần 1** (`data/interim/ocr/`): `ocr_pdf.py --dpi 300 --psm 4`, Tesseract 5, mô hình `vie` tessdata_fast (gói hệ thống).
- **Lần 2** (`data/interim/ocr2/`): `ocr_pdf.py --dpi 300 --psm 4 --denoise --tessdata <tessdata_best_int>`.
- **Đọc lại từng vùng chữ** (`soat_anh.py`): cắt đúng vùng chữ lệch, phóng to ×2/×3 (có/không nhị phân hoá), `--psm 7`, 3 động cơ: legacy `--oem 0`, LSTM best_int, LSTM fast.
- Mọi trang được dựng ở 300 dpi. Độ phân giải ảnh quét gốc của từng văn bản ghi ở bảng dưới/biên bản: bản quét 110–130 dpi (ND329, ND330, TT47) chữ nhỏ dễ mất dấu nên OCR lệch nhiều hơn, vì vậy mọi chỗ lệch đều được đọc lại hoặc soát ảnh, không kết luận chỉ dựa trên một lần OCR.

## 3. Kết quả so (phần thân văn bản: từ Chương/Điều đầu đến trước "Nơi nhận")

- So 18.997 từ của bản text với 19.014 từ OCR lần 1.
- **CER = 0.0091**, **WER = 0.0362** (OCR lần 1 so với bản text, đã qua `normalize_text`).
- Số chỗ lệch: **612**.

| Kết luận | Số chỗ | Ý nghĩa |
|---|---|---|
| `ocr_sai` | 589 | OCR đọc sai; chữ in trên PDF giống bản text → không làm gì |
| `trinh_bay` | 20 | Không phải nội dung (số trang, dấu lề, nhiễu) hoặc chỉ khác chữ hoa/thường → không sửa |
| `text_sai` | 3 | Bản text khác chữ in trên PDF → ghi `data/corrections/<doc_id>.csv` |
| `can_soat` | 0 | Chưa kết luận |

Kết luận được đưa ra bằng cách nào:

| Kết luận | Cách | Số chỗ |
|---|---|---|
| `ocr_sai` | OCR lần 2 | 212 |
| `ocr_sai` | soát ảnh | 148 |
| `ocr_sai` | đọc lại vùng chữ | 229 |
| `text_sai` | soát ảnh | 3 |
| `trinh_bay` | soát ảnh | 9 |
| `trinh_bay` | tự động (hoa/thường) | 6 |
| `trinh_bay` | tự động (số trang, ký hiệu lề) | 5 |

## 4. Chỗ bản text sai so với bản gốc

| Vị trí | Trang PDF | Bản text | OCR đọc được | Kết luận soát ảnh |
|---|---|---|---|---|
| 8500-8501 | 17 | c) | ©) | Soát ảnh PDF trang 17 (Claude): chữ in KHÁC bản text – bản gốc in 'e)' (khoản 4 Điều 15) – đã có dòng sửa trong data/corrections/L116_2025.csv |
| 15006-15007 | 29 | c) | e) | Soát ảnh PDF trang 29 (Claude): chữ in KHÁC bản text – bản gốc in 'e)' (khoản 1 Điều 36) – đã có dòng sửa trong data/corrections/L116_2025.csv |
| 17590-17591 | 34 | 90/2017/QH14, | 09/2017/QH14, | Soát ảnh PDF trang 34 (Claude): chữ in KHÁC bản text – bản gốc in 'Luật số 09/2017/QH14' (khoản 3 Điều 43) – đã thêm dòng sửa vào data/corrections/L116_2025.csv |

## 5. Dòng sửa trong `data/corrections/L116_2025.csv`: 3

- `c) Thanh tra, kiểm tra công tác bảo vệ bí mật nhà nước trên không gian mạng` → `e) Thanh tra, kiểm tra công tác bảo vệ bí mật nhà nước trên không gian mạng` – Bản text đánh nhãn điểm sai (thứ tự d, đ, c, g). Đối chiếu PDF văn bản gốc (data/raw/L116_2025.pdf) trang 17, khoản 4 Điều 15: in 'e)' (Claude (soát ảnh PDF), 2026-09-30)
- `c) Giải quyết nguy cơ đe dọa an ninh mạng;` → `e) Giải quyết nguy cơ đe dọa an ninh mạng;` – Bản text đánh nhãn điểm sai (thứ tự d, đ, c, g). Đối chiếu PDF văn bản gốc (data/raw/L116_2025.pdf) trang 29, khoản 1 Điều 36: in 'e)' (Claude (soát ảnh PDF), 2026-09-30)
- `theo Luật số 90/2017/QH14, Luật số 23/2018/QH14` → `theo Luật số 09/2017/QH14, Luật số 23/2018/QH14` – Bản text gõ sai số hiệu luật ('90/2017/QH14'). Đối chiếu PDF văn bản gốc (data/raw/L116_2025.pdf) trang 34, khoản 3 Điều 43: in 'Luật số 09/2017/QH14' (Claude (soát ảnh PDF), 2026-09-30)

## 6. Người soát

- Người soát: Claude (so tự động, đọc lại vùng chữ, soát ảnh từng chỗ còn lại). Căn cứ từng chỗ ở cột `can_cu` của `docs/ch06/L116_2025_lech.csv`; ảnh soát dựng lại bằng `python src/soat_anh.py L116_2025 --xem-lai`.
- Người kiểm tra lại (nhóm): ………………  Ngày: ………………
