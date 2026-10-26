# Chương 19 – Kế hoạch đo trên DEV (ghi TRƯỚC khi chạy LLM, 16/10/2026)

Bản nháp do Claude soạn, **chờ Bắc duyệt**. Sau khi duyệt và trước khi chạy NB9 không được sửa; mọi sửa sau đó ghi ở cuối file kèm lý do.

## Cố định

- **Truy hồi:** đúng cấu hình đã chốt ở `docs/ch18/chot_cau_hinh.md`. Ngữ cảnh 50 câu dev đã kiểm: trùng khớp 48/48 với `finetune/ket_qua/ch18/ngu_canh_dev.jsonl`.
- **LLM chính:** `ollama:qwen3.5:4b` chạy trên Kaggle (GPU T4, Ollama). temperature 0, tắt suy nghĩ (`think: false`), `max_tokens` 600, `num_ctx` 8192, seed 42. Ghi phiên bản Ollama và mã băm mô hình.
- **LLM phụ:** `ollama:qwen3.5:2b`, cùng tham số. Mô hình phụ chỉ để so sánh, không dùng để chọn prompt.
- **Prompt v1:** `SYSTEM` trong `src/answer_gen.py` và `STRICT` trong `src/pipeline.py` như hiện tại (`PROMPT_VERSION = "v1"`).
- **Bộ kiểm tra:** `src/citation_check.py` như hiện tại, kể cả ngưỡng `NGUONG_E6 = 0,35`. **Không chỉnh ngưỡng theo kết quả dev** trong chương này.
- **Chính sách 19.4:** sinh lại tối đa 1 lần kèm nhắc nhở `STRICT`. Nếu vẫn lỗi thì dự phòng bằng trích nguyên văn. Cảnh báo W chỉ ghi lại.

## Đo gì (19.2)

Mỗi câu ghi 2 bản. "Trước" là bản nháp đầu tiên, tương ứng hệ không kiểm tra. "Sau" là câu trả lời cuối, sau chính sách 19.4.

- Tỉ lệ câu có lỗi E1–E4, có lỗi bất kỳ E1–E7, và từng loại lỗi riêng.
- Tách lỗi bắt bằng đồ thị (E1, E3) với lỗi bắt bằng kiểm tra khác.
- Số câu đạt ngay lần 1, phải sinh lại, phải dùng dự phòng.
- Độ chính xác và độ phủ trích dẫn so với đáp án, để nhắc rằng "đạt" chưa chắc là "đúng" (mục 19.3).
- Từ chối đúng (2 câu ngoài phạm vi) và từ chối nhầm (48 câu còn lại).
- Token và thời gian trung bình.
- **Độ ổn định:** chạy lại 10 câu đầu với mô hình chính, đếm số câu có bản nháp 1 giống hệt.

## Đọc câu trả lời và sửa prompt (19.1)

- **Mẫu 20 câu đọc**, cố định trước khi chạy: 2 câu ngoài phạm vi và 18 câu chọn bằng `random.Random(19).sample` trên 48 câu còn lại (sắp theo mã):
  Q032, Q046, Q072, Q082, Q098, Q110, Q122, Q132, Q135, Q151, Q152, Q169, Q179, Q183, Q185, Q194, Q218, Q222, Q224, Q226.
- **Người đọc là Minh.** Claude chỉ soạn phiếu. Mỗi câu chấm: nội dung đúng / một phần / sai; có giữ điều kiện, ngoại lệ không; lỗi mà bộ kiểm tra bỏ sót; đề xuất sửa prompt.
- **Chỉ sửa prompt dựa trên 20 câu này.** Mỗi vòng sửa tăng `PROMPT_VERSION`, ghi biên bản ở `docs/ch19/bien_ban_prompt.md` gồm: lỗi nào, sửa gì, ai duyệt. Sau đó chạy lại cả 50 câu.
- **Tối đa 2 vòng sửa** (đến v3) để giới hạn việc khớp theo dev.
- **Chọn prompt cuối:** bản có ít câu lỗi E1–E4 "trước" nhất trên 50 câu, với điều kiện Minh không ghi nhận nội dung kém đi trên 20 câu. Nếu hòa thì giữ bản cũ hơn.

