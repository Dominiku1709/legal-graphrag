# Chatbot hỏi đáp pháp luật BVDLCN & ANM (Legal GraphRAG) – Hướng dẫn cài đặt

Chatbot Streamlit trả lời câu hỏi về bảo vệ dữ liệu cá nhân và an ninh mạng dựa trên 16 văn bản pháp luật, có trích dẫn
mã căn cứ (ví dụ `[L91_2025.D23.K1]`) và tự kiểm tra trích dẫn trước khi hiển thị.

Đường ống (cấu hình đã chốt 16/10/2026 – xem `docs/ch18/chot_cau_hinh.md`):

```
Câu hỏi → tiền xử lý → Tầng 1: RRF(BM25 + PhoBERT F1-D2-s42 / FAISS) → GraphRAG (mở rộng theo đồ thị)
        → Qwen3.5-4B qua Ollama (prompt v2) → kiểm tra trích dẫn → câu trả lời / trích nguyên văn / từ chối
```

Gói này **đã có đủ** mô hình PhoBERT đã fine-tune (`finetune/models/F1-D2-s42/`, ~515 MB) và chỉ mục FAISS
(`data/index/F1-D2-s42/`). Chỉ cần cài Python và Ollama.

---

## 1. Yêu cầu

| Thành phần | Yêu cầu |
|---|---|
| Hệ điều hành | Windows 10/11 (đã thử), Linux hoặc macOS cũng chạy được |
| Python | **3.13** (qua Anaconda/Miniconda) |
| Ollama | 0.40.x (máy demo dùng 0.40.9, Kaggle dùng 0.40.6) – https://ollama.com/download |
| Ổ đĩa | ~6 GB trống (môi trường Python ~2,5 GB + mô hình Qwen 3,3 GB) |
| RAM | ≥ 8 GB |
| GPU | Không bắt buộc. GPU NVIDIA ≥ 6 GB VRAM giúp Qwen trả lời trong vài giây (máy demo: RTX 4050 Laptop 6 GB). Chỉ CPU vẫn chạy được nhưng chậm (có thể > 30 giây/câu) |

PhoBERT và FAISS chạy trên CPU (~250 ms/câu), không cần GPU.

---

## 2. Cài đặt

Mở **Anaconda Prompt** (hoặc terminal có `conda`), chuyển vào thư mục đã giải nén:

```bash
cd duong/dan/toi/legal-graphrag
```

### Bước 1 – Tạo môi trường Python

```bash
conda create -n legal_rag python=3.13 -y
conda activate legal_rag
python -m pip install -r requirements.txt
```

Lệnh cuối mất khoảng 5–10 phút (tải torch, transformers…). Trên Windows, pip cài torch bản CPU – đủ cho chatbot.

> Quan trọng: luôn `conda activate legal_rag` trước khi chạy bất kỳ lệnh nào bên dưới. Dùng nhầm môi trường khác
> (Python khác phiên bản) là nguyên nhân phổ biến nhất của lỗi `DLL load failed while importing _swigfaiss`.

### Bước 2 – Cài Ollama và tải mô hình Qwen

1. Tải và cài Ollama: https://ollama.com/download. Mở ứng dụng Ollama (biểu tượng ở khay hệ thống).
2. Tải mô hình (một lần, ~3,3 GB):

```bash
ollama pull qwen3.5:4b
ollama list
```

`ollama list` phải có dòng `qwen3.5:4b` với ID `d8b0f5e9760c` (đúng bản đã dùng trên Kaggle).

### Bước 3 – Kiểm tra cài đặt

```bash
python -c "import faiss, torch, sentence_transformers, streamlit; print('OK', faiss.__version__, torch.__version__)"
python -m pytest -q tests
```

Kết quả mong đợi: `OK 1.15.1 ...` và `25 passed` (khoảng 1 phút; bộ test không cần GPU hay Ollama).

Tùy chọn – so truy hồi trên máy với kết quả Kaggle (không cần Ollama, ~1 phút):

```bash
python finetune/ch20_kiem_tra_ai.py truy_hoi
```

Mong đợi: `vector_top10_giong_NB5: 50/50`, `ngu_canh_giong_Ch19: 49/50` (câu Q143 lệch do hai đoạn có điểm BM25
bằng nhau tuyệt đối – không ảnh hưởng kết quả).

---

## 3. Chạy chatbot

```bash
conda activate legal_rag
python -m streamlit run app/app.py
```

Trình duyệt mở http://localhost:8501. Lần đầu mất ~10–20 giây để nạp PhoBERT; các câu sau nhanh hơn.

Thanh bên "Cấu hình" cho biết hệ thống đang chạy đúng cấu hình đã chốt hay không:

| Thanh bên hiển thị | Ý nghĩa |
|---|---|
| Ô trạng thái Ollama **xanh** + dòng `Tầng 1: RRF(BM25 + PhoBERT F1-D2-s42)` | Đủ cấu hình đã chốt |
| Ô trạng thái Ollama **vàng** | Ollama chưa mở hoặc chưa có `qwen3.5:4b`. Nút "Bộ sinh câu trả lời" tự chuyển sang **Trích nguyên văn** (ghép các đoạn luật tìm được, không cần GPU) |
| Dòng `Tầng 1: chỉ BM25` + cảnh báo vàng | Không tìm thấy `finetune/models/F1-D2-s42/` hoặc chỉ mục FAISS → khác cấu hình chốt, chỉ để thử giao diện |

