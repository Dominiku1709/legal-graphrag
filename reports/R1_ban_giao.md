# Bàn giao R1 – Sửa đồ thị, bỏ quan hệ thay thế, freeze kg-v1.0

Cập nhật: 2026-10-08. Đề bài: `Huong_dan_viet_paper_KG_v3/01_R1_Sua_do_thi_va_freeze.docx` (người làm Phúc, người duyệt Minh). Bản ở gốc repo cũ hơn, chỉ khác số hiệu đầu việc.

## Bối cảnh repo
- Repo: `code/repo/legal-graphrag-KN`, nhánh **`KN`** (orphan, chỉ dùng cho Knowledge Graph), remote `origin` = github.com/Dominiku1709/legal-graphrag (private). Nhánh `main` không động tới.
- `9cff513` = baseline, chép nguyên trạng `storage/legal-graphrag` trước R1. Thư mục `storage/legal-graphrag` (bản cũ, không có git) **không sửa**.
- Repo đặt `core.autocrlf=false` (chỉ trong repo) để diff đúng từng byte.

## Quyết định đã chốt với người dùng
1. ~~Không commit cho tới khi người dùng cho phép.~~ **2026-10-08:** người dùng cho phép commit và push R1. **Tag `kg-v1.0` vẫn do người dùng gắn, sau khi Minh duyệt.**
2. **RQ4 đã bỏ khỏi bài toán.** Bỏ quan hệ thay thế và 4 văn bản lịch sử (L24_2018, L86_2015, ND13_2023, ND142_2016). Phần lọc hiệu lực theo ngày (`as_of`, `only_valid`…) **giữ nguyên**, để dành cho việc khác.
3. Bảng kiểm kê gốc của nhóm chỉ có 12 văn bản. 4 dòng lịch sử do `csv_to_inventory.py` tự thêm, nên được sửa từ gốc ở đó.
4. Quy tắc phạm vi **chỉ đọc `lead`**, không đọc `text`. X trong corpus thì phân giải vào X. Cụm tự ghi tên văn bản được ưu tiên. Id ngoài corpus có dạng `NGOAI:<số hiệu>`.
5. `DOC_HINTS` trong `query_preprocess.py` **giữ** các mục văn bản cũ, để "Luật ANM 2018" không bị gán nhầm sang L116.
6. Không viết lại báo cáo cũ (`BAO_CAO_*.md`, các mục CHANGELOG cũ).
7. ~~Ba lỗi trích khác không sửa trong R1.~~ **Đổi ngày 2026-10-08:** người dùng đồng ý sửa trước khi freeze (Thay đổi 3 trong CHANGELOG), vì đọc tay phát hiện 19 cạnh sai nằm im trong `refs.csv` và Luật 91 có 0 cạnh `QUY_DINH_CHI_TIET`.
8. Mọi phần Claude soạn (lý do đọc tay, đề xuất đích đúng) phải được thành viên nhóm duyệt (nguyên tắc trong `00_Tong_quan`). Cột `trang_thai_duyet` / `xac_nhan_doc_tay` trong 2 CSV báo cáo.
9. **Chốt 2026-10-08 (phương án b):** gắn `kg-v1.0` khi R1 xong, không chờ hạng mục 5–7 của `kiem_tra_truoc_tag.py` (review_sheet, nguồn hiệu lực thứ 2, biên bản OCR). Ba hạng mục này có từ trước R1, thuộc cổng của tag corpus, không chặn R2. Cần Minh đồng ý khi duyệt R1.

## Đã làm: các commit R1 (trên `9cff513`)
Mỗi commit tự nhất quán: chạy lại code của commit nào thì ra đúng dữ liệu graph trong commit đó; `pytest` đạt ở mọi commit (đã kiểm trên worktree sạch).

