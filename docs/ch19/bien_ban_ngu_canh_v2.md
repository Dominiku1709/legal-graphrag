# Biên bản thay đổi: ngữ cảnh v2 và trích nguyên văn v2 (25/10/2026)

Trạng thái: **Code đã sửa (Bắc yêu cầu 25/10/2026, 20:04). Quy tắc quyết định ở mục 4 cần cả nhóm duyệt TRƯỚC khi chạy NB9c.**

## 1. Lỗi phát hiện (Bắc thử chatbot, 25/10/2026)

Corpus lưu mỗi Điều / khoản / điểm thành một đoạn. 557 đoạn (531 khoản, 26 Điều; 12% corpus) **chỉ có câu dẫn** kết thúc bằng dấu ":" ("Phạt tiền từ … đối với một trong các hành vi sau đây:", "Biện pháp khắc phục hậu quả:"); nội dung nằm ở các điểm / khoản con.

- **Trích nguyên văn (dự phòng, `generate_extractive` v1)**: (a) trích một khoản chỉ có câu dẫn → câu trơ trọi, không biết hành vi nào; (b) trích một điểm → cắt mất câu dẫn của khoản cha (mất mức phạt). Ví dụ: "Công khai dữ liệu cá nhân khi chưa có sự đồng ý… [ND330_2026.D50.K2.Pb]" mất "Phạt tiền từ 30.000.000 đồng đến 50.000.000 đồng". 5/50 câu dev của Ch.19 (Q034, Q037, Q105, Q171, Q192) đi vào dự phòng; 4/5 mất câu dẫn (Q034 mất mức phạt 50–70 triệu).
- **Câu trả lời của Qwen (`build_prompt` v1)**: Qwen chỉ thấy "Biện pháp khắc phục hậu quả:" của khoản 3 Điều 13 NĐ 330 (vi phạm về bí mật trên không gian mạng) và viết "phải thực hiện biện pháp khắc phục hậu quả theo Điều 13" cho hành vi ở Điều 50 (công khai dữ liệu cá nhân) – áp dụng nhầm Điều. Bộ kiểm tra trích dẫn không bắt được (so chữ với đoạn trích kể cả điểm con, không kiểm tra điều luật có áp dụng đúng tình huống).
- **Không do đồ thị**: các đoạn trong ví dụ đều do tầng 1 tìm trực tiếp.

## 2. Thay đổi (src/answer_gen.py)

| Hằng số | v1 (Ch.19 dev 20/10) | v2 (25/10) |
|---|---|---|
| `NGU_CANH_VERSION` – đoạn luật đưa cho Qwen | nguyên `text_with_context` | đoạn chỉ có câu dẫn được kèm các mục con (mỗi mục một dòng "a) …"), giới hạn 3.000 ký tự, quá thì ghi "(... còn N mục nữa, xem nguyên văn)" |
| `TRICH_VERSION` – trích nguyên văn khi dự phòng | chỉ phần chữ của chính đoạn | trích điểm thì giữ câu dẫn khoản cha; đoạn chỉ có câu dẫn thì kèm các mục con |

**Không đổi**: prompt hệ thống v2 (SHA-1 `b1907aa72cee`), STRICT, mô hình, tham số Ollama, truy hồi (BM25, PhoBERT, RRF, chỉ mục FAISS), đồ thị, bộ kiểm tra trích dẫn. Giao diện chatbot hiện căn cứ đầy đủ (tên Điều → câu dẫn khoản cha → nội dung → mục con) – không ảnh hưởng đánh giá.

Tái lập kết quả cũ: `ch19_sinh_dev.py --ngu_canh v1 --trich v1` cho prompt trùng NB9 20/10 ở 50/50 câu dev (kiểm tra 25/10).

## 3. Ảnh hưởng đo trên dev, chưa gọi LLM (`finetune/ch19_ngu_canh_v2_dev.py` → `ket_qua/ch19/ngu_canh_v2_dev.json`)

- Prompt thay đổi ở **23/50 câu dev** (ngữ cảnh có ít nhất một đoạn chỉ có câu dẫn). Prompt dài nhất 4.851 → 7.189 ký tự; trung bình +1.031 ký tự ở câu bị đổi; vẫn trong `num_ctx` 8.192 token.
- Trích nguyên văn v2 ở 5 câu dự phòng: cả 5 vẫn **qua kiểm tra trích dẫn** (không lỗi, không cảnh báo); 4 câu có lại câu dẫn bị mất.
- Vì prompt đổi ở 23 câu, **kết quả Ch.19 dev của Qwen (20/10) không còn áp dụng cho ngữ cảnh v2** → chạy lại NB9c.

## 4. Quy tắc quyết định (ĐỀ XUẤT – nhóm duyệt trước khi chạy NB9c)

Chạy NB9c: Qwen3.5-4B, prompt v2, ngữ cảnh v2, 50 câu dev, keep_alive 0 như NB9 bản 6. So với NB9 bản 6 (ngữ cảnh v1, 20/10) bằng `ch19_danh_gia.py`.

Dùng **ngữ cảnh v2** cho hệ thống (chatbot, Ch.21) nếu đạt CẢ BỐN:

1. Lỗi E1–E8 ở câu trả lời cuối: 0/50 (bản 6: 0/50).
2. Từ chối nhầm: ≤ 3/48 (bản 6: 2/48).
3. Độ chính xác trích dẫn sau kiểm tra: ≥ 0,49 (bản 6: 0,51; cho phép giảm tối đa 0,02).
4. Người đọc: trong các câu mà câu trả lời thay đổi, số câu "sai / mất nghĩa" của v2 không nhiều hơn v1 (phiếu đọc do người chấm, Claude chỉ soạn nháp nếu được yêu cầu).

Không đạt → giữ ngữ cảnh v1 cho Qwen, ghi lỗi "áp dụng nhầm Điều" vào hạn chế (Ch.22). **Trích nguyên văn v2 dùng trong mọi trường hợp** (tất định, đã kiểm ở mục 3, chỉ thêm nguyên văn bị cắt).

## 5. Việc tiếp theo

1. Nhóm duyệt mục 4.
2. Tạo dataset Kaggle `legal-graphrag-nb9c` từ `kaggle_nb9c.zip`, chạy `notebooks/nb9c_ngu_canh_v2.ipynb`, gửi `ket_qua_nb9c_ngu_canh_v2.zip`.
3. Cập nhật số liệu Ch.19 và báo cáo theo quyết định; ghi mã băm mới của `src/answer_gen.py` vào `docs/ch19/chot_cau_hinh.md` trước Ch.21.