Bật "Chế độ gỡ lỗi" ở thanh bên để xem ngữ cảnh truy hồi, kết quả kiểm tra trích dẫn và thời gian xử lý.

---

## 4. Cấu trúc thư mục

```
legal-graphrag/
├── app/app.py                 Giao diện Streamlit
├── src/                       Lõi hệ thống
│   ├── chatbot.py             Bọc LegalQA: cấu hình đã chốt, dự phòng khi Ollama lỗi, nhật ký đã che thông tin cá nhân
│   ├── pipeline.py            LegalQA: truy hồi + GraphRAG + sinh + kiểm tra (KHÔNG sửa – đã chốt)
│   ├── retrievers.py          BM25, bi-encoder, FAISS, RRF
│   ├── graph_retrieval.py     Mở rộng ngữ cảnh theo đồ thị
│   ├── answer_gen.py          Prompt v2, trích nguyên văn (ngữ cảnh v2 – 25/10/2026)
│   ├── citation_check.py      Kiểm tra trích dẫn (lỗi E1–E8, cảnh báo W1–W4)
│   └── llm_backends.py        Gọi Ollama / Anthropic / Gemini / OpenAI / vLLM
├── data/
│   ├── corpus/                16 văn bản, 4.487 đơn vị (điều/khoản/điểm)
│   ├── graph/                 Đồ thị: 4.594 nút, 10.804 cạnh
│   ├── index/F1-D2-s42/       Chỉ mục FAISS (4.056 đoạn)
│   └── qa/qa_dev.jsonl        50 câu hỏi dev
├── finetune/
│   ├── models/F1-D2-s42/      PhoBERT đã fine-tune (trọng số ~515 MB)
│   ├── ket_qua/               Kết quả Ch.16, 18, 19, 20
│   └── ch20_kiem_tra_ai.py    Kiểm thử lõi AI trên máy demo
├── scripts/xoa_log.py         Rà soát / xoá nhật ký
├── tests/                     25 test (pytest)
├── docs/                      Chốt cấu hình Ch.18, kế hoạch Ch.19, hướng dẫn Ch.20
└── requirements.txt
```

---

## 5. Biến môi trường (tùy chọn)

Mặc định đã được đặt trong `src/chatbot.py`; chỉ đặt lại khi cần.

| Biến | Mặc định | Ý nghĩa |
|---|---|---|
| `OLLAMA_HOST` | `http://localhost:11434` | Địa chỉ Ollama |
| `OLLAMA_REQ_KEEP_ALIVE` | `30m` | Giữ Qwen trong GPU 30 phút cho nhanh (cấu hình demo). `0` = giống Kaggle |
| `OLLAMA_NUM_CTX` | `8192` | Độ dài ngữ cảnh |
| `OLLAMA_TIMEOUT` | `600` | Giây chờ tối đa mỗi lần gọi |
| `LLM_SEED` | `42` | Seed sinh câu trả lời |

Ví dụ (Windows PowerShell): `$env:OLLAMA_REQ_KEEP_ALIVE = "0"` rồi chạy lại streamlit.

---

## 6. Nhật ký và dữ liệu người dùng

- Câu hỏi / câu trả lời được ghi vào `logs/qa_log.jsonl`, phản hồi 👍/👎 vào `logs/feedback.jsonl` (thư mục tự tạo).
- Khi ghi, email, số điện thoại VN, số CMND/CCCD được che tự động. Họ tên **không** che được tự động → rà bằng
  `python scripts/xoa_log.py --ra_soat` trước khi dùng nhật ký.
- Hạn lưu: `HAN_XOA_LOG = "2026-12-31"` trong `src/chatbot.py`; sau hạn chạy `python scripts/xoa_log.py --het_han`.
- Qwen chạy trên máy: câu hỏi không gửi ra dịch vụ bên ngoài. Không đưa `logs/` lên GitHub (đã có trong `.gitignore`).

---

## 7. Lỗi thường gặp

| Lỗi | Cách xử lý |
|---|---|
| `ImportError: DLL load failed while importing _swigfaiss` | Đang dùng sai môi trường/phiên bản Python. `conda activate legal_rag` rồi chạy bằng `python -m streamlit run app/app.py`. Nếu vẫn lỗi: `python -m pip install --force-reinstall --no-cache-dir faiss-cpu==1.15.1` |
| Thanh bên báo Ollama tắt | Mở ứng dụng Ollama, kiểm tra `ollama list` có `qwen3.5:4b` |
| `Ollama chưa có mô hình qwen3.5:4b` | `ollama pull qwen3.5:4b` |
| Trả lời rất chậm | Qwen đang chạy CPU hoặc thiếu VRAM. Đóng ứng dụng dùng GPU khác; kiểm tra `ollama ps` (cột PROCESSOR nên là `100% GPU`) |
| Cổng 8501 đã bị dùng | `python -m streamlit run app/app.py --server.port 8502` |
| `streamlit` không nhận lệnh | Dùng `python -m streamlit ...` thay vì `streamlit ...` |

---

## 8. Ghi chú về kết quả

- Kết quả chính thức (Ch.19, Ch.21) chạy trên Kaggle (GPU T4, Ollama 0.40.6, keep_alive 0). Máy khác GPU/phiên bản
  Ollama có thể cho câu chữ lệch ở vài câu; truy hồi thì giống hệt (xem Bước 3).
- Không sửa `src/pipeline.py`, `src/retrievers.py`, `src/graph_retrieval.py`, `src/query_preprocess.py`: mã băm
  SHA-1 đã chốt trong `docs/ch18/chot_cau_hinh.md`.
