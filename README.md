# legal-graphrag – corpus-v1.0-rc6 + làm thử phương pháp (gói rc7)

Corpus 12 văn bản pháp luật về bảo vệ dữ liệu cá nhân và an ninh mạng: 4.487 đơn vị, lồng nhau theo thứ bậc Phần → Chương → Mục → Tiểu mục → Điều → Khoản → Điểm. **Định dạng chính thức (theo GVHD): MỘT file `data/corpus/units.jsonl` cho toàn bộ corpus, kèm `data/corpus/documents.json`** (đặc tả: [`data/corpus/README.md`](data/corpus/README.md)). Dựng theo quy trình Chương 5–7 của tài liệu hướng dẫn, dùng `parse_legal.py` v2.2 (xem `CHANGELOG.md`). Bản text đã được **đối chiếu với PDF bản gốc** (Chương 6): kết quả ở [`docs/ch06/TONG_HOP.md`](docs/ch06/TONG_HOP.md).

**Báo cáo trình GVHD: [`BAO_CAO_CORPUS.md`](BAO_CAO_CORPUS.md)** (phạm vi, cấu trúc, số liệu, kiểm tra, việc còn lại). Phản hồi góp ý rà soát corpus ngày 05/10/2026: [`docs/phan_hoi_gop_y_corpus.md`](docs/phan_hoi_gop_y_corpus.md).

**Báo cáo phương pháp (trả lời 8 ý góp ý của GVHD, 03/10/2026): [`BAO_CAO_PHUONG_PHAP.md`](BAO_CAO_PHUONG_PHAP.md)**
- bài toán viết lại; phương pháp đề xuất kèm hình kiến trúc; đặc tả đầu ra;
- 2 baseline × 2 LLM; LLM dự kiến; số token và chi phí;
- bằng chứng chống ảo giác.

## Thử nghiệm phương pháp (`thu_nghiem/`, chạy lại: `bash chay_thu_nghiem.sh`)

| File | Là gì |
|---|---|
| `thu_nghiem/ket_qua/truy_hoi.md` | Baseline truy hồi (BM25, TF-IDF, LSA, RRF) và GraphRAG so với BM25 cùng ngân sách |
| `thu_nghiem/ket_qua/token.md` | Số token mỗi passage / mỗi lần gọi LLM (5 bộ tách từ), token PhoBERT, chi phí theo mô hình |
| `thu_nghiem/ket_qua/ao_giac.md` | Báo động nhầm, cài 9 loại lỗi ảo giác, LLM giả lập cố tình sai qua toàn đường ống |
| `thu_nghiem/ket_qua/llm_extractive.md` | Chạy đầu–cuối B1 / P−đồ thị / P với bộ trích nguyên văn (kiểm tra đường ống, không phải kết quả) |
| `thu_nghiem/ket_qua/vi_du_dau_ra.json` | Ví dụ đầu ra đầy đủ của hệ đề xuất |
| `thu_nghiem/chay_llm.py`, `danh_gia_llm.py` | Chạy B0, B1, P−đồ thị, P trên LLM thật rồi lập bảng (KTC 95%, McNemar) |
| `thu_nghiem/colab_thu_nghiem.ipynb` | Notebook Colab: baseline vector, Qwen3-8B qua vLLM, LLM qua API (khoá đặt trong Secrets) |
| `src/llm_backends.py` | Gọi Anthropic / Gemini / OpenAI / vLLM / Ollama qua một giao diện; khoá chỉ đọc từ biến môi trường |
| `data/graph/` | Đồ thị tri thức (Ch.10): `nodes.csv`, `edges.csv`, `refs.csv`, `unresolved.csv` |
| `data/qa/qa_thu.jsonl` | Bộ câu hỏi **thử** 49 câu, chưa duyệt, **không dùng làm test** |

## Kết quả nằm ở đâu

