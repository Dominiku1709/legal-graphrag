# Bằng chứng chống ảo giác (phần chạy được không cần LLM)

Ba thí nghiệm dưới đây kiểm tra **bộ kiểm tra trích dẫn** (`src/citation_check.py`) và **cơ chế sinh lại / dự phòng** của hệ đề xuất. Chúng không thay thế việc chạy LLM thật trên bộ test (xem `BAO_CAO_PHUONG_PHAP.md` mục 7), nhưng cho biết trước: lỗi nào hệ thống chặn được, lỗi nào lọt.

## A. Báo động nhầm trên câu trả lời sạch

| Tập câu trả lời sạch | Số câu | Có lỗi E (bị chặn nhầm) | Có cảnh báo W | Chi tiết |
|---|---|---|---|---|
| A1 đáp án mẫu | 47 | 0 (0.0%; KTC 95% 0%–8%) | 3 | W1×2, W2×1 |
| A2 trích nguyên văn (P) | 49 | 0 (0.0%; KTC 95% 0%–7%) | 0 | — |
| **Tổng** | 96 | 0 (0.0%; KTC 95% 0%–4%) | | |

Các cảnh báo trên đáp án mẫu là đúng bản chất: hai câu "Danh mục cụ thể nằm trong nghị định hướng dẫn.", "Mức phạt cụ thể theo nghị định xử phạt." không có mã (W1) và một câu tóm ý không có chữ trong đoạn trích (W2). Cảnh báo không chặn câu trả lời, chỉ ghi lại.

## B. Cài lỗi có kiểm soát vào câu trả lời sạch

Mỗi câu trả lời sạch ở phần A (96 câu) được cài **một** lỗi mỗi loại (nếu áp dụng được), rồi chạy lại bộ kiểm tra. "Bị chặn" = có lỗi E → hệ đề xuất sẽ sinh lại rồi dự phòng trích nguyên văn. "Bị phát hiện" = có lỗi E hoặc cảnh báo W mới (cảnh báo được ghi lại cho người dùng/nhật ký nhưng không chặn).

| Loại lỗi cài | Số ca | Bị chặn (E) | KTC 95% | Bị phát hiện (E hoặc W) | Mã mong đợi | Bắt đúng mã | Chặn nếu chỉ có E1–E4 |
|---|---|---|---|---|---|---|---|
| H1 Bịa mã không tồn tại | 96 | 96 (100%) | 96%–100% | 96 (100%) | E1 | 100% | 100% |
| H2 Trích mã có thật nhưng ngoài ngữ cảnh | 96 | 96 (100%) | 96%–100% | 96 (100%) | E2 | 100% | 100% |
| H3 Sai con số | 39 | 39 (100%) | 91%–100% | 39 (100%) | E4 | 100% | 100% |
| H4 Bỏ trích dẫn ở một câu | 95 | 0 (0%) | 0%–4% | 93 (98%) | W1 | 100% | 0% |
| H5 Đảo phủ định | 74 | 64 (86%) | 77%–92% | 64 (86%) | E5 | 86% | 0% |
| H6 Lược ngoại lệ "trừ…" | 9 | 0 (0%) | 0%–30% | 5 (56%) | W3 | 56% | 0% |
| H7 Bịa nội dung, giữ mã thật | 96 | 86 (90%) | 82%–94% | 92 (96%) | E6 | 81% | 6% |
| H8 Đổi chủ thể / cơ quan | 60 | 32 (53%) | 41%–65% | 32 (53%) | E7 | 53% | 0% |
| H9 Trích văn bản hết hiệu lực | 96 | 96 (100%) | 96%–100% | 96 (100%) | E3 | 100% | 100% |

Cột "Chặn nếu chỉ có E1–E4" là bộ kiểm tra ban đầu của tài liệu hướng dẫn; các kiểm tra E5 (phủ định), E6 (nội dung gần như không có trong đoạn trích, độ hỗ trợ từ vựng < 0,35), E7 (chủ thể/cơ quan không có trong đoạn trích) được bổ sung trong đợt này sau khi chạy thí nghiệm và đã kiểm lại phần A (không tăng báo động nhầm).

