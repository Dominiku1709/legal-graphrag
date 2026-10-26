# Bảng 19.2 – Lỗi trích dẫn trên DEV (sinh_v2nc_qwen4b)

Mô hình ollama:qwen3.5:4b; prompt v2; 50 câu dev. Sinh bởi `finetune/ch19_danh_gia.py`. Chỉ dev, đã được nhìn khi soạn prompt → lạc quan; RQ3 lấy từ test ở Chương 21.

| Chỉ số | Trước kiểm tra (bản nháp 1) | Sau chính sách 19.4 |
|---|---|---|
| Câu có lỗi E1–E4 | 1/50 (2%) | 0/50 (0%) |
| Câu có lỗi bất kỳ (E1–E8) | 7/50 (14%) | 0/50 (0%) |
| Câu có lỗi bắt bằng đồ thị (E1, E3) | 1/50 (2%) | 0/50 (0%) |
| E1 mã không tồn tại | 1/50 (2%) | 0/50 (0%) |
| E2 mã ngoài ngữ cảnh | 0/50 (0%) | 0/50 (0%) |
| E3 văn bản hết hiệu lực | 0/50 (0%) | 0/50 (0%) |
| E4 con số sai | 0/50 (0%) | 0/50 (0%) |
| E5 phủ định lệch | 4/50 (8%) | 0/50 (0%) |
| E6 nội dung không có trong đoạn | 1/50 (2%) | 0/50 (0%) |
| E7 chủ thể sai | 1/50 (2%) | 0/50 (0%) |
| E8 chế tài không có trong đoạn (mới) | 0/50 (0%) | 0/50 (0%) |
| W1 câu không trích dẫn | 4/50 (8%) | 4/50 (8%) |
| W2 hỗ trợ từ vựng thấp | 2/50 (4%) | 1/50 (2%) |
| W3 bỏ ngoại lệ | 0/50 (0%) | 0/50 (0%) |
| W4 câu từ chối tự viết (mới) | 1/50 (2%) | 0/50 (0%) |

| Chính sách 19.4 | Số câu |
|---|---|
| Đạt ngay lần 1 | 43/50 (86%) |
| Phải sinh lại | 7/50 (14%) |
| Sinh lại thì đạt | 3/7 |
| Dùng dự phòng (trích nguyên văn) | 4/50 (8%) |
| Trạng thái cuối: trả lời / dự phòng / từ chối | 41 / 4 / 5 |
| Trả lời một phần + câu từ chối (vẫn được kiểm tra), trước / sau | 1 / 0 |

| So với đáp án (câu có căn cứ) | Trước | Sau |
|---|---|---|
| Độ chính xác trích dẫn | 0.471 | 0.483 |
| Độ phủ trích dẫn | 0.726 | 0.726 |
| Câu không trích mã nào | 3 | 3 |

Từ chối đúng (ngoài phạm vi): 2/2; từ chối nhầm (trong phạm vi): 3/48. Dev chỉ có 2 câu ngoài phạm vi nên tỉ lệ từ chối đúng chưa có ý nghĩa thống kê.
Token trung bình mỗi câu (cộng mọi lần gọi): vào 1479, ra 198; thời gian trung bình 12.7 s/câu.

Lặp lại (cùng mô hình, temperature 0): 10/10 câu có bản nháp 1 giống hệt.