| Commit | Nội dung | pytest |
|---|---|---|
| `fc387cb` | Thêm `Huong_dan_viet_paper_KG_v3/` (23 docx); `.gitignore` bỏ qua tệp khoá Office | – |
| `8781848` | LF: thêm `newline="\n"` ở 10 chỗ ghi file (6 script), không đổi nội dung | 69 |
| `f589b72` | **Thay đổi 1**: bỏ quan hệ thay thế + 4 văn bản lịch sử; dữ liệu corpus sinh lại; graph sau Thay đổi 1 (node 4.559, cạnh 8.904) | 69 |
| `59187b8` | **Thay đổi 2**: `R_SCOPE_INHERIT`, `NGOAI:<số hiệu>`, cột `rule_id`, `docs/rules.md`, khảo sát (`R1_d43_before.csv`, `R1_scope_matches.csv`); graph = `reports/R1_refs_truoc_thay_doi_3.csv` | 76 |
| `5f54bad` | **Thay đổi 3**: phạm vi danh sách dẫn chiếu; `tests/test_danh_sach_dan_chieu.py`; bản lưu graph trước Thay đổi 3 + `scripts/r1_so_sanh_thay_doi_3.py` | 85 |
| `87fd4bc` | `scripts/check_integrity.py`, `scripts/kg_stats.py` | 85 |
| `47904ba` | Báo cáo đọc tay, `scripts/r1_phieu_doc_tay.py`, CHANGELOG `kg-v1.0`, `kiem_tra_truoc_tag.md`, bàn giao | 85 |
| (commit cuối) | `data/graph/kg_stats.json` sinh trên worktree sạch tại `47904ba` (`dirty: false`); cập nhật bàn giao và CHANGELOG | 85 |

Ghi chú về cách tách: `extract_refs.py` và `docs/rules.md` của `59187b8` là bản trước Thay đổi 3, dựng lại và kiểm bằng cách chạy ra `refs.csv`/`unresolved.csv` giống từng byte bản đã lưu. Graph của `f589b72` dựng bằng `extract_refs.py` của baseline + `build_graph.py` mới; khớp số liệu Thay đổi 1 trong CHANGELOG.

## Số liệu (từ `kg_stats.json` và script so sánh)
| Chỉ số | Trước R1 | Sau thay đổi 1–2 | Hiện tại (sau thay đổi 3) |
|---|---|---|---|
| Node | 4.563 | 4.559 | 4.559 |
| Cạnh | 8.916 | 8.885 | 8.948 |
| THAM_CHIEU (cùng/liên VB) | 825 (757/68) | 806 (738/68) | 825 (755/70) |
| QUY_DINH_CHI_TIET (tới L91/L116) | 18 (0/18) | 18 (0/18) | 62 (16/46) |
| Đích có cấp con | 458/825 | 448/806 | 460/825 |
| THAM_CHIEU_VB / THAY_THE | 4 / 4 | 0 / 0 | 0 / 0 |
| Unresolved (ngoài corpus / không tồn tại) | 117 (76/41) | 139 (115/24) | 117 (115/2) |

Kiểm tra cuối (2026-10-08, worktree sạch tại `47904ba`):
- Chạy lại toàn chuỗi `csv_to_inventory → inventory_to_json → parse_legal all → build_tree → extract_refs → build_graph`: mọi file giống hệt từng byte, trừ `inventory.xlsx` (nội dung các sheet giống hệt; chỉ khác dấu thời gian lưu file do openpyxl).
- `pytest`: 85 passed, 2 skipped. `check_integrity.py`: 8/8 ĐẠT.
- `kiem_tra_truoc_tag.py kg-v1.0`: hạng mục 1–4 và 8 ĐẠT; 5–7 là việc người làm, chưa đạt từ trước R1 (xem quyết định 9).
- `kg_stats.py`: commit `47904ba`, `dirty: false`.
- So sánh trước/sau Thay đổi 3 (`python scripts/r1_so_sanh_thay_doi_3.py`): `refs.csv` mất 20 (19 cạnh sai + 1 đổi loại), thêm 83, không dòng nào khác đổi. Đã đọc từng dòng. Bản sửa đầu làm sai `ND333_2026.D25.K1.Pc`, đã sửa luật và thêm test.
- 24/24 dòng trong `R1_loi_an_trong_refs.csv` có `sau_sua_luat_trich` = đã sửa / giữ nguyên đúng.

## Giới hạn đã biết của kg-v1.0
- Hai dòng "khong ton tai trong corpus":
  - `ND330_2026.D11.K4 → D11.K1.Pdd`: văn bản gốc ghi "điểm d, đ khoản 1" nhưng khoản 1 chỉ có a–d (lỗi soạn thảo của nghị định, đã đối chiếu bản TVPL).
  - `L116_2025.D43.K14 → D29.K8`: tên "Luật Hóa chất số 69/2025/QH15" đứng sau một mệnh đề khác; đích đúng là `NGOAI:69/2025/QH15` (ngoài corpus, không mất cạnh).
- Từ sau tag **không sửa luật trích**. Lỗi phát hiện khi chấm (R3/R4) được ghi nhãn, không sửa code; đó là số liệu precision/recall.

