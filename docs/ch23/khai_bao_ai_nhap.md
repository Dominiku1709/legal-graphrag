NHÁP – Claude soạn, chờ nhóm duyệt

# Khai báo sử dụng AI (Ch.23, mục 23.5) – bản nháp

Nháp này chỉ liệt kê sự kiện có trong repo, kèm nguồn. Phần cam kết, chữ ký và cách trình bày theo quy định của trường do nhóm viết.

## 0. Quy định của trường

> *(Nhóm điền: trích quy định của FPT University/khoa về khai báo sử dụng AI trong đồ án; mẫu khai báo nếu có.)*

## (a) LLM là thành phần của hệ thống hoặc công cụ tạo dữ liệu

| Vai trò | Mô hình | Cách chạy | Nguồn |
|---|---|---|---|
| Sinh câu trả lời trong hệ thống (P, B1, B1v, A1, A2, A3, B0) và chatbot demo | Qwen3.5-4B (`ollama:qwen3.5:4b`, digest `d8b0f5e9760c`) | Ollama; temperature 0, seed 42, num_ctx 8192; prompt v2, ngữ cảnh v1, trích nguyên văn v2 | `data/runs/e2e_P_test.meta.json` → `model` (tệp riêng); `data/runs/moi_truong_nb10.txt`; `CLAUDE.md` dòng 13 |
| So sánh mô hình nhỏ hơn trên dev (Ch.19) | Qwen3.5-2B (`ollama:qwen3.5:2b`) | Ollama, NB9 | `finetune/ket_qua/ch19/sinh_v2_qwen2b.meta.json`; `notebooks/nb9_ch19_qwen.ipynb` |
| Sinh câu hỏi cho cặp huấn luyện PhoBERT (bộ D2, Ch.14) | `Qwen/Qwen3-4B-Instruct-2507` | `src/make_pairs.py --nguon llm --backend transformers` (GPU Kaggle) | Trường `meta.model` của 1.748/1.987 cặp dev D2 có `nguon = llm` trong `data/train/D2_dev_pairs.jsonl` thuộc `docs/ch15/bang_chung/v2_10_10/ket_qua_nb2_nhe.zip`; giá trị mặc định trong `src/make_pairs.py` dòng 203 |
| Số cặp do LLM sinh trong tập train D2 | 9.474 cặp (nguồn `llm`) | – | `docs/ch14/thong_ke_D2.md` trong `ket_qua_nb2_nhe.zip` |
| Mô hình nhúng (không phải LLM sinh) | PhoBERT `vinai/phobert-base` fine-tune → F1-D2-s42; đối chứng `intfloat/multilingual-e5-base` (M2) | – | `finetune/models/F1-D2-s42/train_log.json` → `base` (tệp riêng); `data/index/M2-e5/meta.json` → `info.encoder` |

Cần nhóm xác nhận:
- Tập **train** D2 có dùng cùng mô hình `Qwen/Qwen3-4B-Instruct-2507` không. Trong repo chỉ có file cặp dev; file `data/train/pairs_llm.jsonl` và notebook sinh file đó không có trong repo. → *nhóm điền*
- So sánh zero-shot với chatbot thương mại (`docs/ch21/ke_hoach_zero_shot.md`): tên và phiên bản các chatbot đã dùng, ngày chạy. → *nhóm điền*

## (b) Trợ lý AI hỗ trợ nhóm: Claude (Anthropic)

Claude được dùng qua Claude Code để viết và sửa code, chạy lệnh trên máy của Bắc, phân tích kết quả, và soạn nháp tài liệu. *(Nhóm điền: phiên bản/gói sử dụng, khoảng thời gian dùng, thành viên nào dùng.)*

Hai việc Claude tham gia trực tiếp vào kết quả đánh giá được liệt kê riêng dưới đây.

### b1. Chấm 200 phiếu câu trả lời (Ch.21)