## Tính trung thực

- 20 câu đọc được dùng để sửa prompt, nên số đo trên dev là lạc quan. RQ3 chỉ lấy từ test chạy một lần ở Chương 21.
- 19.3 (thêm kiểm tra mới): chỉ thêm khi Minh gặp lỗi kiểm được tự động. Kiểm tra mới phải có test bằng câu nguyên văn và chạy lại trên dev, rồi báo cả số trước và sau khi thêm.
- Đổi kế hoạch: từ Qwen qua Ollama trên máy nhóm (BAO_CAO_PHUONG_PHAP) sang **Qwen qua Ollama trên Kaggle** (Bắc chọn 16/10/2026). Mô hình và tham số giữ nguyên.

## Sửa sau khi ghi (16/10/2026 14:50)

- NB9 lần 1 (Bắc chạy 14:35) không sinh câu nào vì lỗi đệ quy trong `ch19_sinh_dev.py`; không có câu trả lời nào được tạo hay đọc. Đã sửa.
- Log Ollama cho thấy Qwen3.5 mặc định `presence_penalty = 1,5`; nay đặt rõ `presence_penalty = 0`, `repeat_penalty = 1` để câu trả lời chỉ phụ thuộc greedy (temperature 0) và không bị phạt khi chép lại mã, con số. Ghi trong `tham_so` của mỗi lần gọi.
- Notebook dừng ngay khi có lỗi và vẫn nén log để gửi lại.

## Sửa sau khi ghi (19/10/2026 20:40)

- NB9 lần 3 (Bắc chạy 19/10, 16:46–20:18 giờ VN, khoảng 3,5 giờ) chạy đủ 50 + 10 + 50 câu nhưng **trên CPU** (Kaggle chưa bật GPU: `nvidia-smi: command not found`, Ollama báo `library=cpu`), 157 s/câu với 4B. Kết quả lưu ở `finetune/ket_qua/ch19/nb9_v1_cpu_19_10/`.
- **Không ổn định:** chạy lặp 10 câu cùng prompt, temperature 0, seed 42 chỉ 1/10 bản nháp giống hệt; 3/10 câu đổi giữa trả lời và từ chối. Log Ollama có dùng lại bộ nhớ đệm prompt giữa các câu (giả thuyết, chưa kiểm chứng). Với độ dao động này, quy tắc chọn prompt "ít lỗi E1–E4 nhất" (chênh 1–2 câu) không phân biệt được hai prompt → **chưa đọc, chưa sửa prompt, chưa dùng số của lần chạy này để kết luận**.
- Thêm `finetune/ch19_on_dinh.py` (NB9b): 10 câu × 2 chế độ (mặc định / `OLLAMA_REQ_KEEP_ALIVE=0`, không dùng bộ nhớ đệm) × 2 lượt thứ tự ngược nhau. Quy tắc ghi trước: nếu chế độ không đệm đạt ≥ 9/10 giống hệt thì NB9 chạy lại với chế độ đó; nếu không chế độ nào đạt thì báo cáo dao động là hạn chế và chuyển sang đo mỗi prompt 3 lượt, so sánh trung bình.
- Notebook kiểm tra GPU ở ô A (dừng nếu chưa bật).

## Kết quả NB9b (20/10/2026) và quyết định

