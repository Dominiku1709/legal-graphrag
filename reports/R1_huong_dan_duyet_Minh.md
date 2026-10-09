# R1 – Hướng dẫn duyệt cho Minh

Người làm: Phúc. Người duyệt: Minh. Đề bài: `Huong_dan_viet_paper_KG_v3/01_R1_Sua_do_thi_va_freeze.docx`.

**Việc của Minh:** kiểm R1 đã đạt mục "Hoàn thành khi" của đề bài, đồng ý (hoặc không) với 6 điểm ở bước 4, rồi trả lời Phúc. Khi Minh đồng ý, Phúc gắn tag `kg-v1.0`; R2 lấy mẫu trên bản đó và **từ đó không sửa luật trích nữa**. Thời gian khoảng 1–1,5 giờ.

## Bước 0 – Lấy code (5 phút)

```
git fetch origin
git checkout KN
git pull
git log --oneline -1        # phải là c419c05 hoặc mới hơn
```

Trên Windows đặt `PYTHONUTF8=1` trước khi chạy script (PowerShell: `$env:PYTHONUTF8 = 1`).

## Bước 1 – Chạy kiểm tra (10 phút)

| Lệnh | Kết quả đúng |
|---|---|
| `python -m pytest -q` | `85 passed, 2 skipped` |
| `python scripts/check_integrity.py` | `=> DAT (8/8 hang muc)` |
| Mở `data/graph/kg_stats.json` | `"commit": "47904ba…"`, `"dirty": false` |
| `git diff --stat 47904ba HEAD -- src "data/graph/*.csv"` | Không in gì: code và graph không đổi kể từ commit mà `kg_stats.json` đo |

Tuỳ chọn (khoảng 5 phút): chạy lại toàn chuỗi `python src/csv_to_inventory.py`, `python src/inventory_to_json.py`, `python src/parse_legal.py all`, `python src/build_tree.py`, `python src/extract_refs.py`, `python src/build_graph.py`, rồi `git status`. Chỉ được đổi `inventory.xlsx` (dấu thời gian lưu file của openpyxl; nội dung các sheet giống hệt). Xong thì `git checkout -- .` để trả lại.

## Bước 2 – Đọc CHANGELOG (15 phút)

Mục `## kg-v1.0` ở đầu `CHANGELOG.md`, gồm 3 thay đổi:

1. **Bỏ quan hệ thay thế** và 4 văn bản lịch sử (theo đề bài).
2. **Phạm vi văn bản ở điều sửa đổi luật khác** (L116 Điều 43, theo đề bài): 19 cạnh sai đã ra khỏi `refs.csv`.
3. **Phạm vi văn bản của danh sách dẫn chiếu** (ngoài đề bài): phát hiện khi đọc tay 24 dòng "không tồn tại" còn lại. Có thêm 19 cạnh sai nằm im trong `refs.csv`, không kiểm tra tự động nào bắt được vì đích sai vẫn có thật (ví dụ `ND356_2025.D1 → ND356_2025.D6.K3`, đúng phải là `L91_2025.D6.K3`).

Số liệu:

| Chỉ số | Trước R1 | kg-v1.0 |
|---|---|---|
| Node | 4.563 | 4.559 |
| Cạnh | 8.916 | 8.948 |
| `THAM_CHIEU` (cùng / liên văn bản) | 825 (757 / 68) | 825 (755 / 70) |
| `QUY_DINH_CHI_TIET` (tới L91 / L116) | 18 (0 / 18) | 62 (16 / 46) |
| `THAM_CHIEU_VB` / `THAY_THE` | 4 / 4 | 0 / 0 |
| Unresolved (ngoài corpus / không tồn tại) | 117 (76 / 41) | 117 (115 / 2) |

Luật trích và cách đọc một cụm dẫn chiếu: `docs/rules.md`.

## Bước 3 – Kiểm độc lập các cạnh đã sửa (30–45 phút)

**3a. Các cạnh sai đã sửa (Phúc đã duyệt).** Đọc phần 1 của `reports/R1_phieu_doc_tay.md` (19 cạnh, mỗi cạnh có câu gốc, ❌ đích sai, ✅ đích đúng, số dòng trước và sau sửa). Chọn ít nhất 5 cạnh, kiểm đích đúng có khớp nghĩa câu nguồn không. Kết quả Phúc duyệt nằm ở `reports/R1_loi_an_trong_refs.csv` (cột `xac_nhan_doc_tay`) và `reports/R1_khong_ton_tai_con_lai.csv` (cột `trang_thai_duyet`).

