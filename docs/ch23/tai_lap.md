NHÁP – Claude soạn, chờ nhóm duyệt

# Phụ lục tái lập (Ch.23, mục 23.6)

Chỉ ghi lệnh có thật trong repo hoặc trong notebook đã lưu. Thời gian chỉ ghi số đã đo trong log/meta; không có thì ghi "chưa đo". Bước nào trong repo không có code hay output thì ghi ở mục 7 "Thiếu bằng chứng".

## 1. Mã nguồn và môi trường

- **Repo:** https://github.com/Dominiku1709/legal-graphrag, nhánh `streamlit_app`.
- **Tag chốt trước khi chạy test:** `ch21-chot` → commit `6f51e85b96e4990da35322a6b6332df84fc7cbaf` (28/10/2026). NB10 ghi đúng commit này vào `data/runs/e2e_*_test.meta.json` → `git_commit`.
- **Tag đồ thị:** `kg-v1.0` ("đồ thị đóng băng cho R2–R7", xem `git tag -n1`).
- **Python 3.13**, một file phụ thuộc là `requirements.txt` (dòng 2–5):
  ```
  conda create -n legal python=3.13 -y
  conda activate legal
  pip install -r requirements.txt
  ```
- **Chương trình ngoài pip** (`requirements.txt`, dòng 8–9): Ollama + `ollama pull qwen3.5:4b` để sinh câu trả lời. Tesseract, Java và Neo4j chỉ cần cho các phần xử lý corpus và đồ thị tương ứng.
- **Kaggle:** GPU Tesla T4. Nguồn: `train_log.json` → `gpu` (NB2); `finetune/ket_qua/ch19/moi_truong_*.txt`, `data/runs/moi_truong_nb10.txt` (NB9, NB9c, NB10).

## 2. Thứ tự lệnh

Cột "Chạy ở": **Kaggle** = notebook Kaggle GPU T4; **CPU** = máy thường, không cần GPU hay Ollama.

### 2.1. Corpus, đồ thị, bộ câu hỏi (Ch.2–10) – CPU

| # | Lệnh | Nguồn lệnh |
|---|---|---|
| 1 | `python src/parse_legal.py all` (extract → parse → validate) | `src/parse_legal.py`, docstring dòng 10–13 |
| 2 | `python src/build_tree.py` | `src/build_tree.py`, dòng 8 |
| 3 | `python src/kiem_tra_truoc_tag.py corpus-v1.0` | `src/kiem_tra_truoc_tag.py`, dòng 22 |
| 4 | `python src/extract_refs.py && python src/build_graph.py` | `src/build_graph.py`, dòng 7 |
| 5 | `python src/load_neo4j.py --dry-run` (tùy chọn, nạp Neo4j bỏ `--dry-run`) | `src/load_neo4j.py`, dòng 4–5 |
| 6 | `python src/validate_qa.py data/qa/qa_test.xlsx --out data/qa/qa_test.jsonl` | `src/validate_qa.py`, docstring |

Thứ tự giữa các bước 1–6 là theo docstring từng file. Nhóm cần xác nhận lại thứ tự đã chạy thật.

### 2.2. Dữ liệu huấn luyện, huấn luyện PhoBERT, RQ1 (Ch.14–15) – Kaggle

Lệnh lấy từ `docs/ch15/bang_chung/v2_10_10/notebook2_version1.ipynb` (NB2 Version 1, 10/10/2026):

```
python src/make_test_dieu.py data/qa/qa_test.jsonl
python src/make_pairs.py --nguon mau
python src/clean_pairs.py data/train/pairs_mau.jsonl --chien_luoc {CHIEN_LUOC} --ten D1
python src/clean_pairs.py data/train/pairs_mau.jsonl data/train/pairs_llm.jsonl --chien_luoc {CHIEN_LUOC} --ten D2
python src/mine_negatives.py data/train/D1_train_pairs.jsonl --n 3 --top 30
python src/mine_negatives.py data/train/D2_train_pairs.jsonl --n 3 --top 30
python finetune/chinh_bm25.py
python finetune/danh_gia_truy_hoi.py --tap dev --he B1 M0 M1 M2 --ten baseline
python finetune/chay_ma_tran.py --nguoi {NGUOI} --muc 1 2 3
python finetune/bang_rq1.py
```