- Chạy trên GPU T4 (Ollama `library=CUDA`). 10 câu dev × 2 lượt (lượt 2 thứ tự ngược): **mặc định 10/10 giống hệt, không đệm 10/10 giống hệt**; không câu nào đổi trả lời ↔ từ chối. Thời gian 5,0 s / 12,5 s mỗi lần gọi. Kết quả: `finetune/ket_qua/ch19/nb9b_on_dinh_20_10/`.
- Giữa hai chế độ: 8/10 bản nháp giống nhau → bộ nhớ đệm có làm đổi kết quả, nhưng trong mỗi chế độ thì lặp lại được. Giả thuyết ban đầu (đệm là nguyên nhân dao động) **không đúng**: dao động 19/10 gắn với việc chạy trên CPU (so với GPU chỉ 1/10 bản nháp giống).
- Theo quy tắc ghi trước (chế độ không đệm ≥ 9/10 → dùng chế độ đó): **NB9 chạy lại trên GPU với `OLLAMA_REQ_KEEP_ALIVE=0`**. Kết quả CPU 19/10 không dùng để tính số.

## NB9 trên GPU (20/10/2026 08:23–08:47) và sửa bộ kiểm tra

- Chạy đủ trên GPU, chế độ không đệm; chạy lặp 10/10 giống hệt và 10/10 trùng NB9b → kết quả lặp lại được giữa hai notebook.
- **Phát hiện lỗi bộ kiểm tra:** 8/11 câu "từ chối" của 4B (5/9 của 2B) thật ra là trả lời có trích dẫn rồi thêm câu từ chối ở cuối. `check()` cũ thấy câu từ chối là trả về "đạt" và **bỏ qua kiểm tra** phần nội dung. Chấm lại bản nháp 1 bằng bộ kiểm tra đã sửa (không gọi LLM): 4B có thêm Q135 lỗi E1 (mã bịa) và E6; 2B thêm 3 câu lỗi (E5, E6, E7). Chi tiết: `finetune/ket_qua/ch19/nb9_v1_gpu_20_10_kiem_tra_cu/cham_lai_*.md`.
- Sửa: chỉ coi là từ chối khi phần còn lại không có mã trích dẫn nào; ngược lại là "trả lời một phần" và được kiểm tra như thường (test `test_tu_choi_mot_phan_van_duoc_kiem_tra`). Đây là sửa lỗi đúng/sai của bộ kiểm tra, không chỉnh ngưỡng.
- Vì kết quả "sau chính sách 19.4" phụ thuộc bộ kiểm tra (có sinh lại hay không), **chạy lại NB9 bản 5** để có số chính thức. Bản chạy trước lưu ở `nb9_v1_gpu_20_10_kiem_tra_cu/`, không dùng làm số chính thức.

## NB9 bản 5 – kết quả chính thức prompt v1 (20/10/2026 12:44–13:09)

- GPU T4, không đệm. Bản nháp 1 trùng 50/50 câu với lần chạy GPU sáng (cả 4B và 2B), chạy lặp 10/10 → lặp lại được giữa các phiên.
- 4B: lỗi E1–E4 trước/sau 2/0; lỗi E1–E7 8/0; sinh lại 8 (4 đạt), dự phòng 4; từ chối nhầm 2/48; trả lời một phần + từ chối 8. 2B: E1–E4 5/0; E1–E7 16/0; sinh lại 16, dự phòng 9. Bảng: `finetune/ket_qua/ch19/danh_gia_v1_qwen{4b,2b}.md`; ghi 2 dòng vào `experiments/experiments.csv`.
- Phiếu đọc 20 câu cho Minh (4B): `docs/ch19/phieu/doc_v1_qwen4b.xlsx`.

## Đọc 20 câu (19.1) – nháp Claude (20/10/2026)

- Bắc đề nghị Claude đọc nháp, cả 3 thành viên duyệt. Phiếu nháp: `docs/ch19/phieu/doc_v1_qwen4b_NHAP_CLAUDE.xlsx` (sinh bởi `docs/ch19/dien_nhap_claude.py`). Chưa duyệt; khai ở §23.5.
- Nháp: 8 Đúng, 7 Một phần, 4 Sai, 1 Từ chối đúng. 3 câu thiếu căn cứ trong ngữ cảnh (lỗi truy hồi). 5 đề xuất prompt (P1–P5), 4 kiểm tra kiểm được tự động (K1–K4).
