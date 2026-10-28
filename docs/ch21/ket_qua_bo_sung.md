# Kết quả Chương 21 – tập BO_SUNG (sinh bởi finetune/ch21_thong_ke.py)

## Tóm tắt theo hệ thống

| Chỉ số | P | B1 |
|---|---|---|
| so_cau | 103 | 103 |
| co_can_cu | 95 | 95 |
| nhom_muc_tieu | 55 | 55 |
| doan_tb | 5,3981 | 5,3981 |
| phu_chinh | 0,7779 | 0,7832 |
| phu_day_du | 0,6726 | 0,656 |
| phu_day_du_muc_tieu | 0,5924 | 0,5636 |
| trich_dan_P_nhap | 0,4637 | 0,4575 |
| trich_dan_P | 0,46 | 0,4481 |
| trich_dan_R_nhap | 0,727 | 0,7568 |
| trich_dan_R | 0,727 | 0,7463 |
| co_loi_nhap | 19 | 16 |
| co_loi_cuoi | 0 | 0 |
| dat_kiem_tra | 1,0 | 1,0 |
| sinh_lai | 19 | 16 |
| du_phong | 11 | 7 |
| tu_choi_dung | 3/8 | 3/8 |
| tu_choi_nham | 1/95 | 1/95 |
| giay_tb | 14,61 | 14,31 |
| giay_p95 | 30,31 | 29,54 |
| phu_chinh_td | 0,7884 | 0,7937 |
| tang1_R@5 | 0,7674 | 0,7674 |
| tang1_R@10 | 0,8344 | 0,8344 |
| tang1_MRR@10 | 0,6927 | 0,6927 |

## RQ2 – P (GraphRAG) so với B1 (RAG cùng ngân sách)

| So sánh | n | Chênh P − B1 | KTC 95% | p một phía | Thắng/Thua/Hòa |
|---|---|---|---|---|---|
| nhom_muc_tieu|phu_day_du | 55 | 0,0288 | [-0.003, 0.0673] | 0,0475 | 5/2/48 |
| tat_ca|phu_day_du | 95 | 0,0167 | [-0.0033, 0.04] | 0,0525 | 5/2/88 |
| tat_ca|phu_chinh | 95 | -0,0053 | [-0.0316, 0.0158] | 0,7415 | 1/1/93 |
| tat_ca|trich_dan_R | 95 | -0,0193 | [-0.0474, 0.0] | 1,0 | 0/3/92 |
| tat_ca|trich_dan_P | 95 | 0,0119 | [-0.0102, 0.0404] | 0,1805 | 6/6/83 |

## RQ3 – Kiểm tra trích dẫn (trong P: bản nháp đầu vs bản cuối)

- Câu có lỗi E1–E8: nháp 19/103, cuối 0/103; McNemar b = 19, c = 0, p = 4e-06.
- Độ chính xác trích dẫn, cuối − nháp: {'n': 95, 'chenh': -0.0037, 'ktc95_chenh': [-0.0296, 0.0175], 'p_mot_phia': 0.61, 'thang': 6, 'thua': 5, 'hoa': 84}

## Bảng loại bỏ (Ch.22) – chênh lệch so với P (hệ − P), KTC 95%

| Cấu hình | Phủ đầy đủ | Phủ đầy đủ (mục tiêu) | Trích dẫn P | Trích dẫn R | Tỉ lệ câu còn lỗi | Dùng lại P |
|---|---|---|---|---|---|---|
| − đồ thị (RAG cùng ngân sách) | -0,0167 [-0.04, 0.0033] | -0,0288 [-0.0673, 0.003] | -0,0119 [-0.0404, 0.0102] | 0,0193 [0.0, 0.0474] | 0,0 [0.0, 0.0] | 78 |

Dòng "− kiểm tra trích dẫn" = RQ3 ở trên (bản nháp đầu của P).

Ghi chú: p một phía = tỉ lệ lần lấy mẫu bootstrap mà hệ thứ nhất KHÔNG hơn hệ thứ hai (như Ch.18). "Đạt kiểm tra" không có nghĩa là đúng; xem thêm điểm người chấm (human_eval.py).
