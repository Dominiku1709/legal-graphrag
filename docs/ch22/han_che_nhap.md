# Hạn chế (Ch.22)
Claude soạn từ số liệu, nhóm đã duyệt ngày 02/11/2026.

Mỗi hạn chế kèm một số liệu và file nguồn. Số đếm trên tập test chỉ ghi qid, không chép câu hỏi hay câu trả lời.

## A. Cách gán nhãn và chấm

1. **Nhãn nguyên nhân gốc do Claude đề xuất, nhóm chấp nhận toàn bộ.** 127 câu của P được gán nhãn (`docs/ch22/nguyen_nhan_goc_test.md`). Không có ghi nhận duyệt từng câu. Không làm xem chéo mù: 36 câu được đánh dấu `xem_cheo` (30% câu lỗi, seed 2026, `finetune/ch22_quy_loi.py`) chưa có người thứ hai xem lại. Vì vậy không đo được mức khớp (kappa) giữa người gán nhãn.
2. **Danh mục nguyên nhân ban đầu chưa đủ.** 75/127 câu (59%) mang nhãn `khac`. Năm nhóm con được thêm sau khi đọc dữ liệu, không có trong danh mục ban đầu, và chưa được duyệt riêng (`docs/ch22/nguyen_nhan_goc_test.md`, mục 2).
3. **Hai câu nghi lỗi đáp án chưa kiểm chứng.** Q039, Q142 có nhãn `loi_du_lieu_dap_an`; Claude nghi ngờ, chưa có người đối chiếu. Tập test không sửa (Ch.22, mục 22.2).
4. **Chấm câu trả lời: Claude đề xuất, người duyệt không sửa phiếu nào.** Tỷ lệ phiếu bị sửa là 0,0 ở cả hai người duyệt. Kappa Bắc–Phúc, Claude–Bắc, Claude–Phúc đều bằng 1,0 ở cả 4 tiêu chí (`docs/ch21/phieu_cham_ket_qua_duyet.json`). Kappa 1,0 trong điều kiện người duyệt thấy điểm Claude trước nên không chứng minh được độ tin cậy giữa hai người chấm độc lập (neo theo – anchoring; `docs/ch21/ke_hoach_cham_claude.md`, mục 4). Claude cũng không mù hoàn toàn: đã thấy kết quả NB10 và tham gia soạn hệ thống.
5. **Chấm câu trả lời chỉ trên mẫu và chỉ hai hệ.** 100 câu × 2 hệ (P, B1) = 200 phiếu (`docs/ch21/phieu_cham_ket_qua_duyet.json`). Các cấu hình A1, A2, A3, B1v, B0 không có điểm chấm.

## B. Kết quả

6. **Tác dụng của đồ thị nhỏ, không chắc chắn.** P − B1 về phủ đầy đủ trên 168 câu là 0,0169, KTC 95% [-0,001; 0,0367]. Trên nhóm mục tiêu (67 câu) là 0,0199, KTC 95% [-0,0149; 0,0597], thắng/thua/hòa 5/2/60 (`docs/ch21/ket_qua_test.md`, RQ2). 133/177 câu B1 dùng lại nguyên kết quả P vì đồ thị không thêm đoạn nào (`docs/ch21/ket_qua_test.md`, bảng loại bỏ). Điểm chấm P − B1 ở cả 4 tiêu chí đều có KTC 95% chứa 0, từ [-0,08; 0,02] đến [-0,02; 0,04] (`docs/ch22/bang_loai_bo.md`, mục 3).
7. **Trích dẫn vẫn là công đoạn lỗi nhiều nhất.** 65/177 câu P (37%) dừng ở công đoạn `trich_dan` (`docs/ch22/phan_bo_loi_test.md`). Độ chính xác trích dẫn của P là 0,5481 (`docs/ch21/ket_qua_test.md`). Trong nhãn `khac`, 53 câu là trích thừa hoặc trích không hỗ trợ ý (`docs/ch22/nguyen_nhan_goc_test.md`).
8. **"Đạt kiểm tra trích dẫn" không có nghĩa là đúng.** Ở P, số câu có lỗi E1–E8 giảm từ 39 (bản nháp) xuống 0 (bản cuối). Tuy vậy, 39 câu phải sinh lại và 15 câu dùng câu trả lời dự phòng (`docs/ch21/ket_qua_test.md`, `sinh_lai`, `du_phong`). Độ chính xác trích dẫn bản cuối − bản nháp là 0,0105, KTC 95% [-0,0153; 0,0342] (RQ3, cùng file).
9. **Ngữ cảnh v1 cắt mất mục con.** 10 câu P sai hoặc thiếu ý vì ngữ cảnh chỉ có câu dẫn hoặc một phần các điểm, khoản (`docs/ch22/nguyen_nhan_goc_test.md`, nhóm con "ngữ cảnh thiếu mục con").
10. **Từ chối chưa ổn định.** P từ chối đúng 6/9 câu ngoài phạm vi và từ chối nhầm 6/168 câu có căn cứ (`docs/ch21/ket_qua_test.md`). Chỉ có 9 câu ngoài phạm vi nên tỷ lệ từ chối đúng rất kém chắc chắn. Trong 6 câu từ chối nhầm, 5 câu có nhãn `tu_vung_khac_tu` (`docs/ch22/nguyen_nhan_goc_test.md`).
11. **Truy hồi tầng 1 còn bỏ sót.** 8/177 câu P có căn cứ chính không nằm trong top-50 tầng 1. 27/177 câu có căn cứ trong top-50 nhưng không vào ngữ cảnh (`docs/ch22/phan_bo_loi_test.md`). Recall@10 tầng 1 là 0,8695 (`docs/ch21/ket_qua_test.md`).

## C. Phạm vi thí nghiệm

12. **Bảng loại bỏ chưa đủ thành phần.** Không có dòng re-ranker vì cấu hình chốt Ch.18 không có re-ranker. Không chạy lọc hiệu lực vì RQ4 đã lược (`docs/ch22/bang_loai_bo.md`).
13. **Đóng góp của tiền xử lý câu hỏi (A3) gần như không đo được.** Chỉ 18/177 câu có prompt khác P. Trong đó 10 câu có câu trả lời khác và 0 câu có ngữ cảnh khác (`docs/ch22/bang_loai_bo.md`, mục 2).
14. **Một lần chạy, một tập test nhỏ.** 177 câu, trong đó 168 câu có căn cứ. Chạy một lần trên NB10, temperature 0, seed 42 (`docs/ch21/ket_qua_test.md`; `CLAUDE.md`, luật 2–3). Không có độ biến thiên giữa các lần chạy.
15. **Độ trễ.** Thời gian trả lời của P trung bình 14,19 giây, p95 là 29,67 giây trong môi trường NB10 (`docs/ch21/ket_qua_test.md`). Chưa đo trên máy demo.
16. **Bộ quy lỗi tự động có lúc gán sai công đoạn.** Ví dụ Q022: công đoạn ghi `truy_hoi_tang1` dù đồ thị đã đưa căn cứ L91_2025.D8.K5 vào ngữ cảnh và câu trả lời đúng (`docs/ch22/vi_du_test.md`). Nhóm con "lỗi độ đo / quy công đoạn" có 2 câu (`docs/ch22/nguyen_nhan_goc_test.md`).