| File | Là gì |
|---|---|
| `data/corpus/units.jsonl` | **Corpus chính thức – MỘT file** cho cả 12 văn bản, mỗi dòng một đơn vị (Chương/Mục/Điều/Khoản/Điểm), lồng nhau qua `parent_id`, `path`, `order`. Các chương sau (QA, đồ thị, truy hồi) đọc file này |
| `data/corpus/documents.json` | **MỘT file** thông tin 12 văn bản: hiệu lực, quan hệ hướng dẫn hai chiều, căn cứ, nguồn, kết quả kiểm tra PDF và đối chiếu |
| `data/corpus/corpus_stats.md` | Thống kê + kết quả kiểm tra tự động (0 lỗi) + mục "đoạn dài" so với giới hạn PhoBERT |
| `data/corpus/kiem_tra_ban_giao.md` | Kiểm tra độc lập khi bàn giao: thứ bậc, số liên tục, số Điều, cây = phẳng, nguyên văn, định dạng một file, metadata (0 lỗi) |
| `data/corpus/review_sheet.csv` | Phiếu kiểm tra thủ công: 10 Điều ngẫu nhiên mỗi văn bản (seed 42) + trường hợp khó, có cột trang PDF. **Nhóm điền**; chạy lại không mất kết quả |
| `data/corpus/kiem_tra_truoc_tag.md` | Cổng kiểm tra trước khi gắn tag (`src/kiem_tra_truoc_tag.py`) |
| `data/graph/` | **Đồ thị tri thức `kg-v1.0`** (tag git): `nodes.csv`, `edges.csv`, `refs.csv` (có `rule_id`), `unresolved.csv`, `kg_stats.json`. CSV là nguồn chính; luật trích ở `docs/rules.md`, thay đổi ở `CHANGELOG.md` |
| `docs/neo4j_demo.md` | Nạp `kg-v1.0` vào Neo4j để **xem / demo** (`scripts/nap_neo4j.py`) và các câu Cypher mẫu. Neo4j chỉ để xem, không sửa dữ liệu trong đó |
| `data/xem_cay/` | **Bản xem** dạng cây, MỘT file `corpus_cay.json` + `corpus_cay.txt` (mở bằng Notepad). Sinh từ `units.jsonl`, không phải đầu vào của chương nào |
| `data/phu_luc/` | Phụ lục bị loại khỏi corpus, kèm `phu_luc.csv` phân loại |
| `docs/check_pdf.json` | Lớp chữ của 12 PDF bản gốc (`check_pdf.py`) |
| `data/raw/` | File gốc: bộ 12 file .docx nhóm gửi ngày 30/09/2026, kèm `SHA256SUMS` và `SOURCES.md` (nguồn của từng file). 12 file PDF bản gốc (~140 MB) **không nằm trong gói zip**: `python src/nap_pdf.py <thư mục PDF>` để đưa vào và kiểm mã băm |
| `docs/ch06/` | **Chương 6**: `TONG_HOP.md`, biên bản `doi_chieu_<doc_id>.md`, danh sách chỗ lệch `<doc_id>_lech.csv` (có kết luận và căn cứ từng chỗ), `ket_luan_soat.csv`, ảnh soát `anh_soat/xem_lai/` |
| `data/interim/ocr/`, `ocr2/` | Kết quả OCR 2 lần của 12 PDF (dùng cho đối chiếu) |
| `data/corrections/` | Sửa lỗi bản text; không sửa file gốc |
| `inventory.xlsx`, `docs/` | Bảng kiểm kê; bảng nhóm đã xác nhận (`docs/inventory_nhom_xac_nhan_2026-09-30.csv`); nhật ký các ô đã sửa |

## Bản xem dạng cây `data/xem_cay/corpus_cay.json` (mỗi cấp con có tên riêng)

```json
{"doc_id": "L91_2025", "ten": "Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15",
 "thong_tin": { "...số hiệu, hiệu lực, quan hệ, căn cứ, số đơn vị..." },
 "chuong": [
   {"id": "L91_2025.CII", "so": "II", "ten": "BẢO VỆ DỮ LIỆU CÁ NHÂN",
    "muc": [
      {"id": "L91_2025.CII.M1", "so": "1", "ten": "BẢO VỆ DỮ LIỆU CÁ NHÂN TRONG QUÁ TRÌNH XỬ LÝ ...",
       "dieu": [
         {"id": "L91_2025.D9", "so": "9", "ten": "Sự đồng ý của chủ thể dữ liệu cá nhân",
          "khoan": [
            {"id": "L91_2025.D9.K2", "so": "2", "noi_dung": "Sự đồng ý ... biết rõ các thông tin sau đây:",
             "diem": [ {"id": "L91_2025.D9.K2.Pa", "so": "a", "noi_dung": "Loại dữ liệu cá nhân được xử lý, ..."} ]}
          ]}
       ]}
    ]}
 ]}
```

- Đủ 7 cấp theo Luật 64/2025: `phan` → `chuong` → `muc` → `tieu_muc` → `dieu` → `khoan` → `diem`, mỗi cấp nằm **bên trong** cấp cha. Văn bản không có cấp nào thì bỏ qua cấp đó. 12 văn bản hiện tại không dùng Phần và Tiểu mục.
- Chương không có Mục thì chứa thẳng `dieu`. Văn bản không có Chương (TT47) thì bắt đầu bằng `dieu`.
- `cau_dan` chỉ xuất hiện khi khác `noi_dung`, ví dụ khoản ngầm K0.
- `id` giống hệt `units.jsonl`. `build_tree.py` dựng ngược cây ra bản phẳng và đối chiếu từng trường, lệch 0.

