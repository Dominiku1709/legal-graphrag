# Việc để sau (ghi 24/10/2026)

## Phần A – Bằng chứng huấn luyện cho buổi bảo vệ (Bắc chọn làm sau Ch.20)

Bối cảnh: NB2 "notebook2" (Version 1, 10/10/2026) là lần chạy CHÍNH THỨC – mô hình F1-D2-s42 của lần này đã chạy test RQ1 (NB3, 11/10). Lần này quên W&B nên nhóm chạy lại "notebook2v5" (11/10) có W&B, KHÔNG chạy test. Nhóm chốt 24/10: dùng v2 (Version 1) làm chính thức.

Đã đối chiếu (24/10):
- train_logs_v2.rar (file ngày 10/10) = Version 1; train_logs_v2_5.rar (11/10) = v5.
- 17 mô hình: MRR@10 dev (cặp) chênh trung bình +0,0014 (v5 − v2), lớn nhất 0,012; v5 cao hơn 10/17, thấp hơn 7/17.
- Cả hai lần đều chọn cấu hình F1-D2; seed trung vị: s42 (v2) và s43 (v5).
- F2-D2-s42.rar Bắc gửi 24/10 là của v5 (accuracy@1 = 0,332159…; v2 = 0,330649…).
- Output notebook Version 1 có log loss (2 điểm/lần chạy, D1 không có) + điểm dev từng epoch cho 17 lần chạy.

Việc cần làm:
1. Đưa vào repo docs/ch15/bang_chung/: notebook2.ipynb (Version 1, có output), notebook2v5.ipynb, train_logs_v2 + v2_5, ket_qua_nb2_nhe.zip, ket_qua_nb2_v5.zip, ket_qua_nb3_test.zip; link Kaggle Version 1.
2. Script trích log Version 1 từ output notebook -> CSV (loss, điểm dev theo epoch, 17 lần) + biểu đồ F1-D2-s42.
3. Bảng so Version 1 / v5 theo từng mô hình -> phụ lục "kiểm tra tái lập" (v2 là chính thức).
4. Ghi SHA-256 của F1-D2-s42 (Version 1) khi có file.
5. Đoạn trả lời mẫu "log huấn luyện ở đâu?": 4 nguồn (notebook Version 1, ket_qua_nb2_nhe.zip, train_log trong ket_qua_nb3_test.zip, W&B v5).
6. (Tùy chọn) Đưa log Version 1 lên W&B, ghi rõ "nhập lại từ log notebook 10/10".

## Sau Ch.20
- Docker (Bắc nhờ nhắc): docker compose = ollama (ghim 0.40.6) + api FastAPI + web; mô hình để ở volume.
- Frontend + backend riêng (nhóm đã chọn), sau khi lõi AI qua kiểm thử.