- `pairs_llm.jsonl` sinh bằng `python src/make_pairs.py --nguon llm` (backend `transformers` chạy GPU, `src/make_pairs.py` docstring [T1]). Notebook sinh file này không có trong repo.
- Huấn luyện từng mô hình: `python src/train_retriever.py --base vinai/phobert-base --train ... --dev ...` (`src/train_retriever.py`, dòng 6).
- **RQ1 test (NB3, 11/10/2026, chạy một lần):** notebook không có trong repo; output là `docs/ch15/bang_chung/v2_10_10/ket_qua_nb3_test.zip` (tệp riêng).
- **Chấm lại RQ1 trên test đã duyệt – CPU, không chạy lại NB3:**
  ```
  python scripts/rq1_cham_lai.py --goc data/qa/qa_test_goc_12_10.jsonl
  ```
  `--goc` phải trỏ tới bản test gốc trước duyệt. Hiện `data/qa/qa_test.jsonl` là bản đã duyệt nên không dùng được giá trị mặc định.

### 2.3. Chỉ mục, RRF, GraphRAG (Ch.16–18)

| # | Lệnh / bước | Chạy ở | Nguồn |
|---|---|---|---|
| 7 | Mã hóa 4.056 đoạn → `data/index/F1-D2-s42/` (`VectorIndex.build`) | NB5 (Kaggle) – notebook không có trong repo | `src/build_index.py`; `data/index/F1-D2-s42/meta.json` → `info` |
| 8 | Lưới RRF trên dev → `finetune/ket_qua/ch16/{rrf_dev.json, rrf_dev.md, chon_rrf.json, xep_hang_dev.json}` | NB5 – script không có trong repo | output trong `finetune/ket_qua/ch16/` |
| 9 | `python finetune/ch18_graphrag_dev.py` (đọc `ch16/xep_hang_dev.json`) | CPU | `finetune/ch18_graphrag_dev.py`, dòng 6–8 |

### 2.4. Sinh câu trả lời và kiểm tra trích dẫn (Ch.19)

| # | Lệnh | Chạy ở | Nguồn |
|---|---|---|---|
| 10 | NB9: `python finetune/ch19_sinh_dev.py --prompt v2 --model ollama:qwen3.5:4b --ra v2_qwen4b` (+ bản lặp `--qid` 10 câu, + v1 và 2b để so sánh); `python finetune/ch19_danh_gia.py sinh_v2_qwen4b --lap sinh_v2_qwen4b_lap` | Kaggle | `notebooks/nb9_ch19_qwen.ipynb` |
| 11 | `python finetune/ch19_ngu_canh_v2_dev.py` (đo ảnh hưởng ngữ cảnh v2, không gọi LLM) | CPU | `docs/ch19/bien_ban_ngu_canh_v2.md`, mục 3 |
| 12 | NB9c: `python finetune/ch19_sinh_dev.py --prompt v2 --ngu_canh v2 --trich v2 --model ollama:qwen3.5:4b --ra v2nc_qwen4b`; `python finetune/ch19_danh_gia.py sinh_v2nc_qwen4b --lap sinh_v2nc_qwen4b_lap` | Kaggle | `notebooks/nb9c_ngu_canh_v2.ipynb`, sinh bởi `notebooks/tao_nb9c.py` |
| 13 | `python finetune/ch19_quyet_dinh_v2.py kiem` → `docs/ch19/quyet_dinh_v2_tu_dong.json` | CPU | `finetune/ch19_quyet_dinh_v2.py`, dòng 4 |

### 2.5. Chốt và chạy test (Ch.21)

| # | Lệnh | Chạy ở | Nguồn |
|---|---|---|---|
| 14 | `python finetune/ch21_chon_mau.py --n 100 --seed 2026` → `docs/ch21/mau_cham_nguoi.txt` | CPU | `finetune/ch21_chon_mau.py`, dòng 5 |
| 15 | `python scripts/ma_bam_chot.py --ghi`; gắn tag `ch21-chot` | CPU | `scripts/ma_bam_chot.py`, dòng 3 |
| 16 | `python scripts/tao_goi_nb10.py` → `kaggle_nb10.zip` (dataset Kaggle `legal-graphrag-nb10`) | CPU | `scripts/tao_goi_nb10.py`, dòng 4 |
| 17 | NB10, theo thứ tự trong notebook: `python scripts/ma_bam_chot.py --kiem`; `python finetune/ch20_kiem_tra_ai.py truy_hoi`; `python finetune/ch21_chay.py --chuan_bi_m2`; `python finetune/ch21_chay.py --tap test --ke_hoach docs/ch21/ke_hoach.md --he P B1 B1v A1 A2 A3 B0`; `python finetune/ch21_thong_ke.py --tap test --he ...`; `python finetune/ch21_phieu_cham.py --tap test --he P B1 --mau docs/ch21/mau_cham_nguoi.txt --out docs/ch21/phieu_cham.xlsx`; rồi `--tap bo_sung` | Kaggle (chạy một lần) | `notebooks/nb10_ch21_test.ipynb`, sinh bởi `notebooks/tao_nb10.py` |
| 18 | Tính lại bảng từ file kết quả: `python finetune/ch21_thong_ke.py --tap test --he P B1 B1v A1 A2 A3 B0` | CPU | `finetune/ch21_thong_ke.py` |
| 19 | Chấm theo cách "AI đề xuất – người duyệt": `python scripts/tinh_ket_qua_duyet.py docs/ch21/phieu_cham_duyet_Bac.xlsx docs/ch21/phieu_cham_duyet_Phuc.xlsx docs/ch21/phieu_cham_khoa.json` | CPU | `scripts/tinh_ket_qua_duyet.py`, dòng 3 |

