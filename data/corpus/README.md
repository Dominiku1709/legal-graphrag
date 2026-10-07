# Corpus chính thức – định dạng

Theo yêu cầu của GVHD: **nhóm dùng MỘT file `units.jsonl` cho toàn bộ corpus, kèm `documents.json`.**

| File | Là gì | Ai sinh |
|---|---|---|
| `units.jsonl` | **Một** file cho cả 12 văn bản. Mỗi dòng là một đơn vị: Chương, Mục, Điều, Khoản hoặc Điểm (4.487 dòng) | `parse_legal.py` |
| `documents.json` | **Một** file, mỗi văn bản một mục: 12 văn bản có toàn văn + 4 văn bản lớp lịch sử chỉ có metadata | `inventory_to_json.py` + `parse_legal.py` |
| `corpus_stats.md` | Thống kê, kết quả kiểm tra tự động, mục "đoạn dài" | `parse_legal.py validate` |
| `review_sheet.csv` | Phiếu kiểm tra thủ công chéo (nhóm điền) | `parse_legal.py sample` |
| `kiem_tra_ban_giao.md` | Kiểm tra độc lập với bộ tách | `kiem_tra_ban_giao.py` |
| `kiem_tra_truoc_tag.md` | Cổng kiểm tra trước khi gắn tag | `kiem_tra_truoc_tag.py` |

**Không có file tách theo từng văn bản.** Các bản phụ nằm ngoài thư mục này và không chương nào đọc chúng làm đầu vào:
- `data/xem_cay/`: bản xem dạng cây (`corpus_cay.json`, `corpus_cay.txt`), sinh từ `units.jsonl`.
- `data/phu_luc/`: phụ lục bị loại khỏi corpus.

Không sửa tay hai file chính. Muốn sửa nội dung thì thêm dòng vào `data/corrections/<doc_id>.csv` rồi chạy `bash chay_corpus.sh`.

## Trường của `units.jsonl` (đúng mục "Trường của units.jsonl" của tài liệu)

| Trường | Ý nghĩa | Ví dụ |
|---|---|---|
| `id` | Mã đơn vị: `<doc_id>.D<n>[.K<n>[.P<chữ>]]`; Chương `.C<La Mã>`, Mục `.M<n>`; điểm đ là `Pdd` | `L91_2025.D9.K2.Pa` |
| `doc_id` | Văn bản chứa đơn vị (khớp `documents.json`) | `L91_2025` |
| `level` | `chuong` \| `muc` \| `dieu` \| `khoan` \| `diem` (bộ tách nhận thêm `phan`, `tieu_muc`) | `diem` |
| `number` | Số / chữ của đơn vị | `a` |
| `parent_id` | Đơn vị cha; `null` nếu là cấp cao nhất | `L91_2025.D9.K2` |
| `order` | Thứ tự trong văn bản | `83` |
| `heading` | Tên Chương / Mục / Điều | |
| `lead` | Câu dẫn (Điều/Khoản có cấp con) | |
| `text` | Nội dung nguyên văn | `Loại dữ liệu cá nhân được xử lý, …` |
| `path` | Đường dẫn các cấp cha | `["Chương II. …", "Mục 1. …", "Điều 9. …", "Khoản 2"]` |
| `text_with_context` | Tên văn bản > Điều > câu dẫn > nội dung (bỏ tên Chương/Mục). Đây là chuỗi đưa vào mô hình truy hồi | |
| `full_text` | Toàn văn Điều (chỉ ở cấp Điều) | |
| `status` | `con_hieu_luc` / `het_hieu_luc` (sao từ văn bản) | `con_hieu_luc` |

Quan hệ lồng nhau Văn bản > Chương > Mục > Điều > Khoản > Điểm nằm ngay trong file này, qua `parent_id`, `path` và `order`.

## Trường chính của `documents.json`

| Nhóm | Trường |
|---|---|
| Định danh | `doc_id`, `title`, `short_title`, `number`, `type`, `issuer` |
| Hiệu lực | `issued`, `effective_from`, `effective_to`, `status` |
| Lớp | `layer`: `chinh` / `tuy_chon` (có toàn văn) hoặc `lich_su` (chỉ metadata, đã hết hiệu lực) |
| Quan hệ (khai báo hai chiều) | `replaces` / `replaced_by`, `guides` / `guided_by` |
| Căn cứ ban hành | `can_cu` (văn bản trong corpus được nêu ở dòng "Căn cứ …"), `preamble_bases`, `closing` |
| Nguồn | `source_url` (chính thức), `text_source_url` (bản text), `source_format`, `has_text_layer`, `sha256`, `downloaded_by`, `downloaded_at` |
| Kiểm chứng | `kiem_tra_pdf` (kết quả `check_pdf.py`), `doi_chieu_pdf` (kết quả Chương 6, biên bản) |
| Khác | `expected_articles`, `notes` |

Đọc trong code:
```python
import sys; sys.path.insert(0, "src")
from corpus import load_corpus
docs, units = load_corpus()      # {doc_id: văn bản}, {id: đơn vị còn hiệu lực}
```
