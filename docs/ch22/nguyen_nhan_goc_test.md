# Nguyên nhân gốc lỗi – hệ P, tập test (Ch.22, mục 22.2)

**Nguồn nhãn: Claude đề xuất, nhóm chấp nhận.** Nhãn là cột `claude_nguyen_nhan_goc` trong `docs/ch22/loi_P_claude_de_xuat_test.csv` (127 câu P: 121 câu có công đoạn khác `dat_tu_dong` và 6 câu từ chối đúng đưa vào để xác nhận; tệp riêng, không lên GitHub, chỉ có mã băm trong `docs/ch21/ma_bam_tep_rieng.txt`). Phúc xem và chấp nhận toàn bộ; **không** có ghi nhận duyệt từng câu, **không** có xem chéo mù, **không** đo mức khớp giữa người gán nhãn.

Công đoạn: cột `cong_doan_loi` cùng file, do `finetune/ch22_quy_loi.py` quy tự động (phân bố đầy đủ 177 câu: `docs/ch22/phan_bo_loi_test.md`). File này chỉ ghi số đếm và qid, không chép câu hỏi hay câu trả lời.

## 1. Nguyên nhân gốc × công đoạn (số câu)

| Nguyên nhân gốc (Claude đề xuất, nhóm chấp nhận) | ngoai_pham_vi_khong_tu_choi | tu_choi_nham | truy_hoi_tang1 | xep_hang | do_thi | sinh_tra_loi | trich_dan | dat_tu_dong | Tổng |
|---|---|---|---|---|---|---|---|---|---|
| tu_vung_khac_tu | · | 5 | 3 | 5 | · | · | · | · | 13 |
| doan_ngan_trung_tu_khoa | · | · | · | 9 | · | 1 | · | · | 10 |
| can_cu_o_dieu_khac | · | · | · | 4 | · | 1 | 1 | · | 6 |
| can_cu_ngoai_corpus | · | · | · | · | · | · | · | · | 0 |
| cau_nhieu_y | · | 1 | 2 | 3 | · | · | · | · | 6 |
| ngoai_pham_vi_chua_tu_chung | 3 | · | · | · | · | · | · | · | 3 |
| sinh_bo_dieu_kien_sai_so | · | · | 1 | 1 | · | 4 | 6 | · | 12 |
| loi_du_lieu_dap_an | · | · | · | 1 | · | · | 1 | · | 2 |
| khac – trích thừa / trích không hỗ trợ ý | · | · | · | · | · | · | 53 | · | 53 |
| khac – ngữ cảnh thiếu mục con (điểm, khoản) | · | · | · | 4 | 3 | · | 3 | · | 10 |
| khac – từ chối đúng (không có lỗi) | · | · | · | · | · | · | · | 6 | 6 |
| khac – chỉ thiếu căn cứ phụ, câu trả lời đủ ý | · | · | 1 | · | 1 | 2 | · | · | 4 |
| khac – lỗi độ đo / quy công đoạn tự động | · | · | 1 | · | · | · | 1 | · | 2 |
| **Tổng** | 3 | 6 | 8 | 27 | 4 | 8 | 65 | 6 | **127** |

`·` = 0. `truy_hoi` (0 câu ở P) không có cột. `can_cu_ngoai_corpus` có trong danh mục gợi ý nhưng không câu nào được gán.

Tổng nhãn `khac`: 75/127 câu.

## 2. Tách nhãn `khac` thành 5 nhóm con

**Phân nhóm thêm sau khi đọc dữ liệu, không có trong danh mục ban đầu** (danh mục ban đầu: `NGUYEN_NHAN_GOI_Y` trong `finetune/ch22_quy_loi.py`). Claude xếp nhóm dựa trên cột `claude_ly_do` của cùng file; nhóm chưa duyệt riêng phần phân nhóm này. Câu có lý do nêu cả "ngữ cảnh thiếu điểm con" lẫn "trích thừa" được xếp vào nhóm thiếu mục con (vì ảnh hưởng nội dung trả lời).

| Nhóm con | Số câu | qid |
|---|---|---|
| khac – trích thừa / trích không hỗ trợ ý | 53 | Q004, Q010, Q014, Q015, Q016, Q018, Q030, Q036, Q040, Q044, Q045, Q047, Q049, Q053, Q060, Q061, Q064, Q068, Q078, Q079, Q084, Q088, Q095, Q096, Q100, Q104, Q119, Q121, Q124, Q127, Q139, Q140, Q141, Q148, Q149, Q157, Q162, Q170, Q174, Q175, Q177, Q182, Q186, Q188, Q191, Q197, Q208, Q211, Q214, Q216, Q217, Q229, Q231 |
| khac – ngữ cảnh thiếu mục con (điểm, khoản) | 10 | Q066, Q067, Q070, Q109, Q113, Q120, Q144, Q168, Q180, Q190 |
| khac – từ chối đúng (không có lỗi) | 6 | Q019, Q042, Q200, Q201, Q223, Q225 |
| khac – chỉ thiếu căn cứ phụ, câu trả lời đủ ý | 4 | Q028, Q097, Q129, Q195 |
| khac – lỗi độ đo / quy công đoạn tự động | 2 | Q001, Q022 |
| **Tổng `khac`** | **75** | |

## 3. Nghi lỗi dữ liệu đáp án

`loi_du_lieu_dap_an`: 2 câu (Q039, Q142) – **Claude nghi ngờ, chưa kiểm chứng.** Theo Ch.22 mục 22.2, KHÔNG sửa tập test; chỉ ghi nhận.

## 4. Danh sách qid theo nguyên nhân gốc (ngoài `khac`)

| Nguyên nhân gốc | Số câu | qid |
|---|---|---|
| tu_vung_khac_tu | 13 | Q013, Q024, Q062, Q069, Q075, Q083, Q086, Q101, Q102, Q167, Q173, Q206, Q207 |
| doan_ngan_trung_tu_khoa | 10 | Q003, Q009, Q055, Q057, Q114, Q138, Q165, Q187, Q196, Q212 |
| can_cu_o_dieu_khac | 6 | Q007, Q008, Q023, Q029, Q073, Q131 |
| cau_nhieu_y | 6 | Q020, Q106, Q115, Q136, Q166, Q176 |
| ngoai_pham_vi_chua_tu_chung | 3 | Q041, Q202, Q227 |
| sinh_bo_dieu_kien_sai_so | 12 | Q005, Q006, Q012, Q048, Q087, Q094, Q103, Q146, Q161, Q198, Q219, Q221 |
| loi_du_lieu_dap_an | 2 | Q039, Q142 |
