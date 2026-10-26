# Bảng 19.2 – Lỗi trích dẫn trên DEV (sinh_v1_qwen2b)

Mô hình ollama:qwen3.5:2b; prompt v1; 50 câu dev. Sinh bởi `finetune/ch19_danh_gia.py`. Chỉ dev, đã được nhìn khi soạn prompt → lạc quan; RQ3 lấy từ test ở Chương 21.

| Chỉ số | Trước kiểm tra (bản nháp 1) | Sau chính sách 19.4 |
|---|---|---|
| Câu có lỗi E1–E4 | 5/50 (10%) | 0/50 (0%) |
| Câu có lỗi bất kỳ (E1–E8) | 16/50 (32%) | 0/50 (0%) |
| Câu có lỗi bắt bằng đồ thị (E1, E3) | 1/50 (2%) | 0/50 (0%) |
| E1 mã không tồn tại | 1/50 (2%) | 0/50 (0%) |
| E2 mã ngoài ngữ cảnh | 0/50 (0%) | 0/50 (0%) |
| E3 văn bản hết hiệu lực | 0/50 (0%) | 0/50 (0%) |
| E4 con số sai | 4/50 (8%) | 0/50 (0%) |
| E5 phủ định lệch | 6/50 (12%) | 0/50 (0%) |
| E6 nội dung không có trong đoạn | 7/50 (14%) | 0/50 (0%) |
| E7 chủ thể sai | 1/50 (2%) | 0/50 (0%) |
| E8 chế tài không có trong đoạn (mới) | 0/50 (0%) | 0/50 (0%) |
| W1 câu không trích dẫn | 16/50 (32%) | 10/50 (20%) |
| W2 hỗ trợ từ vựng thấp | 4/50 (8%) | 3/50 (6%) |
| W3 bỏ ngoại lệ | 3/50 (6%) | 1/50 (2%) |
| W4 câu từ chối tự viết (mới) | 0/50 (0%) | 0/50 (0%) |

| Chính sách 19.4 | Số câu |
|---|---|
| Đạt ngay lần 1 | 34/50 (68%) |
| Phải sinh lại | 16/50 (32%) |
| Sinh lại thì đạt | 7/16 |
| Dùng dự phòng (trích nguyên văn) | 9/50 (18%) |
| Trạng thái cuối: trả lời / dự phòng / từ chối | 37 / 9 / 4 |
| Trả lời một phần + câu từ chối (vẫn được kiểm tra), trước / sau | 5 / 4 |

| So với đáp án (câu có căn cứ) | Trước | Sau |
|---|---|---|
| Độ chính xác trích dẫn | 0.490 | 0.472 |
| Độ phủ trích dẫn | 0.615 | 0.594 |
| Câu không trích mã nào | 4 | 4 |

Từ chối đúng (ngoài phạm vi): 1/2; từ chối nhầm (trong phạm vi): 3/48. Dev chỉ có 2 câu ngoài phạm vi nên tỉ lệ từ chối đúng chưa có ý nghĩa thống kê.
Token trung bình mỗi câu (cộng mọi lần gọi): vào 1326, ra 168; thời gian trung bình 12.0 s/câu.
