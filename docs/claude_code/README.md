# Việc còn lại từ Chương 20 đến Chương 24 (lập 26/10/2026)

Lập sau khi đối chiếu tài liệu hướng dẫn Ch.20–24 (và Phụ lục C, F) với repo. Luật chung cho Claude Code nằm ở `CLAUDE.md` (Claude Code tự đọc file này).
**Cách dùng:** làm theo thứ tự G0 → G6. Với mỗi giai đoạn, làm phần "Bạn làm tay" trước, rồi mở file `Gx_*.md` tương ứng, copy khối prompt dán vào Claude Code. Xong giai đoạn nào thì đánh dấu vào bảng.

| GĐ | Chương | Việc | Ai làm | Ở đâu | Cần trước | Xong |
|---|---|---|---|---|---|---|
| G0 | – | Cập nhật code từ gói zip, chạy test | Claude Code | máy | – | ☐ |
| G1 | 19 (sửa 25/10) | **Bạn:** chạy NB9c trên Kaggle. **Claude Code:** kiểm 3 tiêu chí tự động, tạo phiếu đọc. **Người đọc:** chấm phiếu. **Nhóm:** quyết định v1/v2 | Bắc + nhóm + Claude Code | Kaggle + máy | G0 | ☐ |
| G2 | 20 | Kiểm thử lõi AI trên máy demo (truy hồi thật, 50 câu dev, câu khó, 4 tình huống demo); chụp ảnh 4 tình huống; soạn nháp đoạn README "Xử lý dữ liệu người dùng" cho Phúc | Claude Code + Bắc (ảnh) + Phúc (README) | máy (cần Ollama) | G1 | ☐ |
| G3 | 21 (trước test) | Nhóm + GVHD duyệt `docs/ch21/ke_hoach.md` (thêm dòng `DA DUYET:`); chép `qa_test.jsonl`; Claude Code chọn mẫu chấm, ghi mã băm, commit, tag, đóng gói NB10 | Nhóm/GVHD + Claude Code | máy | G1 | ☐ |
| G4 | 21 (test) | **Bạn:** chạy NB10 trên Kaggle **một lần**. **Claude Code:** nhập kết quả vào repo, commit ngay, gom bảng `ket_qua_test.md`. **Phúc, Bắc:** chấm phiếu. **Claude Code:** tính kappa và điểm | Bắc + Phúc + Claude Code | Kaggle + máy | G3 | ☐ |
| G5 | 22 | Quy lỗi về công đoạn (P, B1); nhóm điền nguyên nhân gốc và xem chéo 30%; bảng loại bỏ; 5–10 ví dụ; danh sách hạn chế | Claude Code + cả nhóm | máy | G4 | ☐ |
| G6 | 23–24 | Bảng số liệu cho báo cáo (mỗi số kèm file nguồn); phụ lục tái lập; khai báo AI; danh sách kiểm tra slide, bảo vệ, bài báo | Claude Code (gom) + nhóm (viết) | máy | G5 | ☐ |
| Sau | 20 (mở rộng) | Frontend + backend riêng, đóng gói Docker (ollama ghim 0.40.6 + API FastAPI + web; mô hình để ở volume) | nhóm quyết thời điểm | máy | G4 | ☐ |

## Việc chỉ người làm được (Claude Code không làm thay)

- Chạy notebook trên Kaggle: NB9c (G1), NB10 (G4).
- Duyệt quy tắc quyết định v1/v2 (biên bản Ch.19, mục 4). Chấm phiếu đọc ở tiêu chí 4.
- Duyệt kế hoạch Ch.21 (nhóm + GVHD), gồm việc bỏ B2 (Microsoft GraphRAG). Viết dòng `DA DUYET:`.
- Chấm người 200 phiếu (Phúc, Bắc; thêm 1 người ngoài nhóm nếu có). Kappa dưới 0,6 thì họp và chấm lại.
- Điền nguyên nhân gốc cho mọi câu lỗi; người thứ hai xem chéo 30%.
- Chụp ảnh, quay video demo ≤ 5 phút (Ch.20, mục 20.5 và 20.7).
- Xác nhận các điểm còn treo:
  - `HAN_XOA_LOG` (đang để `2026-12-31` trong `src/chatbot.py`);
  - lần chạy thứ ba không rõ nguồn trên W&B;
  - 20 câu "nháp" không nằm trong tập test.
- Viết báo cáo, slide, bài báo. Claude chỉ gom số liệu hoặc soạn nháp khi được yêu cầu, và phải khai báo theo mục 23.5.

## Mục trong tài liệu không làm (đã quyết, ghi vào báo cáo)

- RQ4 (lọc hiệu lực) đã lược bỏ: không có nút bật/tắt trong app, không có tình huống demo số 4, không có dòng "− lọc hiệu lực" trong bảng loại bỏ.
- Dòng "− re-ranker" của bảng loại bỏ không áp dụng, vì cấu hình chốt Ch.18 không có re-ranker. Ghi rõ điều này trong bảng.
- B1_5 bỏ. B2 (Microsoft GraphRAG) bỏ, là lệch proposal nên cần GVHD xác nhận.