**3b. Các cạnh mới mà chưa ai ngoài Claude đọc (quan trọng nhất).** Thay đổi 3 thêm 83 dòng vào `refs.csv` (`python scripts/r1_so_sanh_thay_doi_3.py` in toàn bộ). 52 dòng đến từ 13 câu đã có trong phiếu đọc tay. **31 dòng còn lại** đến từ chỗ khác trong corpus, nơi luật mới cũng áp dụng; Phúc chưa đọc nhóm này. Đây là chỗ có thể có cạnh sai mới, nên cần một người kiểm độc lập. Bảng dưới có câu gốc; muốn xem cả đơn vị thì tìm id trong `data/corpus/units.jsonl`.

Claude đã đọc cả 31 dòng: 30 đúng, **dòng #5 thô hơn câu gốc** (xem bước 4, điểm 6). Minh ghi số thứ tự những dòng thấy sai.

| # | refs.csv dòng | Nguồn | Đích | Cụm gốc | Câu nguồn (đoạn quanh cụm) |
|---|---|---|---|---|---|
| 1 | 288 | `ND330_2026.D16.K3.Pb` | `ND330_2026.D16.K1` | khoản 1, khoản 2 Điều này | …ĩa Việt Nam đối với người nước ngoài có hành vi vi phạm tại khoản 1, khoản 2 Điều này.… |
| 2 | 290 | `ND330_2026.D16.K4.Pa` | `ND330_2026.D16.K1` | khoản 1, khoản 2 Điều này | …ây hại về an ninh mạng đối với hành vi vi phạm quy định tại khoản 1, khoản 2 Điều này;… |
| 3 | 292 | `ND330_2026.D16.K4.Pb` | `ND330_2026.D16.K1.Pa` | điểm a, b khoản 1, điểm a khoản 2 Điều này | …án, trao đổi trái phép đối với hành vi vi phạm quy định tại điểm a, b khoản 1, điểm a khoản 2 Điều này;… |
| 4 | 293 | `ND330_2026.D16.K4.Pb` | `ND330_2026.D16.K1.Pb` | điểm a, b khoản 1, điểm a khoản 2 Điều này | …án, trao đổi trái phép đối với hành vi vi phạm quy định tại điểm a, b khoản 1, điểm a khoản 2 Điều này;… |
| 5 | 296 | `ND330_2026.D16.K4.Pc` | `ND330_2026.D16.K1` | khoản 1, điểm a, c khoản 2 Điều này | …đối với hành vi vi phạm quy định tại điểm a, b, c, d, đ, e, khoản 1, điểm a, c khoản 2 Điều này;… |
| 6 | 298 | `ND330_2026.D16.K4.Pd` | `ND330_2026.D16.K1.Pdd` | điểm đ khoản 1, điểm a khoản 2 Điều này | …i bất hợp pháp có được đối với hành vi vi phạm quy định tại điểm đ khoản 1, điểm a khoản 2 Điều này;… |
| 7 | 404 | `ND330_2026.D35.K5` | `ND330_2026.D35.K2.Pa` | điểm a, e khoản 2, điểm b khoản 4 Điều này | …ng có thời hạn từ 03 tháng đến 06 tháng đối với hành vi tại điểm a, e khoản 2, điểm b khoản 4 Điều này.… |
| 8 | 405 | `ND330_2026.D35.K5` | `ND330_2026.D35.K2.Pe` | điểm a, e khoản 2, điểm b khoản 4 Điều này | …ng có thời hạn từ 03 tháng đến 06 tháng đối với hành vi tại điểm a, e khoản 2, điểm b khoản 4 Điều này.… |
| 9 | 416 | `ND330_2026.D37.K8.Pa` | `ND330_2026.D37.K3.Pc` | điểm c, d, e và h khoản 3, các khoản 5 và 6 Điều này | …tháng đến 03 tháng đối với hành vi vi phạm quy định tại các điểm c, d, e và h khoản 3, các khoản 5 và 6 Điều này;… |
| 10 | 417 | `ND330_2026.D37.K8.Pa` | `ND330_2026.D37.K3.Pd` | điểm c, d, e và h khoản 3, các khoản 5 và 6 Điều này | …tháng đến 03 tháng đối với hành vi vi phạm quy định tại các điểm c, d, e và h khoản 3, các khoản 5 và 6 Điều này;… |
| 11 | 418 | `ND330_2026.D37.K8.Pa` | `ND330_2026.D37.K3.Pe` | điểm c, d, e và h khoản 3, các khoản 5 và 6 Điều này | …tháng đến 03 tháng đối với hành vi vi phạm quy định tại các điểm c, d, e và h khoản 3, các khoản 5 và 6 Điều này;… |
| 12 | 419 | `ND330_2026.D37.K8.Pa` | `ND330_2026.D37.K3.Ph` | điểm c, d, e và h khoản 3, các khoản 5 và 6 Điều này | …tháng đến 03 tháng đối với hành vi vi phạm quy định tại các điểm c, d, e và h khoản 3, các khoản 5 và 6 Điều này;… |
| 13 | 433 | `ND330_2026.D39.K3` | `ND330_2026.D39.K1.Pa` | điểm a, c khoản 1, điểm b khoản 2 Điều này | …phương tiện vi phạm hành chính đối với hành vi quy định tại điểm a, c khoản 1, điểm b khoản 2 Điều này;… |
| 14 | 434 | `ND330_2026.D39.K3` | `ND330_2026.D39.K1.Pc` | điểm a, c khoản 1, điểm b khoản 2 Điều này | …phương tiện vi phạm hành chính đối với hành vi quy định tại điểm a, c khoản 1, điểm b khoản 2 Điều này;… |
| 15 | 438 | `ND330_2026.D39.K4.Pb` | `ND330_2026.D39.K1.Pa` | điểm a, c khoản 1, điểm b khoản 2 Điều này | …n thu bất hợp pháp có được do thực hiện hành vi vi phạm tại điểm a, c khoản 1, điểm b khoản 2 Điều này;… |
| 16 | 439 | `ND330_2026.D39.K4.Pb` | `ND330_2026.D39.K1.Pc` | điểm a, c khoản 1, điểm b khoản 2 Điều này | …n thu bất hợp pháp có được do thực hiện hành vi vi phạm tại điểm a, c khoản 1, điểm b khoản 2 Điều này;… |
| 17 | 451 | `ND330_2026.D42.K3` | `ND330_2026.D42.K2` | khoản 2, khoản 3 Điều này | …phương tiện vi phạm hành chính đối với hành vi quy định tại khoản 2, khoản 3 Điều này.… |
| 18 | 458 | `ND330_2026.D43.K3` | `ND330_2026.D43.K1.Pa` | điểm a, c khoản 1, khoản 2 Điều này | …phương tiện vi phạm hành chính đối với hành vi quy định tại điểm a, c khoản 1, khoản 2 Điều này.… |
| 19 | 459 | `ND330_2026.D43.K3` | `ND330_2026.D43.K1.Pc` | điểm a, c khoản 1, khoản 2 Điều này | …phương tiện vi phạm hành chính đối với hành vi quy định tại điểm a, c khoản 1, khoản 2 Điều này.… |
| 20 | 514 | `ND330_2026.D54.K5.Pa` | `ND330_2026.D54.K2` | khoản 2, khoản 3 Điều này | … cơ quan có thẩm quyền đối với hành vi vi phạm tại khoản 1, khoản 2, khoản 3 Điều này;… |
| 21 | 515 | `ND330_2026.D54.K5.Pa` | `ND330_2026.D54.K1` | khoản 1, khoản 2, khoản 3 Điều này | … hiện cho cơ quan có thẩm quyền đối với hành vi vi phạm tại khoản 1, khoản 2, khoản 3 Điều này;… |
| 22 | 527 | `ND330_2026.D56.K6.Pb` | `ND330_2026.D56.K1.Pa` | điểm a, b khoản 1 và điểm a, b khoản 2 Điều này | … liệu cá nhân xác nhận đối với hành vi vi phạm quy định tại điểm a, b khoản 1 và điểm a, b khoản 2 Điều này;… |
| 23 | 528 | `ND330_2026.D56.K6.Pb` | `ND330_2026.D56.K1.Pb` | điểm a, b khoản 1 và điểm a, b khoản 2 Điều này | … liệu cá nhân xác nhận đối với hành vi vi phạm quy định tại điểm a, b khoản 1 và điểm a, b khoản 2 Điều này;… |
| 24 | 555 | `ND330_2026.D60.K5.Pb` | `ND330_2026.D60.K1` | khoản 1, khoản 2 và khoản 3 Điều này | …đã xử lý trái quy định đối với hành vi vi phạm quy định tại khoản 1, khoản 2 và khoản 3 Điều này;… |
| 25 | 575 | `ND330_2026.D64.K1.Pe` | `L91_2025.D9.K2` | khoản 2, Điều 9 Luật Bảo vệ dữ liệu cá nhân | …á nhân không bảo đảm nêu rõ các thông tin theo quy định tại khoản 2, Điều 9 Luật Bảo vệ dữ liệu cá nhân.… |
| 26 | 700 | `ND331_2026.D34.K1` | `ND331_2026.D34.K2` | khoản 2, khoản 3 Điều này | …ộ Công an có trách nhiệm sau đây, trừ nội dung quy định tại khoản 2, khoản 3 Điều này:… |
| 27 | 738 | `ND332_2026.D14.K3` | `ND332_2026.D14.K1` | khoản 1, khoản 2 Điều này | …ỉ Giấy phép kinh doanh sản phẩm, dịch vụ an ninh mạng thuộc khoản 1, khoản 2 Điều này thì cơ quan thực hi… |
| 28 | 807 | `ND333_2026.D24.K6` | `ND333_2026.D24.K3` | khoản 3, khoản 4 Điều này | …hương trình tập huấn, chuẩn kiến thức, kỹ năng quy định tại khoản 3, khoản 4 Điều này, làm căn cứ thống n… |
| 29 | 816 | `ND333_2026.D28.K4` | `L116_2025.D34.K1` | khoản 1, khoản 2 Điều 34 của Luật An ninh mạng | …o đảm đáp ứng yêu cầu của vị trí công tác theo quy định tại khoản 1, khoản 2 Điều 34 của Luật An ninh mạng.… |
| 30 | 827 | `ND341_2026.D8.K3` | `ND341_2026.D8.K1` | khoản 1, khoản 2 Điều này | …rường hợp tạm đình chỉ, thu hồi Giấy phép theo quy định tại khoản 1, khoản 2 Điều này. Quyết định tạm đìn… |
| 31 | 920 | `ND356_2025.D27.K1.Pa` | `ND356_2025.D26.K1` | khoản 1, khoản 2 Điều 26 Nghị định này | …Khi không bảo đảm một trong các điều kiện tại khoản 1, khoản 2 Điều 26 Nghị định này;… |