## Phát hiện ngoài R1 (không sửa, báo nhóm)
- `src/checksum.py --verify` chỉ kiểm file đang có trong `data/raw`, không báo thiếu file. Repo (từ baseline) không có 12 PDF gốc mà `data/raw/SHA256SUMS` liệt kê, nên hạng mục 1 của `kiem_tra_truoc_tag` ghi "13 file OK" (bản trong `storage` ghi 25). Cần quyết định: đưa 12 PDF vào repo (hoặc Git LFS), hoặc cho `checksum.py` báo file thiếu.
- `inventory.xlsx` không tái lập được từng byte (dấu thời gian openpyxl). Không ảnh hưởng dữ liệu; nếu cần thì cố định `wb.properties.modified` và ngày trong zip.

## Việc còn lại
1. **Phúc duyệt 2 CSV đọc tay** (đọc `reports/R1_phieu_doc_tay.md`):
   - `R1_khong_ton_tai_con_lai.csv`: cột `trang_thai_duyet` → `Phúc đã duyệt` / `Phúc đã sửa`. Chỉ 2 dòng còn trong unresolved cần đọc kỹ.
   - `R1_loi_an_trong_refs.csv`: cột `xac_nhan_doc_tay` → `dung` / `sai - …` / `mo_ho - …`.
   - Sau đó Claude kiểm không còn ô trống / dòng "chờ", rồi commit hai CSV (`python scripts/r1_phieu_doc_tay.py` nếu cần sinh lại phiếu). Việc này không đổi dữ liệu graph, không cần sinh lại `kg_stats.json`.
2. **Minh duyệt R1**: CHANGELOG mục `kg-v1.0`, `data/graph/kg_stats.json`, `python scripts/check_integrity.py`, 2 CSV đọc tay; đồng ý phương án b (quyết định 9).
3. **Người dùng gắn tag** (sau bước 1–2): `git tag -a kg-v1.0 -m "kg-v1.0"` rồi `git push origin kg-v1.0`. Không tự gắn tag.
4. Sau đó mới làm **R2** (`Huong_dan_viet_paper_KG_v3/02_R2_Script_lay_mau_va_sheet_cham.docx`). Lưu ý cho R2:
   - Chỉ bắt đầu khi `git describe` = `kg-v1.0` và working tree sạch ở các đường dẫn dữ liệu (R2 ghi commit hash vào `sampling_log.json`).
   - Kích thước tầng khác số trong docx R2 (số đó là trước R1): THAM_CHIEU liên VB 70, QUY_DINH_CHI_TIET 62, unresolved "không tồn tại" 2 → tổng ≈ 420 dòng chấm (docx ước 370). Thiếu giờ thì giảm THAM_CHIEU cùng VB 150 → 120, không cắt tầng chấm toàn bộ.

## Ghi chú cho paper (W4, W7)
- Số loại cạnh trong đồ thị: 9 (không phải 11 như `00_Tong_quan`): 3 cấu trúc (`THUOC`, `KE_TIEP`, `DINH_NGHIA`), 3 cấp văn bản (`BAN_HANH`, `HUONG_DAN`, `CAN_CU`), 3 do bộ trích (`THAM_CHIEU`, `QUY_DINH_CHI_TIET`, `UY_QUYEN`). Chỉ nhóm cuối cần chấm tay.
- Nhận định "Luật 91 có 0 cạnh uỷ quyền" trong `00_Tong_quan` là do lỗi bộ trích, đã sửa (nay 16). R6 phải chạy trên kg-v1.0.
- Lỗi kiểu "đích có thật nhưng sai văn bản" không kiểm tra tự động nào bắt được → lý do cần chấm precision bằng tay (R3).

## Lưu ý môi trường (Windows)
- `kg_stats.py` coi mọi dòng của `git status --porcelain` là `dirty` (kể cả file lạ như `.vscode/settings.json`, docx cũ ở gốc). Sinh `kg_stats.json` trên worktree sạch: `git worktree add --detach <thư mục tạm> HEAD`.
- Chạy script có subprocess với `PYTHONUTF8=1`. Nếu không, `kiem_tra_truoc_tag.py` crash vì cp1252.
- Lệnh build graph: `python src/extract_refs.py && python src/build_graph.py`.
- Chuỗi đầy đủ: `csv_to_inventory → inventory_to_json → parse_legal all → build_tree → extract_refs → build_graph`.
- LibreOffice mở `inventory.xlsx` sẽ khoá file (`.~lock.inventory.xlsx#`). Đóng mà không lưu trước khi chạy `csv_to_inventory.py` hoặc `git checkout`.
- Heredoc trong Bash tool trên máy này xử lý `\n` sai. Script có dấu `\` nên ghi ra file rồi chạy.
