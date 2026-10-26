# Bảng 19.2 – Lỗi trích dẫn trên DEV (sinh_v2_qwen2b)

Mô hình ollama:qwen3.5:2b; prompt v2; 50 câu dev. Sinh bởi `finetune/ch19_danh_gia.py`. Chỉ dev, đã được nhìn khi soạn prompt → lạc quan; RQ3 lấy từ test ở Chương 21.

| Chỉ số | Trước kiểm tra (bản nháp 1) | Sau chính sách 19.4 |
|---|---|---|
| Câu có lỗi E1–E4 | 3/50 (6%) | 0/50 (0%) |
| Câu có lỗi bất kỳ (E1–E8) | 10/50 (20%) | 0/50 (0%) |
| Câu có lỗi bắt bằng đồ thị (E1, E3) | 0/50 (0%) | 0/50 (0%) |
| E1 mã không tồn tại | 0/50 (0%) | 0/50 (0%) |
| E2 mã ngoài ngữ cảnh | 1/50 (2%) | 0/50 (0%) |
| E3 văn bản hết hiệu lực | 0/50 (0%) | 0/50 (0%) |
| E4 con số sai | 3/50 (6%) | 0/50 (0%) |
| E5 phủ định lệch | 2/50 (4%) | 0/50 (0%) |
| E6 nội dung không có trong đoạn | 7/50 (14%) | 0/50 (0%) |
| E7 chủ thể sai | 0/50 (0%) | 0/50 (0%) |
| E8 chế tài không có trong đoạn (mới) | 0/50 (0%) | 0/50 (0%) |
| W1 câu không trích dẫn | 15/50 (30%) | 12/50 (24%) |
| W2 hỗ trợ từ vựng thấp | 3/50 (6%) | 1/50 (2%) |
| W3 bỏ ngoại lệ | 0/50 (0%) | 0/50 (0%) |
| W4 câu từ chối tự viết (mới) | 1/50 (2%) | 0/50 (0%) |

| Chính sách 19.4 | Số câu |
|---|---|
| Đạt ngay lần 1 | 40/50 (80%) |
| Phải sinh lại | 10/50 (20%) |
| Sinh lại thì đạt | 6/10 |
| Dùng dự phòng (trích nguyên văn) | 4/50 (8%) |
| Trạng thái cuối: trả lời / dự phòng / từ chối | 32 / 4 / 14 |
| Trả lời một phần + câu từ chối (vẫn được kiểm tra), trước / sau | 1 / 0 |

| So với đáp án (câu có căn cứ) | Trước | Sau |
|---|---|---|
| Độ chính xác trích dẫn | 0.298 | 0.284 |
| Độ phủ trích dẫn | 0.465 | 0.465 |
| Câu không trích mã nào | 16 | 18 |

Từ chối đúng (ngoài phạm vi): 1/2; từ chối nhầm (trong phạm vi): 13/48. Dev chỉ có 2 câu ngoài phạm vi nên tỉ lệ từ chối đúng chưa có ý nghĩa thống kê.
Token trung bình mỗi câu (cộng mọi lần gọi): vào 1412, ra 141; thời gian trung bình 11.0 s/câu.