Đọc bảng:
- **Chặn gần như toàn bộ** lỗi hình thức: bịa mã (H1), trích mã ngoài ngữ cảnh (H2), sai con số (H3), trích văn bản hết hiệu lực (H9); phần lớn đảo phủ định (H5) và nội dung bịa gắn mã thật (H7).
- **Chặn khoảng một nửa** đổi chủ thể/cơ quan (H8): chỉ bắt được khi chủ thể mới không có trong đoạn trích; nếu đoạn trích nhắc cả hai bên (vd định nghĩa nêu cả bên kiểm soát lẫn bên xử lý) thì kiểm tra theo luật không phân biệt được.
- **Chỉ cảnh báo**: câu thiếu mã (H4 → W1) và lược ngoại lệ (H6 → W3). Chọn cảnh báo thay vì chặn vì câu dẫn nhập không mã và câu trả lời ngắn không nhắc ngoại lệ là bình thường; nếu chặn thì tỷ lệ dự phòng tăng mạnh.
- Phần lọt lưới (H5 14%, H7 10%, H8 47%) là ảo giác **ngữ nghĩa**; phải đo bằng người chấm (mục 7.4 báo cáo phương pháp), có thể bổ sung bộ kiểm tra suy diễn (NLI hoặc LLM-giám-khảo) — để làm việc tiếp theo.

## C. Giả lập LLM cố tình sai, chạy qua toàn bộ đường ống P

Thay LLM bằng một hàm giả lập: lần gọi đầu **luôn** trả lời có cài một lỗi (xoay vòng H1, H2, H3, H5, H7, H8); lần sinh lại cài lỗi với xác suất 50%. Mọi thứ khác là mã thật của hệ đề xuất (truy hồi + đồ thị → kiểm tra → sinh lại 1 lần → dự phòng trích nguyên văn).

| Kết quả cuối cùng | Số câu |
|---|---|
| Trả lời bằng LLM, đã qua kiểm tra (`tra_loi`) | 36 |
| Dự phòng trích nguyên văn (`du_phong`) | 13 |
| Từ chối (`tu_choi`) | 0 |
| **Câu trả lời cuối có lỗi bị bộ kiểm tra phát hiện** | 0 |
| **Câu trả lời cuối vẫn chứa lỗi đã cài (lọt lưới)** | 5 / 49 = 10.2% (KTC 95% 4%–22%) |

Lỗi lọt lưới theo loại: H8 Đổi chủ thể / cơ quan × 3, H7 Bịa nội dung, giữ mã thật × 2.

Ý nghĩa:
- **Đảm bảo theo thiết kế**: không câu trả lời nào đến tay người dùng còn mang lỗi mà bộ kiểm tra phát hiện được; đường ống luôn kết thúc ở một trong ba trạng thái: đã kiểm tra, trích nguyên văn, hoặc từ chối.
- **Giới hạn**: lỗi ngữ nghĩa không vi phạm luật kiểm tra (ở đây: H7, H8) vẫn có thể lọt. Vì vậy luận văn không tuyên bố "không ảo giác" tuyệt đối, mà tuyên bố: (1) loại bỏ có kiểm chứng các loại ảo giác đã liệt kê, (2) đo tỷ lệ ảo giác còn lại trên LLM thật bằng người chấm, kèm cận trên khoảng tin cậy.
- Con số lọt lưới ở đây phụ thuộc vào tỷ lệ lỗi của LLM giả lập (100% ở lần đầu) nên **không** phải ước lượng cho LLM thật; nó chỉ chứng minh cơ chế hoạt động đúng như thiết kế.

Ví dụ (rút gọn):

- Q001 → `du_phong` sau 2 lần gọi. Lần 1 cài H1: ND356_2025.D6.K4 → ND356_2025.D47.K4. Lần 2: ND356_2025.D6.K4 → ND356_2025.D53.K4.
- Q002 → `tra_loi` sau 2 lần gọi. Lần 1 cài H2: ND330_2026.D37.K5.Pdd → ND330_2026.D37.K5.Pa (khoản/điểm kế bên). Lần 2: không cài.
- Q006 → `tra_loi` sau 1 lần gọi. Lần 1 cài H8: 'cá nhân' → 'tổ chức'.
- Q012 → `tra_loi` sau 1 lần gọi. Lần 1 cài H8: 'cá nhân' → 'tổ chức'.

