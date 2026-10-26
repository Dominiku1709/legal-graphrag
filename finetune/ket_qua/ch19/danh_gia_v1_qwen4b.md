# Bảng 19.2 – Lỗi trích dẫn trên DEV (sinh_v1_qwen4b)

Mô hình ollama:qwen3.5:4b; prompt v1; 50 câu dev. Sinh bởi `finetune/ch19_danh_gia.py`. Chỉ dev, đã được nhìn khi soạn prompt → lạc quan; RQ3 lấy từ test ở Chương 21.

| Chỉ số | Trước kiểm tra (bản nháp 1) | Sau chính sách 19.4 |
|---|---|---|
| Câu có lỗi E1–E4 | 2/50 (4%) | 0/50 (0%) |
| Câu có lỗi bất kỳ (E1–E8) | 8/50 (16%) | 0/50 (0%) |
| Câu có lỗi bắt bằng đồ thị (E1, E3) | 1/50 (2%) | 0/50 (0%) |
| E1 mã không tồn tại | 1/50 (2%) | 0/50 (0%) |
| E2 mã ngoài ngữ cảnh | 0/50 (0%) | 0/50 (0%) |
| E3 văn bản hết hiệu lực | 0/50 (0%) | 0/50 (0%) |
| E4 con số sai | 1/50 (2%) | 0/50 (0%) |
| E5 phủ định lệch | 4/50 (8%) | 0/50 (0%) |
| E6 nội dung không có trong đoạn | 2/50 (4%) | 0/50 (0%) |
| E7 chủ thể sai | 0/50 (0%) | 0/50 (0%) |
| E8 chế tài không có trong đoạn (mới) | 1/50 (2%) | 0/50 (0%) |
| W1 câu không trích dẫn | 11/50 (22%) | 8/50 (16%) |
| W2 hỗ trợ từ vựng thấp | 7/50 (14%) | 9/50 (18%) |
| W3 bỏ ngoại lệ | 2/50 (4%) | 2/50 (4%) |
| W4 câu từ chối tự viết (mới) | 2/50 (4%) | 2/50 (4%) |

| Chính sách 19.4 | Số câu |
|---|---|
| Đạt ngay lần 1 | 42/50 (84%) |
| Phải sinh lại | 8/50 (16%) |
| Sinh lại thì đạt | 5/8 |
| Dùng dự phòng (trích nguyên văn) | 3/50 (6%) |
| Trạng thái cuối: trả lời / dự phòng / từ chối | 44 / 3 / 3 |
| Trả lời một phần + câu từ chối (vẫn được kiểm tra), trước / sau | 10 / 8 |

| So với đáp án (câu có căn cứ) | Trước | Sau |
|---|---|---|
| Độ chính xác trích dẫn | 0.353 | 0.348 |
| Độ phủ trích dẫn | 0.757 | 0.747 |
| Câu không trích mã nào | 3 | 3 |

Từ chối đúng (ngoài phạm vi): 1/2; từ chối nhầm (trong phạm vi): 2/48. Dev chỉ có 2 câu ngoài phạm vi nên tỉ lệ từ chối đúng chưa có ý nghĩa thống kê.
Token trung bình mỗi câu (cộng mọi lần gọi): vào 1181, ra 272; thời gian trung bình 16.3 s/câu.
