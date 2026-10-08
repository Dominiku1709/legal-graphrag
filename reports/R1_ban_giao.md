# Bàn giao R1 – Sửa đồ thị, bỏ quan hệ thay thế, freeze kg-v1.0

Cập nhật: 2026-10-08. Đề bài: `Huong_dan_viet_paper_KG_v3/01_R1_Sua_do_thi_va_freeze.docx` (người làm Phúc, người duyệt Minh). Bản ở gốc repo cũ hơn, chỉ khác số hiệu đầu việc.

## Bối cảnh repo
- Repo: `code/repo/legal-graphrag-KN`, nhánh **`KN`** (orphan, chỉ dùng cho Knowledge Graph), remote `origin` = github.com/Dominiku1709/legal-graphrag (private).
- Commit duy nhất trên `KN`: `9cff513` = baseline, chép nguyên trạng `storage/legal-graphrag` trước R1. Đã push `origin/KN`. Nhánh `main` không động tới.
- Thư mục `storage/legal-graphrag` (bản cũ, không có git) **không sửa**.
- Repo đặt `core.autocrlf=false` (chỉ trong repo) để diff đúng từng byte.

## Quyết định đã chốt với người dùng
1. **Không commit, không gắn tag** cho tới khi người dùng cho phép. Mọi thay đổi R1 hiện chỉ nằm trong working tree.
2. **RQ4 đã bỏ khỏi bài toán.** Bỏ quan hệ thay thế và 4 văn bản lịch sử (L24_2018, L86_2015, ND13_2023, ND142_2016). Phần lọc hiệu lực theo ngày (`as_of`, `only_valid`…) **giữ nguyên**, để dành cho việc khác.
3. Bảng kiểm kê gốc của nhóm chỉ có 12 văn bản. 4 dòng lịch sử do `csv_to_inventory.py` tự thêm, nên được sửa từ gốc ở đó.
4. Quy tắc phạm vi **chỉ đọc `lead`**, không đọc `text`. X trong corpus thì phân giải vào X. Cụm tự ghi tên văn bản được ưu tiên. Id ngoài corpus có dạng `NGOAI:<số hiệu>`.
5. `DOC_HINTS` trong `query_preprocess.py` **giữ** các mục văn bản cũ, để "Luật ANM 2018" không bị gán nhầm sang L116.
6. Không viết lại báo cáo cũ (`BAO_CAO_*.md`, các mục CHANGELOG cũ).
7. ~~Ba lỗi trích khác không sửa trong R1.~~ **Đổi ngày 2026-10-08:** người dùng đồng ý sửa trước khi freeze (Thay đổi 3 trong CHANGELOG), vì đọc tay phát hiện 19 cạnh sai nằm im trong `refs.csv` và Luật 91 có 0 cạnh `QUY_DINH_CHI_TIET`.
8. Mọi phần Claude soạn (lý do đọc tay, đề xuất đích đúng) phải được thành viên nhóm duyệt (nguyên tắc trong `00_Tong_quan`). Cột `trang_thai_duyet` / `xac_nhan_doc_tay` trong 2 CSV báo cáo.
9. **Chốt 2026-10-08 (phương án b):** gắn `kg-v1.0` khi R1 xong, không chờ hạng mục 5–7 của `kiem_tra_truoc_tag.py` (review_sheet, nguồn hiệu lực thứ 2, biên bản OCR). Ba hạng mục này có từ trước R1, thuộc cổng của tag corpus, không chặn R2. Cần Minh đồng ý khi duyệt R1.

