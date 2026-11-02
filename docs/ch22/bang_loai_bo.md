# Bảng loại bỏ thành phần – tập test (Ch.22, mục 22.3)

Phần 1 chép NGUYÊN từ `docs/ch21/ket_qua_test.md` (sinh bởi `finetune/ch21_thong_ke.py`), không sửa số. Phần 2–3 là ghi chú và cột bổ sung.

## 1. Bảng gốc (chép nguyên)

### Bảng loại bỏ (Ch.22) – chênh lệch so với P (hệ − P), KTC 95%

| Cấu hình | Phủ đầy đủ | Phủ đầy đủ (mục tiêu) | Trích dẫn P | Trích dẫn R | Tỉ lệ câu còn lỗi | Dùng lại P |
|---|---|---|---|---|---|---|
| − đồ thị (RAG cùng ngân sách) | -0,0169 [-0.0367, 0.001] | -0,0199 [-0.0597, 0.0149] | 0,0073 [-0.0056, 0.0213] | 0,006 [-0.0149, 0.0268] | 0,0 [0.0, 0.0] | 133 |
| − BM25 (chỉ vector, có đồ thị) | -0,0525 [-0.0912, -0.0174] | -0,0197 [-0.0714, 0.0296] | -0,0073 [-0.0584, 0.0424] | -0,0367 [-0.0809, 0.0069] | 0,0 [0.0, 0.0] | 0 |
| − fine-tune (M2 e5) | -0,1216 [-0.1819, -0.0599] | -0,0488 [-0.1269, 0.0264] | -0,0606 [-0.1186, -0.0008] | -0,119 [-0.1885, -0.0466] | 0,0 [0.0, 0.0] | 0 |
| − tiền xử lý câu hỏi (chỉ NFC) | 0,0 [0.0, 0.0] | 0,0 [0.0, 0.0] | 0,0006 [-0.0026, 0.0046] | 0,0 [0.0, 0.0] | 0,0 [0.0, 0.0] | 159 |
| − BM25 − đồ thị (RAG chỉ vector) | -0,0564 [-0.0971, -0.0181] | -0,0072 [-0.0619, 0.0463] | -0,0107 [-0.0615, 0.0399] | -0,0437 [-0.0883, -0.0025] | 0,0 [0.0, 0.0] | 0 |
| − toàn bộ truy hồi (hỏi thẳng LLM) | – | – | -0,5481 [-0.6081, -0.4887] | -0,7684 [-0.8254, -0.7093] | 0,0 [0.0, 0.0] | 0 |

Dòng "− kiểm tra trích dẫn" = RQ3 ở trên (bản nháp đầu của P).

Ghi chú: p một phía = tỉ lệ lần lấy mẫu bootstrap mà hệ thứ nhất KHÔNG hơn hệ thứ hai (như Ch.18). "Đạt kiểm tra" không có nghĩa là đúng; xem thêm điểm người chấm (human_eval.py).

## 2. Ghi chú thêm

- **− kiểm tra trích dẫn** = RQ3 (bản nháp đầu của P). Số liệu chép nguyên từ cùng file:

### RQ3 – Kiểm tra trích dẫn (trong P: bản nháp đầu vs bản cuối)

- Câu có lỗi E1–E8: nháp 39/177, cuối 0/177; McNemar b = 39, c = 0, p = 0,0.
- Độ chính xác trích dẫn, cuối − nháp: {'n': 168, 'chenh': 0.0105, 'ktc95_chenh': [-0.0153, 0.0342], 'p_mot_phia': 0.2005, 'thang': 16, 'thua': 11, 'hoa': 141}

- **− re-ranker:** không áp dụng (cấu hình chốt Ch.18 không có re-ranker).
- **− lọc hiệu lực:** không chạy (RQ4 đã lược).
- **A3 (− tiền xử lý câu hỏi, chỉ NFC):** cột "Dùng lại P" = 159/177, tức 18 câu có prompt khác P và được gọi LLM lại (`finetune/ch21_chay.py`, cơ chế `dung_lai_tu_P`). Trong 18 câu này, đối chiếu `data/runs/e2e_A3_test.jsonl` với `data/runs/e2e_P_test.jsonl` (tệp riêng): ngữ cảnh khác P 0 câu; câu trả lời khác P 10 câu (Q004, Q033, Q036, Q040, Q064, Q094, Q099, Q102, Q138, Q214); danh sách trích khác P 6 câu (Q004, Q036, Q040, Q094, Q138, Q214); trạng thái từ chối khác P 0 câu. Vì vậy chênh lệch của A3 chỉ đến từ tối đa 10/177 câu.
- **B1 (− đồ thị):** "Dùng lại P" = 133/177 (P không đính kèm đoạn đồ thị nào ở 133 câu đó, prompt giống hệt).

## 3. Điểm chấm câu trả lời P và B1

Nguồn: `docs/ch21/phieu_cham_ket_qua_duyet.json` (tệp riêng; mã băm trong `docs/ch21/ma_bam_tep_rieng.txt`). **Claude chấm, nhóm không sửa:** tỷ lệ phiếu bị sửa của cả hai người duyệt = 0,0 và 0,0 (cách làm: `docs/ch21/ke_hoach_cham_claude.md`, mục 4). Thang 0–2, n = 100 câu có cả P và B1 (200 phiếu). Chênh lệch tính theo **P − B1** như trong file nguồn (ngược dấu với Phần 1, nơi là hệ − P); KTC 95% bootstrap 2000 lần, seed 42.

| Tiêu chí | TB P | TB B1 | Chênh P − B1 | KTC 95% |
|---|---|---|---|---|
| Đúng nội dung | 1,63 | 1,64 | -0,01 | [-0,05; 0,03] |
| Giữ điều kiện | 1,46 | 1,48 | -0,02 | [-0,06; 0,02] |
| Trích dẫn hỗ trợ | 1,67 | 1,66 | 0,01 | [-0,02; 0,04] |
| Trả lời đúng trọng tâm | 1,71 | 1,74 | -0,03 | [-0,08; 0,02] |

Các cấu hình khác (A1, A2, A3, B1v, B0) không được chấm câu trả lời: chưa có.