### 2.6. Phân tích lỗi, số liệu báo cáo (Ch.22–23) – CPU

| # | Lệnh | Nguồn |
|---|---|---|
| 20 | `python finetune/ch22_quy_loi.py --tap test --he P B1` | `finetune/ch22_quy_loi.py`, dòng 22 |
| 21 | `python finetune/ch22_vi_du.py --tap test --qid <9 qid> --he P B1` | `finetune/ch22_vi_du.py`, dòng 4 |
| 22 | `python scripts/thong_ke_du_lieu.py` → `docs/ch23/thong_ke_du_lieu.json` | `scripts/thong_ke_du_lieu.py`, dòng 7 |
| 23 | `python scripts/bam_tep_rieng.py --kiem`; `python scripts/ma_bam_chot.py --kiem` | docstring hai script |
| 24 | `python -m pytest -q tests` | `CLAUDE.md`; `docs/ch20/HUONG_DAN.md`, dòng 22 |

### 2.7. Chatbot demo (Ch.20) – máy có Ollama

```
python -m streamlit run app/app.py
python finetune/kiem_tra_may_demo.py            # 10 câu đầu của dev
python finetune/ch20_kiem_tra_ai.py demo
```
Nguồn: `docs/ch20/HUONG_DAN.md`, dòng 10; `finetune/kiem_tra_may_demo.py`, dòng 18; `finetune/ch20_kiem_tra_ai.py`, dòng 24.

## 3. Phiên bản Ollama và mô hình sinh

Các file meta `.meta.json` không ghi phiên bản Ollama. Phiên bản lấy từ file môi trường mà notebook ghi bằng `ollama --version`, dòng 1:

| Lần chạy | Ollama | qwen3.5:4b digest | Nguồn |
|---|---|---|---|
| NB9 (Ch.19, 20/10/2026) | 0.40.6 | (file liệt kê qwen3.5:2b ở dòng 3) | `finetune/ket_qua/ch19/moi_truong_v2_v1.txt` |
| NB9c (Ch.19, 26/10/2026) | 0.40.11 | `d8b0f5e9760c` | `finetune/ket_qua/ch19/moi_truong_nb9c.txt` |
| NB10 (Ch.21, 28/10/2026) | 0.40.12 | `d8b0f5e9760c` | `data/runs/moi_truong_nb10.txt` |

Tham số sinh của NB10 (`data/runs/e2e_P_test.meta.json`, tệp riêng): `model` ollama:qwen3.5:4b, `prompt_version` v2, `ngu_canh_version` v1, `trich_version` v2, `llm_seed` 42, `ollama_keep_alive` 0, `python` 3.13.15.

## 4. Checkpoint mô hình và mã băm

- **Mô hình chính thức** `finetune/models/F1-D2-s42`: output của NB2 Version 1 trên Kaggle (10/10/2026), `docs/ch15/bang_chung/README.md`. Thư mục `finetune/models/` bị `.gitignore` chặn (dòng 5), không có trên GitHub; nhóm giữ bản gốc.
- **Mã băm SHA-256 của các file đã chốt:** `docs/ch21/ma_bam_chot.txt`. Gồm code, corpus, đồ thị, chỉ mục, bộ câu hỏi và `finetune/models/F1-D2-s42/model.safetensors` (dòng 24). Kiểm tra bằng `python scripts/ma_bam_chot.py --kiem`.
- **Bằng chứng huấn luyện:** `docs/ch15/bang_chung/SHA256SUMS`. Kiểm tra bằng `cd docs/ch15/bang_chung && sha256sum -c SHA256SUMS`.
- **Tệp riêng** (kết quả từng câu test, phiếu chấm, file lỗi Ch.22): `docs/ch21/ma_bam_tep_rieng.txt`. Kiểm tra bằng `python scripts/bam_tep_rieng.py --kiem`.
- **Chỉ mục FAISS** `data/index/F1-D2-s42/faiss.index` có trong repo; mã băm ở `ma_bam_chot.txt` dòng 22.

## 5. Thời gian chạy (chỉ số đã đo)

