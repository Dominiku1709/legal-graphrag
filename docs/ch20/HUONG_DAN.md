# Chương 20 – Chatbot (Streamlit)

## Chạy (Windows, trong thư mục legal-graphrag)

```
conda create -n legal python=3.13 -y   # một lần
conda activate legal
python -m pip install -r requirements.txt
ollama pull qwen3.5:4b            # một lần; mở Ollama trước khi chạy app
python -m streamlit run app/app.py   # mở http://localhost:8501 (dùng python -m để chắc chắn chạy trong môi trường legal)
```

Cần `finetune/models/F1-D2-s42/` (PhoBERT, bản NB2 Version 1 ngày 10/10/2026) và `data/index/F1-D2-s42/` (chỉ mục FAISS NB5, đã có). Thiếu mô hình → app vẫn chạy nhưng tầng 1 chỉ BM25 và thanh bên báo vàng (KHÁC cấu hình đã chốt, chỉ để thử giao diện).

## Thành phần

| File | Vai trò |
|---|---|
| `src/chatbot.py` | Bao `LegalQA`: cấu hình đã chốt (RRF BM25 + F1-D2-s42, GraphRAG m5/e3/n_seed3, Qwen3.5-4B, prompt v2); tự chuyển "trích nguyên văn" khi Ollama tắt/lỗi; nhật ký đã che thông tin cá nhân; phản hồi 👍/👎 |
| `app/app.py` | Giao diện mục 20.3 (dựa trên app mẫu, đã sửa lỗi nút phản hồi, nạp mô hình 1 lần, lịch sử giữ căn cứ) |
| `scripts/xoa_log.py` | `--ra_soat` (tìm dòng nghi còn thông tin cá nhân), `--truoc YYYY-MM-DD`, `--het_han` |
| `tests/test_chatbot.py`, `tests/test_app.py` | 25 test, không cần GPU/Ollama (`python -m pytest -q tests`) |

KHÔNG sửa `src/pipeline.py` (code đã chạy Ch.19 trên Kaggle; Ch.21 dùng lại). SHA-1 lúc làm Ch.20 (24/10/2026):

```
5ec76d50a375abf200615464e3fdf7787528947c  src/pipeline.py      (khác mã chốt Ch.18 445ec822… vì sửa ở Ch.19 – từ chối một phần)
3cf0dd27c5c396fe20f1f305d7b8d9e16b27b2e1  src/answer_gen.py
adfca2d6c046893711e5faeaffdaec5116f49964  src/citation_check.py
eec9db47a4562d3900ebd8d2c9c50ce0f2975129  src/llm_backends.py
```

## Khác so với tài liệu hướng dẫn / Kaggle (ghi vào báo cáo)

- Không có nút bật/tắt lọc hiệu lực: nhóm đã lược RQ4; lọc luôn bật như cấu hình đã chốt.
- LLM chạy cục bộ qua Ollama (không qua API); giữ mô hình trong GPU 30 phút (`OLLAMA_REQ_KEEP_ALIVE=30m`) cho nhanh. Kaggle (Ch.19, Ch.21) dùng 0 → câu chữ có thể khác vài câu; kết quả chính thức vẫn là Kaggle.
- Máy demo (RTX 4050 Laptop, Ollama 0.40.9) khác Kaggle (T4, Ollama 0.40.6): 10 câu dev ngày 23/10 – ngữ cảnh giống 10/10, bản nháp giống 5/10, trạng thái giống 9/10.

## Xử lý dữ liệu người dùng (mục 20.4) – những gì code ĐANG làm (Phúc dựa vào đây viết README)

- `logs/qa_log.jsonl`: id, thời gian, câu hỏi, câu trả lời, mã căn cứ, trạng thái kỹ thuật (bộ sinh, số lần sinh, dự phòng, lỗi kiểm tra, thời gian xử lý). Không IP, không tài khoản, không thông tin trình duyệt.
- `logs/feedback.jsonl`: id câu trả lời, 👍/👎, thời gian.
- Che ngay khi ghi: email → `[EMAIL]`, số điện thoại VN → `[SĐT]`, dãy 9 hoặc 12 chữ số (CMND/CCCD) → `[SỐ GIẤY TỜ]`. Hạn chế: số tiền viết liền 9 chữ số cũng bị che; họ tên KHÔNG che được tự động → `scripts/xoa_log.py --ra_soat` + rà bằng mắt trước khi dùng nhật ký.
- Hạn lưu: `HAN_XOA_LOG = "2026-12-31"` trong `src/chatbot.py` (NHÓM XÁC NHẬN); sau hạn chạy `scripts/xoa_log.py --het_han`.
- `logs/` nằm trong `.gitignore`: không đưa nhật ký thật lên GitHub.
- Câu hỏi không gửi ra dịch vụ bên ngoài (Qwen chạy trên máy). Giao diện có thông báo cố định về các điểm trên.