## Đã làm (working tree, chưa commit)
| Việc | File chính |
|---|---|
| Ghi xuống dòng LF để tái lập được trên Windows | `csv_to_inventory`, `inventory_to_json`, `parse_legal`, `kiem_tra_ban_giao`, `kiem_tra_truoc_tag`, `build_tree` |
| Bỏ lớp lịch sử và quan hệ thay thế | `csv_to_inventory.py`, `inventory_to_json.py` → `inventory.xlsx` (12 dòng), `documents.json` (12 mục) |
| Bỏ cạnh `THAY_THE` | `build_graph.py` |
| Bỏ phần kiểm tra lớp lịch sử, bỏ `luu_y_hieu_luc` | `kiem_tra_ban_giao`, `kiem_tra_truoc_tag`, `build_tree`, `answer_gen`, `pipeline`, test |
| Quy tắc phạm vi kế thừa và chuẩn hoá `NGOAI:` | `src/extract_refs.py` (`pham_vi_ke_thua`, `scope_sources`, `ngoai_id`) |
| Cột `rule_id` | `src/extract_refs.py`, `docs/rules.md` |
| Script toàn vẹn (8 hạng mục) | `scripts/check_integrity.py` |
| Thống kê | `scripts/kg_stats.py` → `data/graph/kg_stats.json` (hiện `"dirty": true`) |
| Khảo sát và báo cáo | `scripts/r1_khao_sat_pham_vi.py`, `scripts/r1_khong_ton_tai.py`, `reports/R1_d43_before.csv`, `reports/R1_scope_matches.csv`, `reports/R1_khong_ton_tai_con_lai.csv` |
| Test mới | `tests/test_pham_vi_ke_thua.py` (+ sửa `test_extract_refs.py`, `test_gop_y_corpus.py`) |
| Thay đổi 3: phạm vi danh sách dẫn chiếu (`;`, `hoặc`, `R_SCOPE_INHERIT_TEN`, "Điểm/Khoản" viết hoa, "và biện pháp thi hành", mục "khoản N," đứng trước, "điểm P khoản A và khoản B", mệnh đề `QUY_DINH_CHI_TIET`) | `src/extract_refs.py`, `docs/rules.md`, `tests/test_danh_sach_dan_chieu.py` (9 test) |
| Đọc tay (bản nháp Claude, đã đối chiếu bản TVPL) | `reports/R1_khong_ton_tai_con_lai.csv`, `reports/R1_loi_an_trong_refs.csv`, `reports/R1_phieu_doc_tay.md` |
| Bản lưu graph trước Thay đổi 3 (phiếu đọc tay trỏ số dòng vào đây, vì `refs.csv` mới đã dịch dòng) | `reports/R1_refs_truoc_thay_doi_3.csv`, `reports/R1_unresolved_truoc_thay_doi_3.csv` |
| CHANGELOG | Mục `## kg-v1.0` ở đầu `CHANGELOG.md` (3 thay đổi) |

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

Kiểm tra lần cuối (2026-10-08, sau thay đổi 3):
- `pytest`: 85 passed, 2 skipped.
- `check_integrity.py`: 8/8 ĐẠT.
- `kiem_tra_truoc_tag.py kg-v1.0`: hạng mục 1–4 và 8 ĐẠT; 5–7 là việc người làm, chưa đạt từ trước R1.
- `extract_refs` + `build_graph` chạy lại: 4 file graph giống hệt từng byte.
- So sánh trước/sau thay đổi 3 (`refs.csv`): mất 20 (19 cạnh sai + 1 đổi loại), thêm 83, không dòng nào khác đổi. Đã đọc từng dòng thêm/mất. Bản sửa đầu làm sai `ND333_2026.D25.K1.Pc`, đã sửa luật và thêm test.
- 24/24 dòng trong `R1_loi_an_trong_refs.csv` có cột `sau_sua_luat_trich` = đã sửa / giữ nguyên đúng.

## Hai dòng "khong ton tai" còn lại (giới hạn đã biết của kg-v1.0)
- `ND330_2026.D11.K4 → D11.K1.Pdd`: văn bản gốc ghi "điểm d, đ khoản 1" nhưng khoản 1 chỉ có a–d (lỗi soạn thảo của nghị định, đã đối chiếu bản TVPL).
- `L116_2025.D43.K14 → D29.K8`: tên "Luật Hóa chất số 69/2025/QH15" đứng sau một mệnh đề khác; đích đúng là `NGOAI:69/2025/QH15` (ngoài corpus, không mất cạnh).