| Bước | Thời gian | Nguồn |
|---|---|---|
| Huấn luyện F1-D2-s42 (Tesla T4) | 6,0 phút | `finetune/models/F1-D2-s42/train_log.json` → `phut` (tệp riêng); `docs/ch15/bang_chung/README.md` dòng 17 |
| Mã hóa 4.056 đoạn – F1-D2-s42 | 34,0 s | `data/index/F1-D2-s42/meta.json` → `info.giay_ma_hoa` |
| Mã hóa 4.056 đoạn – M2 (e5) | 27,7 s | `data/index/M2-e5/meta.json` → `info.giay_ma_hoa` |
| Truy hồi trên dev, trung bình mỗi câu: BM25 / bi-encoder / RRF | 24,5 ms / 19,3 ms / 0,07 ms | `finetune/ket_qua/ch16/rrf_dev.md`, dòng 3 |
| NB9: sinh 50 câu dev, prompt v2, qwen3.5:4b | 06:47:02 → 06:59:12 (20/10/2026) | `finetune/ket_qua/ch19/sinh_v2_qwen4b.meta.json` → `bat_dau`, `ket_thuc` |
| NB9c: sinh 50 câu dev, ngữ cảnh v2 | 10:22:17 → 10:32:49 (26/10/2026) | `finetune/ket_qua/ch19/sinh_v2nc_qwen4b.meta.json` |
| Ch.19 dev: thời gian trung bình mỗi câu | 14,6 s | `finetune/ket_qua/ch19/danh_gia_v2_qwen4b.md`, dòng cuối |
| NB10: 7 hệ nối tiếp trên 177 câu test | 09:27:43 → 13:07:47 (28/10/2026); P xong 10:09:43 | `data/runs/e2e_P_test.meta.json`, `e2e_B0_test.meta.json` (tệp riêng) |
| NB10: thời gian trả lời P, trung bình / p95 | 14,19 s / 29,67 s | `docs/ch21/ket_qua_test.json` → `tom_tat.P.giay_tb`, `giay_p95` |
| Xử lý corpus, đồ thị (Ch.2–10) | chưa đo | – |
| Sinh cặp huấn luyện bằng LLM (`make_pairs --nguon llm`) | chưa đo | – |
| NB3 (RQ1 test), lưới GraphRAG Ch.18 | chưa đo | – |
| Chatbot trên máy demo | chưa đo | – |

## 6. Kiểm tra tái lập không cần GPU

Các lệnh sau chạy trên CPU, chỉ đọc file đã có. Dùng để kiểm số trong báo cáo khớp với file kết quả:

- `python -m pytest -q tests`
- `python scripts/ma_bam_chot.py --kiem`, `python scripts/bam_tep_rieng.py --kiem`, `sha256sum -c` (mục 4)
- `python finetune/ch21_thong_ke.py --tap test --he P B1 B1v A1 A2 A3 B0` (so với `docs/ch21/ket_qua_test.md`)
- `python scripts/rq1_cham_lai.py --goc data/qa/qa_test_goc_12_10.jsonl` (bước tự kiểm phải báo "KHOP TOAN BO")
- `python scripts/thong_ke_du_lieu.py`

## 7. Thiếu bằng chứng

1. **Lưới GraphRAG Ch.18:** `finetune/ket_qua/ch18/graphrag_dev.json`, `graphrag_dev.md`, `chon_graphrag.json` không có trong repo (`git log --all` không có commit nào). `finetune/ch18_graphrag_dev.py` (dòng 9) và `docs/ch18/chot_cau_hinh.md` có nhắc tới các file này. Chỉ còn `ngu_canh_dev.jsonl`.
2. **Quy tắc chọn ghi trước:** `docs/ch16/quy_tac_chon.md` (nhắc trong `finetune/ket_qua/ch16/chon_rrf.json`) và `docs/ch18/quy_tac_chon.md` (nhắc trong `finetune/ch18_graphrag_dev.py` dòng 4) không có trong repo. Cách áp quy tắc chỉ còn trong code (`ch18_graphrag_dev.py` dòng 124–150) và trong `rrf_dev.md` mục "Ap quy tac chon".
3. **Script NB2 không có trong repo:** `finetune/chinh_bm25.py`, `finetune/danh_gia_truy_hoi.py`, `finetune/chay_ma_tran.py`, `finetune/bang_rq1.py`. Notebook `notebook2_version1.ipynb` có gọi các script này.
4. **Notebook NB3 (RQ1 test) và NB5 (chỉ mục, lưới RRF Ch.16)** không có trong repo; chỉ có output (`ket_qua_nb3_test.zip`, `finetune/ket_qua/ch16/`).
5. **Notebook sinh `pairs_llm.jsonl`** (Ch.14) không có trong repo.