**Xem khác biệt giữa bản phẳng và bản cây:**

```bash
python src/xem_cay.py L91_2025.D4 --tom     # in Điều 4 Luật 91 ở cả 2 dạng, cạnh nhau
```

## Chạy lại từ đầu

```bash
pip install -r requirements.txt
bash chay_corpus.sh            # Windows: chạy lần lượt các lệnh python trong file này
```

Các bước trong script (đầu ra chính: MỘT `units.jsonl` + `documents.json`):
- `checksum --verify`
- `inventory_to_json`
- `parse_legal all`
- `tach_phu_luc`
- `build_tree`
- `kiem_tra_thu_bac` (thứ bậc 7 cấp và thứ tự số)
- `kiem_tra_ban_giao` (kiểm tra độc lập, đọc lại .docx không qua bộ tách)
- `parse_legal sample`
- `pytest` (toàn bộ test: 72 pass, 1 bỏ qua)

Trước khi gắn tag: `python src/kiem_tra_truoc_tag.py corpus-v1.0` (hoặc `bash gan_tag_corpus.sh corpus-v1.0`, chỉ gắn khi cổng ĐẠT).

Đối chiếu với PDF (Chương 6) chạy riêng bằng `bash chay_doi_chieu.sh <thư mục PDF>` vì cần PDF và Tesseract tiếng Việt; kết quả đã có sẵn trong `docs/ch06/`.

**Khi nhóm sửa bảng kiểm kê:**

1. Chép bảng mới đè lên `docs/inventory_goc_nhom.xlsx`, giữ nguyên tên cột. Nếu nhóm chỉ có bản .csv thì chép đè lên `docs/inventory_goc_nhom.csv` và xoá file .xlsx, vì script ưu tiên đọc .xlsx.
2. Chạy `python src/csv_to_inventory.py`. Script sinh lại `inventory.xlsx` và `docs/inventory_hoan_chinh.csv`.
3. Chạy `python src/ghi_sources.py && python src/checksum.py`.
4. Chạy `bash chay_corpus.sh`.

Nếu thêm PDF vào `data/raw/`, chạy lại `python src/checksum.py`. Khi thiếu PDF (giải nén từ zip), `checksum --verify` vẫn qua vì chỉ kiểm các file có mặt.

Đọc corpus trong code:

```python
import sys; sys.path.insert(0, "src")
from corpus import load_corpus, load_tree
docs, units = load_corpus()          # bản phẳng, chỉ đơn vị còn hiệu lực
cay = load_tree("L91_2025")          # cây của Luật 91
```

## Việc nhóm còn phải làm trước khi gắn tag corpus-v1.0
Cổng `python src/kiem_tra_truoc_tag.py corpus-v1.0` liệt kê đủ; hiện còn các việc sau.
1. **Kiểm tra lại Chương 6** (người kiểm tra lại, theo nhiệm vụ 6.2): xem ảnh `docs/ch06/anh_soat/xem_lai/`, ký vào mục 6 của mỗi biên bản; xác nhận 4 dòng sửa trong `data/corrections/` (đổi `nguoi_soat`).
2. Điền `review_sheet.csv` (117 Điều) theo nguyên tắc kiểm tra chéo: người tải văn bản nào thì không kiểm văn bản đó.
3. Điền các ô còn trống trong bảng kiểm kê: `xac_nhan_hieu_luc_nguon_2`, `nguoi_tai`, `ngay_tai`. Ghi lại ngày tra nguồn 1 của ND332, ND329, ND327, ND343 (đang trùng ngày ban hành).
4. Xác nhận số văn bản (12; một tin nhắn ghi 13). Nếu có văn bản thứ 13 thì gửi .docx + PDF.
5. Báo GVHD về 3 danh mục quy phạm và QCVN 12:2026/BCA ở phần phụ lục, và lỗi đánh máy của chính bản gốc ND331 (trang 12).
6. Lớp lịch sử chỉ giữ metadata (L24_2018, L86_2015, ND13_2023, ND142_2016); nhóm đã quyết định không đưa toàn văn vì đã hết hiệu lực. Còn: kiểm tra ngày ban hành NĐ 142/2016.
7. Xác nhận quan hệ của TT47 trên lược đồ: đã ghi "hướng dẫn L116" (khoản 5 Điều 27 Luật 116) và "căn cứ L91".