## Bước 4 – Sáu điểm cần Minh đồng ý

| # | Điểm | Đề xuất của Phúc | Vì sao |
|---|---|---|---|
| 1 | Thay đổi 3 là phần sửa ngoài đề bài | Giữ | Đề bài yêu cầu đóng băng "một phiên bản đã đúng" và sửa luật, không xoá tay. Nếu không sửa, nhận định "Luật 91 có 0 cạnh uỷ quyền" trong `00_Tong_quan` (đầu vào R6) là do lỗi bộ trích. |
| 2 | Gắn `kg-v1.0` khi hạng mục 5–7 của `src/kiem_tra_truoc_tag.py` chưa đạt (review_sheet 0/117, nguồn hiệu lực thứ 2, biên bản đối chiếu OCR chưa ký) | Gắn | Ba hạng mục này có từ trước R1 và thuộc cổng của tag corpus. R2 cần đồ thị đóng băng, không cần biên bản OCR. Đã ghi trong CHANGELOG. |
| 3 | Hai dòng "không tồn tại" còn lại là giới hạn đã biết | Giữ | `ND330_2026.D11.K4 → D11.K1.Pdd`: văn bản gốc ghi "điểm d, đ khoản 1" nhưng khoản 1 chỉ có a–d (lỗi soạn thảo của nghị định). `L116_2025.D43.K14 → D29.K8`: đích đúng là Luật Hóa chất (ngoài corpus), không mất cạnh. |
| 4 | Cách đọc "điểm P khoản A và khoản B" | Giữ | Điểm P thuộc khoản A; khoản B nhận điểm P chỉ khi có đủ các điểm đó, thiếu thì lấy cả khoản B. Khớp cả 6 câu đã đối chiếu nghĩa trên bản gốc (ND330 Điều 11, 35, 37, 43, 58, 61). |
| 5 | Đồ thị có 9 loại cạnh, không phải 11 như `00_Tong_quan` | Giữ | Đã bỏ `THAY_THE`; `THAM_CHIEU_VB` nay chỉ còn ở unresolved. Paper (W4) ghi 9 loại, chia 3 nhóm: cấu trúc (`THUOC`, `KE_TIEP`, `DINH_NGHIA`), cấp văn bản (`BAN_HANH`, `HUONG_DAN`, `CAN_CU`), do bộ trích (`THAM_CHIEU`, `QUY_DINH_CHI_TIET`, `UY_QUYEN`). Chỉ nhóm cuối cần chấm tay. |
| 6 | Dòng #5 ở bước 3b: `ND330_2026.D16.K4.Pc → ND330_2026.D16.K1` | Minh chọn | Câu gốc "điểm a, b, c, d, đ, e**,** khoản 1" có dấu phẩy thừa, nên bộ trích lấy cả khoản 1 (gồm cả điểm g) thay vì 6 điểm a–e. Trước R1 cạnh này bị bỏ sót hẳn. Hai cách: (a) ghi là giới hạn đã biết (cấp đích thô); (b) sửa luật trước khi gắn tag (phải chạy lại graph, `kg_stats.json` và kiểm tra). |

