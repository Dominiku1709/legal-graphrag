# Phân bố công đoạn lỗi – tập test (Ch.22, mục 22.1)

Quy về công đoạn ĐẦU TIÊN làm hỏng kết quả (`finetune/ch22_quy_loi.py`). "Đạt tự động" vẫn phải người đọc.

| Công đoạn | P | B1 |
|---|---|---|
| ngoai_pham_vi_khong_tu_choi | 3 (2%) | 4 (2%) |
| tu_choi_nham | 6 (3%) | 6 (3%) |
| truy_hoi | 0 (0%) | 0 (0%) |
| truy_hoi_tang1 | 8 (5%) | 8 (5%) |
| xep_hang | 27 (15%) | 28 (16%) |
| do_thi | 4 (2%) | 4 (2%) |
| sinh_tra_loi | 8 (5%) | 6 (3%) |
| trich_dan | 65 (37%) | 65 (37%) |
| dat_tu_dong | 56 (32%) | 56 (32%) |
| **Tổng** | 177 | 177 |

## Câu đổi công đoạn giữa B1 (không đồ thị) và P (có đồ thị): 12 câu

| qid | B1 | P |
|---|---|---|
| Q005 | do_thi | trich_dan |
| Q006 | trich_dan | sinh_tra_loi |
| Q007 | trich_dan | sinh_tra_loi |
| Q033 | do_thi | dat_tu_dong |
| Q039 | dat_tu_dong | trich_dan |
| Q066 | trich_dan | do_thi |
| Q070 | xep_hang | do_thi |
| Q084 | sinh_tra_loi | trich_dan |
| Q088 | dat_tu_dong | trich_dan |
| Q113 | trich_dan | xep_hang |
| Q161 | xep_hang | sinh_tra_loi |
| Q201 | ngoai_pham_vi_khong_tu_choi | dat_tu_dong |

Cột người điền trong `loi_<hệ>_<tập>.csv`: nguyên nhân gốc (gợi ý: tu_vung_khac_tu | doan_ngan_trung_tu_khoa | can_cu_o_dieu_khac | can_cu_ngoai_corpus | cau_nhieu_y | ngoai_pham_vi_chua_tu_chung | sinh_bo_dieu_kien_sai_so | loi_du_lieu_dap_an | khac), cách sửa, người đọc; câu có `xem_cheo = x` (30% câu lỗi, seed 2026) do người thứ hai xem lại.
Nếu thấy đáp án sai (hệ thống đúng): ghi `loi_du_lieu_dap_an`, KHÔNG sửa tập test (Ch.22, mục 22.2).