## Việc còn lại
1. **Phúc duyệt 2 CSV đọc tay** (đọc `reports/R1_phieu_doc_tay.md`; phiếu mô tả trạng thái TRƯỚC thay đổi 3):
   - `R1_khong_ton_tai_con_lai.csv`: cột `trang_thai_duyet` → `Phúc đã duyệt` / `Phúc đã sửa`.
   - `R1_loi_an_trong_refs.csv`: cột `xac_nhan_doc_tay` → `dung` / `sai - …` / `mo_ho - …`.
   - Claude kiểm không còn ô trống, không còn dòng "chờ".
2. Khi được cho phép: commit tách theo từng thay đổi logic, message `R1: ...`, đuôi `Co-Authored-By` theo hướng dẫn của phiên. Gợi ý thứ tự:
   1. LF
   2. `csv_to_inventory`
   3. `inventory_to_json` + dữ liệu sinh lại
   4. `build_graph` THAY_THE
   5. phần kiểm tra lớp lịch sử
   6. `luu_y_hieu_luc`
   7. graph sau Thay đổi 1
   8. phạm vi kế thừa + `NGOAI:` + test + graph
   9. `rule_id` + `docs/rules.md` + graph
   10. Thay đổi 3: `extract_refs.py` + `tests/test_danh_sach_dan_chieu.py` + `docs/rules.md` + graph
   11. `check_integrity.py`
   12. `kg_stats.py`
   13. reports + CHANGELOG
   (Bước 8, 9, 10 cùng sửa `extract_refs.py`/`rules.md`; nếu khó tách bằng `git add -p` thì gộp 8–10 thành một commit "R1: luật phạm vi văn bản".)
3. Sau commit code: chạy lại `python scripts/kg_stats.py` để có `commit` thật và `"dirty": false`, rồi commit `kg_stats.json`.
4. Minh duyệt → **người dùng** gắn tag `kg-v1.0`. Không tự gắn tag.
5. Sau đó mới làm R2 (`Huong_dan_viet_paper_KG_v3/02_R2_Script_lay_mau_va_sheet_cham.docx`, chưa đọc).

## Ghi chú cho paper (W4, W7)
- Số loại cạnh trong đồ thị: 9 (không phải 11 như `00_Tong_quan`): 3 cấu trúc (`THUOC`, `KE_TIEP`, `DINH_NGHIA`), 3 cấp văn bản (`BAN_HANH`, `HUONG_DAN`, `CAN_CU`), 3 do bộ trích (`THAM_CHIEU`, `QUY_DINH_CHI_TIET`, `UY_QUYEN`). Chỉ nhóm cuối cần chấm tay.
- Nhận định "Luật 91 có 0 cạnh uỷ quyền" trong `00_Tong_quan` là do lỗi bộ trích, đã sửa (nay 16). R6 phải chạy trên kg-v1.0.
- Lỗi kiểu "đích có thật nhưng sai văn bản" không kiểm tra tự động nào bắt được → lý do cần chấm precision bằng tay (R3).

## Lưu ý môi trường (Windows)
- Chạy script có subprocess với `PYTHONUTF8=1`. Nếu không, `kiem_tra_truoc_tag.py` crash vì cp1252.
- Lệnh build graph: `python src/extract_refs.py && python src/build_graph.py`.
- Chuỗi đầy đủ: `csv_to_inventory → inventory_to_json → parse_legal all → build_tree → extract_refs → build_graph`.
- LibreOffice mở `inventory.xlsx` sẽ khoá file (`.~lock.inventory.xlsx#`). Đóng mà không lưu trước khi chạy `csv_to_inventory.py` hoặc `git checkout`.
- Heredoc trong Bash tool trên máy này xử lý `\n` sai. Script có dấu `\` nên ghi ra file rồi chạy.