## Bước 5 – Trả lời Phúc

- **Đồng ý:** "Đồng ý gắn kg-v1.0", kèm lựa chọn cho điểm 6.
- **Chưa đồng ý:** liệt kê vấn đề (file, số dòng hoặc id, lý do). Lỗi nào cần sửa luật trích thì phải sửa **trước** khi gắn tag. Sau tag thì lỗi chỉ được ghi nhận, không sửa.

## Ảnh hưởng tới việc của Minh

- **R6 (phân tích trên đồ thị):** nhận định "Luật 91 có 18 điểm uỷ quyền nhưng 0 cạnh" trong `00_Tong_quan` không còn đúng. kg-v1.0 có 16 cạnh `QUY_DINH_CHI_TIET` tới Luật 91 (từ ND356 Điều 1) và 46 tới Luật 116. R6 phải chạy trên kg-v1.0 (sau khi gắn tag).
- **R3, R4 (chấm cạnh):** kích thước các tầng khác số trong `02_R2` (số đó là trước R1). `THAM_CHIEU` liên văn bản 70, `QUY_DINH_CHI_TIET` 62, unresolved "không tồn tại" 2, đều chấm toàn bộ. Tổng khoảng 420 dòng, mỗi người khoảng 7 giờ (đề bài ước khoảng 370 dòng). Sau tag, cạnh sai phát hiện khi chấm chỉ ghi nhãn, không sửa code: đó chính là số liệu precision.
- **review_sheet (0/117):** việc của Minh và Bắc cho tag corpus. Không chặn `kg-v1.0`.

## Tài liệu

| File | Nội dung |
|---|---|
| `CHANGELOG.md` (mục `kg-v1.0`) | 3 thay đổi, số liệu, giới hạn đã biết |
| `docs/rules.md` | Danh sách luật trích (`rule_id`) và cách đọc một cụm dẫn chiếu |
| `data/graph/kg_stats.json` | Số liệu chính thức của kg-v1.0 |
| `reports/R1_phieu_doc_tay.md` | Phiếu đọc tay: 19 cạnh sai và 13 câu nguồn |
| `reports/R1_loi_an_trong_refs.csv`, `reports/R1_khong_ton_tai_con_lai.csv` | Kết quả đọc tay (Phúc đã duyệt) |
| `scripts/r1_so_sanh_thay_doi_3.py` | In mọi dòng thêm/mất của Thay đổi 3 |
| `reports/R1_ban_giao.md` | Bàn giao kỹ thuật: danh sách commit, kiểm tra, việc còn lại |
