# Bằng chứng huấn luyện PhoBERT (Chương 15) – lưu 26/10/2026

Hai lần chạy ma trận 17 mô hình của NB2 (cùng code, dữ liệu, tham số). **Chính thức: V2 (notebook2, Version 1, 10/10/2026)** – mô hình của lần này đã chạy test RQ1 một lần (NB3, 11/10) và là mô hình dùng ở Ch.16–20. V2_5 (11/10) chạy lại để có log W&B và kiểm tra tái lập; không chạy test. So sánh đầy đủ: `../so_sanh_2_lan_train/So_sanh_2_lan_train_PhoBERT.docx` (số liệu tính bằng script trong cùng thư mục).

| Thư mục / file | Nội dung |
|---|---|
| `v2_10_10/notebook2_version1.ipynb` | Notebook Kaggle V2 kèm toàn bộ output: lệnh train từng mô hình, loss (2 điểm/lần chạy, là loss trung bình mỗi khoảng ~500 bước), điểm dev cặp sau mỗi epoch, bảng chọn mô hình |
| `v2_10_10/ket_qua_nb2_nhe.zip` | Output V2: `eval_dev_*.json` (48 câu dev QA), `chon_mo_hinh.json`, `experiments.csv`, tham số BM25 |
| `v2_10_10/train_logs_v2.rar` | `train_log.json` của 17 mô hình V2 (file ngày 10/10) |
| `v2_10_10/ket_qua_nb3_test.zip` | Output NB3 – test RQ1 chạy một lần 11/10 (chứa `train_logs/F1-D2-s42.json` trùng V2). **Không lên GitHub** (có xếp hạng từng câu test): bản gốc lưu riêng của nhóm, kiểm bằng mã băm trong `SHA256SUMS` |
| `v2_5_11_10/notebook2v5.ipynb`, `ket_qua_nb2_v5.zip`, `train_logs_v2_5.rar` | Lần chạy lại V2_5 |
| `v2_5_11_10/wandb_*.csv`, `wandb_export.zip` | Xuất từ project W&B `legal-graphrag` (có thêm một lần chạy thứ ba không có output – xem báo cáo so sánh mục 6) |
| `SHA256SUMS` | Mã băm SHA-256 các file trên – kiểm tra: `sha256sum -c SHA256SUMS` (Windows: `certutil -hashfile <file> SHA256`) |

## Bốn điểm nối mô hình đã dùng với lần chạy V2

1. `ket_qua_nb3_test.zip` → `train_logs/F1-D2-s42.json` trùng `train_logs_v2.rar` (phut 6,0; dev MRR@10 0,5329019579648675; accuracy@1 0,40362355309511827). Bản V2_5 khác (5,9 phút; MRR 0,5306…).
2. Chỉ số bi-encoder F1-D2-s42 trên 48 câu dev mà NB5 (Ch.16, 14/10) ghi trong `finetune/ket_qua/ch16/rrf_dev.json` trùng `eval_dev_F1-D2-s42.json` của V2 ở cả 5 chỉ số (R@5 0,7222…, nDCG@10 0,6552973595194612), khác V2_5 (R@5 0,7014…).
3. Notebook V2_5 tự ghi ở ô đầu: "Mô hình đã test: output Version 1 của NB2 (10/10/2026)".
4. File mô hình `finetune/models/F1-D2-s42/model.safetensors` (bản V2, nhóm đã tìm lại 25/10): mã băm SHA-256 ghi vào `docs/ch21/ma_bam_chot.txt` bằng `python scripts/ma_bam_chot.py --ghi` trên máy có mô hình.

## Câu trả lời mẫu khi hội đồng hỏi "Log huấn luyện ở đâu?"

> Lần huấn luyện chính thức chạy trên Kaggle ngày 10/10/2026; notebook đã lưu phiên bản nên log in ra (lệnh, loss, điểm dev từng epoch, thời gian, bộ nhớ GPU) không sửa được và có thời gian chạy. Lần đó nhóm chưa bật W&B, nên ngày 11/10 nhóm huấn luyện lại toàn bộ 17 mô hình cùng code, dữ liệu và tham số để có đường loss chi tiết trên W&B. Lần chạy lại vẫn chọn cùng cấu hình F1-D2; chênh lệch từng mô hình nằm trong dao động giữa các seed (MRR@10 dev cặp chênh trung bình +0,0014, lớn nhất 0,012). Mô hình đánh giá test và dùng trong hệ thống là của lần 10/10 – nhóm kiểm được bằng train_log và bằng điểm dev mà Chương 16 ghi lại, trùng đến từng chữ số.

Lưu ý khi trả lời: không nói đường loss W&B là của mô hình đã test; nói rõ là của lần chạy lại.