- Claude đề xuất điểm cho 200 phiếu (100 câu × P, B1). Gồm 4 tiêu chí, thang 0–2, mỗi phiếu có một dòng lý do. Các phiếu có câu trả lời giống hệt nhau được gom thành 126 cặp (`docs/ch21/ke_hoach_cham_claude.md`, mục 4).
- Bắc và Phúc mỗi người đọc lại toàn bộ 200 phiếu và không sửa phiếu nào: tỷ lệ phiếu bị sửa là 0,0 ở cả hai người (`docs/ch21/phieu_cham_ket_qua_duyet.json` → `ty_le_phieu_sua_nguoi_1`, `ty_le_phieu_sua_nguoi_2`, tệp riêng).
- Hệ quả: kappa giữa người chấm không đo được độc lập (`docs/ch22/han_che_nhap.md`, mục A.4).
- GVHD đồng ý cách làm này qua tin nhắn ngày 30/10/2026 (`docs/ch21/ke_hoach_cham_claude.md`, dòng DA DUYET).
- Điểm Claude lưu ở `docs/ch21/phieu_cham_claude_de_xuat.jsonl` (tệp riêng).

### b2. Đề xuất nguyên nhân gốc lỗi (Ch.22)

- Claude đề xuất nhãn nguyên nhân gốc, cách sửa và lý do cho 127 câu của hệ P (`docs/ch22/loi_P_claude_de_xuat_test.csv`, tệp riêng).
- Claude cũng xếp nhãn `khac` thành 5 nhóm con sau khi đọc dữ liệu (`docs/ch22/nguyen_nhan_goc_test.md`, mục 2).
- Phúc chấp nhận toàn bộ. Không có ghi nhận duyệt từng câu, không có xem chéo mù, không đo mức khớp (`docs/ch22/nguyen_nhan_goc_test.md`, dòng 3).

### b3. Tài liệu có ghi Claude soạn (tìm trong repo ngày 02/11/2026)

Có dòng **"NHÁP – Claude soạn"**:

| File | Trạng thái ghi trong file |
|---|---|
| `docs/ch22/han_che_nhap.md` | NHÁP, chờ nhóm duyệt |
| `docs/ch23/tai_lap.md` | NHÁP, chờ nhóm duyệt |
| `docs/ch23/khai_bao_ai_nhap.md` (file này) | NHÁP, chờ nhóm duyệt |
| `scripts/tinh_ket_qua_duyet.py` | "NHÁP – Claude soạn 30/10/2026" ở docstring |

Có ghi "Claude soạn" ở dạng khác:

| File | Câu ghi trong file |
|---|---|
| `docs/ch19/ke_hoach_dev.md` | dòng 3: "Bản nháp do Claude soạn, chờ Bắc duyệt" |
| `docs/ch21/ke_hoach.md` | dòng 1: "Claude soạn nháp, nhóm và GVHD đã duyệt"; mục 9: "Claude soạn nháp 28/10/2026, nhóm đã duyệt" |
| `docs/ch21/ke_hoach_cham_claude.md` | dòng 3: "Claude soạn 29–30/10/2026; nhóm và GVHD đã duyệt ngày 30/10/2026" |
| `docs/ch21/ke_hoach_zero_shot.md` | dòng 1: "Claude soạn nháp 28/10/2026" |
| `src/ner_cau_hoi_nhap.py` | dòng 9: "Nhan do Claude soan nhap -> phai co Bac duyet truoc khi dung huan luyen cau hinh C (khai bao o 23.5)" |

Tài liệu Claude tạo theo yêu cầu, ghi rõ nguồn số liệu nhưng không có dòng "NHÁP":
- `docs/ch22/nguyen_nhan_goc_test.md`, `docs/ch22/bang_loai_bo.md`
- `docs/ch23/so_lieu_bao_cao.md`, `docs/ch23/thong_ke_du_lieu.json` (từ `scripts/thong_ke_du_lieu.py`)

*(Nhóm điền: danh sách code do Claude viết hoặc sửa. Lịch sử git có thể đối chiếu: ngày 02/11/2026, 27/28 commit trên nhánh `streamlit_app` có dòng `Co-Authored-By: Claude` (`git log --grep`).)*

## (c) Phần nhóm tự viết

> *(Nhóm điền: cam kết của nhóm, phạm vi trách nhiệm của từng thành viên, chữ ký theo mẫu của trường.)*
