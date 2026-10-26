# G1 – Chương 19: quyết định dùng ngữ cảnh v1 hay v2 (sau khi sửa lỗi câu dẫn, 25/10)

## Bạn làm tay (trên Kaggle)

1. Nhóm đọc `docs/ch19/bien_ban_ngu_canh_v2.md` mục 4 và đồng ý với quy tắc quyết định **trước khi** chạy NB9c.
2. Trên Kaggle, chọn Datasets → New Dataset, upload `kaggle_nb9c.zip` (đã gửi trước đó), đặt tên `legal-graphrag-nb9c`.
3. Tạo Notebook mới:
   - File → Import Notebook → chọn `notebooks/nb9c_ngu_canh_v2.ipynb`.
   - Bên phải: Accelerator **GPU T4**, Internet **On**.
   - Add Input → chọn dataset `legal-graphrag-nb9c`.
4. Bấm Save Version → Save & Run All (khoảng 15–25 phút). Xong thì vào tab Output, tải `ket_qua_nb9c_ngu_canh_v2.zip` về Downloads.

## Prompt cho Claude Code (bước 1: tự động)

```
Giai đoạn G1 (Chương 19). Đọc CLAUDE.md và docs/ch19/bien_ban_ngu_canh_v2.md (mục 4) trước.
File kết quả Kaggle: ket_qua_nb9c_ngu_canh_v2.zip trong Downloads.

1. Mở zip, liệt kê nội dung. Chép các file sinh_v2nc_qwen4b*.jsonl, sinh_v2nc_qwen4b*.meta.json, danh_gia_v2nc_qwen4b*.json/.md,
   log_nb9c.txt, moi_truong_nb9c.txt, ollama_serve.log vào finetune/ket_qua/ch19/.
   Zip cũng chứa các file v1 cùng tên (sinh_v2_qwen4b*.jsonl, danh_gia_v2_qwen4b.*): KHÔNG chép đè. Chỉ so:
   sinh_v2_qwen4b.jsonl phải giống hệt bản trong repo (đây là đầu vào NB9c mang theo). danh_gia_v2_qwen4b.* được NB9c
   tính lại không có phần "lặp", nên chỉ được khác ở phần "lap"; các số khác phải trùng. Lệch ở chỗ khác thì DỪNG và báo.
2. Kiểm tra meta: model qwen3.5:4b, prompt v2, ngu_canh v2, trich v2, 50 câu, keep_alive 0. Báo phiên bản Ollama trên Kaggle.
3. python finetune/ch19_quyet_dinh_v2.py kiem
   In bảng 3 tiêu chí tự động (v2 so với v1) và số câu có câu trả lời khác nhau. Script tạo docs/ch19/phieu_doc_v2.xlsx
   và phieu_doc_v2_khoa.json.
4. Báo kết quả lặp 10 câu (độ ổn định) từ danh_gia_v2nc_qwen4b.json.
5. git add các file kết quả + phiếu (KHÔNG add phieu_doc_v2_khoa.json vào thư mục chia sẻ cho người đọc), commit
   "Ch19: ket qua NB9c ngu canh v2 + phieu doc". Không push.
KHÔNG tự kết luận v1 hay v2. Chỉ báo số liệu.
```

## Bạn làm tay (đọc phiếu)

Gửi `docs/ch19/phieu_doc_v2.xlsx` cho người đọc (theo biên bản; ví dụ Minh). Không gửi file khóa. Mỗi câu chấm A và B: 1 = sai hoặc mất nghĩa, 0 = không. Đọc xong, lưu thành `docs/ch19/phieu_doc_v2_<tên>.xlsx`.

## Prompt cho Claude Code (bước 2: đếm phiếu, sau khi đã có phiếu đã chấm)

```
G1 bước 2. Phiếu đã chấm: docs/ch19/phieu_doc_v2_<tên>.xlsx.
1. python finetune/ch19_quyet_dinh_v2.py dem docs/ch19/phieu_doc_v2_<tên>.xlsx
2. Tổng hợp 4 tiêu chí thành một bảng ngắn trong chat (v2 so với v1, đạt hay không đạt). Không tự quyết.
3. Chờ tôi báo quyết định của nhóm. Sau đó:
   - Thêm mục "5. Quyết định (ngày …)" vào docs/ch19/bien_ban_ngu_canh_v2.md: số liệu 4 tiêu chí kèm đường dẫn file;
     dòng quyết định và tên người quyết định ĐỂ TRỐNG cho nhóm tự viết.
   - Nếu nhóm chọn v1 cho ngữ cảnh: đề xuất sửa đúng một dòng NGU_CANH_VERSION = "v1" trong src/answer_gen.py (giữ
     TRICH_VERSION = "v2" theo biên bản). Chỉ sửa khi tôi đồng ý. Sau đó chạy pytest.
   - Ghi SHA-1 mới của src/answer_gen.py (git hash-object) vào biên bản.
4. pytest, commit "Ch19: quyet dinh ngu canh <v1/v2>". Không push.
```
