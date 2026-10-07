# CHANGELOG

## corpus-v1.0-rc6 (2026-10-05) – sửa theo góp ý rà soát corpus và yêu cầu GVHD (gói `legal-graphrag_rc7`)

Bảng phản hồi từng góp ý: `docs/phan_hoi_gop_y_corpus.md`. Nội dung `units.jsonl` **không đổi** so với rc5: cùng mã băm `1b8d3f34…`, 4.487 đơn vị.

- **Định dạng theo GVHD: MỘT `units.jsonl` + `documents.json`.**
  - `data/corpus/` chỉ còn hai file chính và các báo cáo kiểm tra. Đặc tả trường ở `data/corpus/README.md`.
  - Bỏ 24 file tách theo văn bản (`data/corpus/cay/<mã>.json`, `.txt`).
  - Bản xem dạng cây chuyển thành **một** file `data/xem_cay/corpus_cay.json` (+ `corpus_cay.txt` để đọc). Phụ lục chuyển sang `data/phu_luc/`.
  - Sửa đường dẫn ở `build_tree`, `corpus.load_tree`, `xem_cay`, `kiem_tra_thu_bac`, `kiem_tra_ban_giao`, `tach_phu_luc`.
- **Lớp lịch sử (RQ4).** Thêm 4 văn bản chỉ có metadata: L24_2018, L86_2015, ND13_2023, ND142_2016. Mỗi văn bản có `layer = lich_su`, `status = het_hieu_luc` và ngày hết hiệu lực theo điều khoản hiệu lực của văn bản thay thế.
  - `documents.json`: 16 mục. Quan hệ thay thế đã hai chiều.
  - Đồ thị: 16 nút VanBan, 4 cạnh THAY_THE, 4 cạnh THAM_CHIEU_VB tới văn bản cũ. Số tham chiếu chưa giải quyết giảm 4, còn 117.
  - Hệ hỏi đáp thêm câu lưu ý khi câu hỏi nhắc văn bản đã hết hiệu lực tại ngày áp dụng (`pipeline.luu_y_hieu_luc`).
  - **Không đưa toàn văn** Luật 24/2018 và NĐ 13/2023 (phần "nếu kịp" của góp ý). Nhóm quyết định ngày 05/10/2026 vì hai văn bản đã hết hiệu lực. Lớp lịch sử chỉ giữ metadata.
- **Nguồn văn bản.**
  - Chạy `check_pdf.py` cho 12 PDF → `docs/check_pdf.json`. TT47 có lớp chữ một phần (28/47 trang): `co_lop_chu` đổi `khong` → `mot_phan`.
  - `documents.json` thêm trường `kiem_tra_pdf` và `doi_chieu_pdf` (kết quả Chương 6, biên bản).
  - Sửa ghi chú lỗi thời "chưa đối chiếu OCR", "cần chạy check_pdf.py" (L91).
- **TT47.** Giữ `tuy_chon`.
  - Quan hệ "hướng dẫn L116" có căn cứ: khoản 5 Điều 27 Luật 116.
  - Luật 91 ghi là căn cứ ban hành. Trường mới `can_cu` trong `documents.json` sinh tự động từ dòng "Căn cứ …"; đồ thị có cạnh CAN_CU.
- **Phiếu kiểm tra thủ công `review_sheet.csv`.**
  - Thêm trường hợp khó theo hướng dẫn bước 1.2 mục 10.2: 9 Điều (7 Điều giải thích từ ngữ, 2 Điều có trích dẫn sửa đổi), 5 Điều trong số đó đã nằm trong mẫu ngẫu nhiên. Phiếu tăng từ 113 lên 117 Điều.
  - Thêm cột `ly_do_chon`, `trang_pdf`, `doi_chieu_tu_dong`.
  - `parse_legal.py sample` **không xoá** kết quả đã điền khi chạy lại. Trước đây chạy `chay_corpus.sh` là ghi đè phiếu.
- **`corpus_stats.md`.** Có thêm cột Lớp, cột Mục, và mục "Đoạn dài so với giới hạn PhoBERT".
  - Mục này tách độ dài thành nội dung và tiền tố ngữ cảnh. Ở 5/8 đơn vị > 320 từ (đều thuộc NĐ 327 Điều 7), tiền tố dài hơn chính nội dung.
  - Không sửa corpus; xử lý ở Chương 15.
- **Kiểm tra.**
  - `kiem_tra_ban_giao.py` thêm mục 6 (định dạng một file) và mục 7 (metadata, quan hệ hai chiều, lớp lịch sử).
  - Thêm cổng `kiem_tra_truoc_tag.py` theo danh sách phát hành của tài liệu, và `gan_tag_corpus.sh` chỉ gắn tag khi cổng ĐẠT.
  - Bảng kiểm kê đợt 3: `csv_to_inventory.py` (4 dòng mới; 4 lần sửa ở 3 ô; lý do ghi `[2026-10-05]`).
- **Test:** 72 pass, 1 bỏ qua (thêm `tests/test_gop_y_corpus.py`, 7 test).

## rc6 (2026-10-03) – làm thử phương pháp theo góp ý của GVHD (corpus không đổi: corpus-v1.0-rc5)

- **Báo cáo mới: `BAO_CAO_PHUONG_PHAP.md`** trả lời 8 ý góp ý: token, LLM dự kiến, baseline, 2 baseline × 2 mô hình, bài toán, đầu ra, phương pháp đề xuất, chứng minh chống ảo giác. Kèm hình `docs/hinh/kien_truc.png` (nguồn `.dot`).
- **Đưa mã của tài liệu hướng dẫn vào repo (Ch.10–21).** Mã tham chiếu gồm `passages`, `retrievers`, `evaluate_retrieval`, `extract_refs`, `build_graph`, `graph_api`, `graph_retrieval`, `query_preprocess`, `ner_rules`, `answer_gen`, `citation_check`, `pipeline`, `eval_e2e`, `run_baselines`, `build_index`, `validate_qa`, `human_eval` và test kèm theo. Các thay đổi:
  - `extract_refs.py`:
    - Nhận tên ngắn của Luật.
    - Một danh sách tham chiếu dùng chung phạm vi ("khoản 5 Điều 9, khoản 6 Điều 10 và Điều 12 của Luật An ninh mạng").
    - Không nhầm "Luật An ninh mạng năm 2018" sang luật 2025.
    - Cửa sổ nhận "quy định chi tiết" mở rộng ra cả mệnh đề.
    - Cạnh nối giữa hai văn bản tăng từ 1 lên **86**.
    - Đồ thị: 4.559 nút, 887 cạnh tham chiếu, 0 lỗi kiểm tra.
  - `query_preprocess.py`: nhận đủ 12 văn bản và 3 văn bản cũ; nhận loại câu hỏi "mấy tháng / tối thiểu / tối đa".
  - `citation_check.py`:
    - Thêm **E5** (đảo phủ định), **E6** (nội dung không có trong căn cứ), **E7** (chủ thể/cơ quan không có trong căn cứ), **W3** (bỏ ngoại lệ).
    - Đối chiếu với căn cứ đầy đủ (tên Điều, câu dẫn cha, cấp con).
    - Quy đổi số tiền.
    - E2 chấp nhận trích cấp cha.
    - E3 theo ngày áp dụng.
    - Bịt lỗ hổng W1 ở câu mở đầu "Theo các quy định…".
  - `pipeline.py`:
    - Đầu ra theo đặc tả (`trang_thai`, `citations` có vị trí/văn bản/hiệu lực, `first`, `usage`).
    - **Lọc hiệu lực theo ngày áp dụng** (trước chỉ theo trạng thái cố định). Không còn passage có hiệu lực thì từ chối, không gọi LLM.
    - Mô hình mặc định `gemini:gemini-2.5-flash`.
  - `answer_gen.py`:
    - Thêm prompt baseline B0.
    - Gọi LLM qua `llm_backends.py`.
    - Bộ trích nguyên văn gắn mã cho từng câu.
  - `llm_backends.py` (mới):
    - Một giao diện cho Anthropic, Gemini, OpenAI, vLLM, Ollama.
    - Ghi số token do nhà cung cấp báo.
    - Tự lùi về temperature mặc định với mô hình không cho đặt.
- **Thử nghiệm (`thu_nghiem/`, `chay_thu_nghiem.sh`):**
  - baseline truy hồi và GraphRAG;
  - đếm token bằng 5 bộ tách từ (`thu_nghiem/token/`, Node);
  - đếm token Claude bằng API;
  - chạy B0/B1/P−đồ thị/P trên LLM thật và lập bảng;
  - 3 thí nghiệm chống ảo giác;
  - baseline vector và notebook cho Colab.
  - Mọi kết quả trong `thu_nghiem/ket_qua/` tất định: chạy lại ra đúng cùng số.
- **Bộ câu hỏi thử `data/qa/qa_thu.jsonl`** (49 câu: 20 câu mẫu + 29 câu Claude soạn). Bộ này chưa duyệt, chỉ để chạy thử đường ống, **không dùng làm test**. `validate_qa.py` báo `[LOI]` vì câu do LLM gợi ý vượt 30%; lỗi này là chủ ý.
- **Test:** 65 pass, 1 bỏ qua (thêm `test_extract_refs_lien_vb.py`, `test_kiem_tra_ao_giac.py`, `test_chay_llm.py`, `test_llm_backends.py`). Hai dòng của `test_part5.py` được nới vì E6 mới làm câu kiểm tra cũ có thêm lỗi.
- **Chưa chạy được trong môi trường làm thử:** gọi LLM thật (chưa có khoá), mô hình HuggingFace (mạng chặn). Đã có script và notebook để nhóm chạy.

## corpus-v1.0-rc5 (2026-09-30) – đối chiếu với PDF bản gốc (Chương 6)

- **Bản tham chiếu:** 12 PDF bản quét văn bản gốc, nhóm gửi ngày 30/09/2026.
  - Lưu ở `data/raw/<doc_id>.pdf`; nguồn và mã băm ghi trong `docs/nguon_pdf.json` và `SOURCES.md`.
  - Tổng 522 trang, không có lớp chữ (TT47 có một phần), độ phân giải quét 110–300 dpi.
  - PDF không nằm trong gói zip. Dùng `src/nap_pdf.py` để đưa vào và kiểm mã băm.
- **OCR:** mỗi PDF OCR 2 lần bằng Tesseract `vie`, 300 dpi (lần 1 mô hình fast; lần 2 best_int kèm `--denoise`).
- **Căn và kết luận:** căn thân văn bản theo từ, được 5.580 chỗ lệch; mọi chỗ đều có kết luận.
  - 2.218 chỗ: OCR lần 2 đọc đúng bản text → `ocr_sai`.
  - 1.876 chỗ: đọc lại riêng vùng chữ (3 động cơ, 3 biến thể ảnh) → `ocr_sai`.
  - 1.394 chỗ: soát bằng mắt trên ảnh cắt. Kết quả gồm 1.317 `ocr_sai`, 73 `trinh_bay` và 4 `text_sai`.
  - 92 chỗ tự động `trinh_bay`: số trang, chỉ khác chữ hoa/thường.
  - Công cụ mới: `doi_chieu_pdf.py`, `soat_anh.py`, `ghi_ket_luan.py`, `bien_ban_doi_chieu.py`, `chay_doi_chieu.sh`.
  - Test: `tests/test_doi_chieu.py` (4 test), tổng 25 test pass.
- **4 lỗi bản text, sửa qua `data/corrections/`:**
  - L116 khoản 4 Điều 15 và khoản 1 Điều 36: "c)" → "e)". Hai dòng này đã có từ trước, nay được xác nhận trên PDF.
  - L116 khoản 3 Điều 43: "Luật số 90/2017/QH14" → "09/2017/QH14". Mới phát hiện.
  - ND343 tên Mục 3 Chương II: "BAO ĐẢM" → "BẢO ĐẢM". Mới phát hiện.
- **Lỗi đánh máy của chính bản gốc:** ND331 trang 12 in "xây dựollollng". Corpus giữ "xây dựng" theo bản text; cần báo GVHD.
- **Kiểm tra lại mù:** một phiên riêng xem ảnh 54 chỗ (50 `ocr_sai` ngẫu nhiên và 4 `text_sai`) mà không biết phương án nào là bản text. Kết quả trùng 54/54.
- **Corpus:** vẫn 4.487 đơn vị, 0 lỗi, nguyên văn 4.540/4.540. Chỉ đổi nội dung `L116_2025.D43.K3` và tên `ND343_2026.CII.M3`, cùng ngữ cảnh và đường dẫn của các đơn vị con.
- **Biên bản:** `docs/ch06/doi_chieu_<doc_id>.md` và `docs/ch06/TONG_HOP.md`. Mục "Người kiểm tra lại (nhóm)" để trống cho nhóm ký.

## corpus-v1.0-rc4 (2026-09-30) – dựng từ bộ file .docx chính thức của nhóm

- **Nguồn:** `data/raw/` thay bằng bộ 12 file .docx nhóm gửi ngày 30/09/2026 (`Data_docx`, là bản nhóm lưu trên Drive). Mỗi file được ghép với bảng kiểm kê theo số hiệu và mã văn bản thuvienphapluat trong tên file, khớp 12/12.
- **So với bộ file dùng ở rc3** (mã băm cũ ghi trong `data/raw/SOURCES.md`):
  - L91, L116, ND330: giống từng byte.
  - ND332, ND329, ND343, ND327, TT47: nội dung giống hệt, chỉ khác mã băm do file được lưu lại.
  - ND356, ND331, ND333, ND341: phần thân giống hệt. Nhóm đã xoá phụ lục mẫu biểu khỏi file (ND341 chỉ xoá PL III, còn giữ PL I và II là danh mục).
- **Kết quả:** `units.jsonl` giống từng byte bản rc3 (4.487 đơn vị, 0 lỗi, nguyên văn 4.540/4.540, 21 test pass). Chỉ thay đổi:
  - `sha256` trong bảng kiểm kê và `documents.json` của 9 văn bản;
  - `closing` của ND356, ND331, ND333 không còn các dòng phụ lục;
  - `phu_luc/` không còn 4 phụ lục mẫu biểu mà nhóm đã xoá.
- **`ghi_sources.py`** ghi nguồn theo bộ file mới, kèm kết quả so với bộ file cũ.

## corpus-v1.0-rc3 (2026-09-30) – dựng từ bảng kiểm kê nhóm đã xác nhận

- **Nguồn:** bảng kiểm kê nhóm xác nhận ngày 30/09/2026, lưu nguyên văn ở `docs/inventory_nhom_xac_nhan_2026-09-30.csv`. Bảng này trùng từng ô với `docs/inventory_hoan_chinh.csv` của bản rc2.
- **Bảng kiểm kê:** dọn 3 ghi chú lỗi thời, đều ở cột `ghi_chu`. Tổng số ô đã sửa từ bảng gốc của nhóm là 83, chi tiết ở `docs/sua_kiem_ke.md`.
  - ND341, ND343: bỏ câu "doc_id đề xuất … chờ đối chiếu Chương 4". ND341 ghi thêm loại của các phụ lục.
  - ND327: bỏ câu "tên có thể bị cắt", vì tên đã được lấy nguyên văn.
- **Dựng lại từ đầu:** xoá `data/corpus` và `data/interim` rồi chạy `chay_corpus.sh`.
  - `units.jsonl` giống từng byte bản rc2: 4.487 đơn vị, 0 lỗi.
  - `documents.json` và cây chỉ khác ở 3 ghi chú nói trên.
  - Dựng lại lần hai cho cùng mã băm.
- **Thêm `src/kiem_tra_ban_giao.py`**, test viết trước ở `tests/test_kiem_tra_ban_giao.py`, gồm 5 test. Script kiểm tra độc lập với bộ tách: tự đọc .docx bằng zipfile + XML và kiểm
  - thứ bậc 7 cấp;
  - số liên tục, không nhảy (Điều 1..N trên cả văn bản; Điểm a, b, c, d, đ, e…);
  - số Điều bằng `expected_articles`;
  - cây = phẳng;
  - nguyên văn: **4.540/4.540** trường tên và nội dung có trong file gốc.
  
  Kết quả ghi ở `data/corpus/kiem_tra_ban_giao.md`. Tổng cộng **21 test pass**.
- **Kiểm tra bằng một phiên riêng**, không dùng mã của dự án: kết quả giống hệt. Phiên này cũng xác nhận
  - 44 đơn vị gồm nhiều đoạn được nối đúng chỗ;
  - ngoài phần thân chỉ còn câu kết "Luật này được Quốc hội … thông qua" của Luật 91 và Luật 116, nằm ngoài Điều nên cố ý để ngoài corpus.
- **Báo cáo trình GVHD:** `BAO_CAO_CORPUS.md`.

## parse_legal.py v2.2 (2026-09-30) – bổ sung cấp Phần và Tiểu mục

- **Căn cứ:** Luật Ban hành VBQPPL 64/2025/QH15 cho phép văn bản bố cục theo 7 cấp: Phần → Chương → Mục → Tiểu mục → Điều → Khoản → Điểm. Bản v2 chỉ nhận 5 cấp.
- **Rà 12 văn bản hiện có:** không văn bản nào dùng Phần hay Tiểu mục trong phần thân. Dòng "Phần 1. Thông tin chung…" chỉ có trong mẫu biểu ở phụ lục, vốn không vào corpus. **Corpus không đổi**: `units.jsonl` giống từng byte.
- **Thêm vào parser:**
  - **Phần:** nhận "PHẦN THỨ NHẤT" / "Phần thứ hai" / "PHẦN I", mã `<doc>.PH<n>`, Chương nằm trong Phần.
  - **Tiểu mục:** nhận "Tiểu mục 1. …", mã `<Mục>.TM<n>`, Điều nằm trong Tiểu mục.
  - **Chống tiêu đề giả:** câu thường như "Phần thứ hai của Bộ luật này…" hay "Tiểu mục 1 Mục 1…" không bị nhận là tiêu đề.
- **Cây** có thêm khoá `phan` và `tieu_muc`; `so_don_vi` đếm đủ 7 cấp.
- **Kiểm tra:**
  - 4 test mới (`tests/test_phan_tieu_muc.py`), tổng 16 test pass.
  - Chạy thử trên Bộ luật Hình sự 100/2015 (3 Phần, 26 Chương, 426 Điều) và Luật XLVPHC 15/2012 (6 Phần, 142 Điều), lấy từ kho cũ và không đưa vào corpus: nhận đúng Phần, Điều liên tục.
  - Tiểu mục chỉ được kiểm bằng đoạn mẫu, vì kho chưa có văn bản thật nào dùng cấp này.

## corpus-v1.0-rc2 (2026-09-30) – rà soát bảng kiểm kê

- Đối chiếu từng ô của bảng kiểm kê với văn bản gốc. Số hiệu, ngày ban hành, ngày hiệu lực, cơ quan, loại văn bản: **12/12 khớp**.
- Sửa 50 ô, chi tiết ở `docs/sua_kiem_ke.md` và sheet `Ra_soat` trong `inventory.xlsx`. Các ô đã sửa tô cam, có ghi chú lý do.
  - **Tên văn bản** ND327 (bị cắt và sai chữ) và ND343 (viết lại ý) → lấy nguyên văn tên ở đầu văn bản.
  - **`expected_articles`** điền cho 11 văn bản, số Điều đếm trên bản text. Bước kiểm tra tự động giờ kiểm cả số Điều của mọi văn bản: vẫn 0 lỗi.
  - **3 quan hệ thay thế** chuyển sang đúng cột `thay_the`.
  - **Mã văn bản** `TT47_2026_BCA` → `TT47_2026`, theo quy ước `<Loại><Số>_<Năm>`. File gốc đổi tên theo.
  - **Ghi chú cũ sai hoặc lỗi thời** đã cập nhật: L116 "58 Điều", ND332/ND329 "ngày để trống".
  - **`file_raw`, `sha256`** điền từ data/raw.
- Bảng hoàn chỉnh dạng CSV (cùng cột với bảng của nhóm): `docs/inventory_hoan_chinh.csv`.
- Việc nhóm phải tự làm: sheet `Nhom_can_lam` / cuối `docs/sua_kiem_ke.md`.
- Nội dung corpus không đổi (4.487 đơn vị); chỉ đổi mã TT47 và thông tin văn bản.

## corpus-v1.0-rc1 (2026-09-30) – bản ứng viên, CHƯA gắn tag corpus-v1.0

Chưa đủ điều kiện phát hành v1.0 theo Chương 7 mục 7.12. Còn thiếu:
- đối chiếu với PDF chính thức (Chương 6);
- kiểm tra thủ công chéo `review_sheet.csv`;
- xác nhận hiệu lực nguồn thứ hai.

### Văn bản (12, theo bảng kiểm kê của nhóm)
- **Lớp chính:** L91_2025, L116_2025, ND356_2025, ND330_2026, ND333_2026, ND331_2026.
- **Tuỳ chọn:** ND332_2026, ND329_2026, ND341_2026, ND343_2026, ND327_2026, TT47_2026.
- **Lớp lịch sử:** chưa có (L24_2018, L86_2015, ND13_2023, ND142_2016 mới chỉ được nhắc tới trong quan hệ thay thế).

### Số liệu
- 4.487 đơn vị. Kiểm tra tự động: **0 lỗi**. 12 test pass.
- Chéo 1: so với corpus cũ (do một bộ tách khác làm độc lập), 11/12 văn bản trùng hoàn toàn mã và nội dung. ND330 khác đúng 6 đơn vị, chính là lỗi đã sửa ở dưới.
- Chéo 2: Luật 91 trùng từng trường với kết quả mẫu của Chương 7. Kết quả mẫu đó lấy từ một nguồn đăng lại khác.
- Chạy lại từ đầu bằng `chay_corpus.sh` cho kết quả giống hệt (cùng mã băm).

### parse_legal.py v2 → v2.1 (mỗi thay đổi có test viết trước)
1. **Đọc .docx theo đúng thứ tự bảng** (`tests/test_docx_thu_tu.py`).
   - Nguyên nhân: bản .docx của thuvienphapluat.vn đặt quốc hiệu và khối chữ ký ("Nơi nhận | TM. CHÍNH PHỦ") trong bảng, còn v2 dồn mọi bảng xuống cuối file.
   - Hậu quả khi chưa sửa: parser không thấy điểm dừng, đọc lẫn phụ lục mẫu biểu có "Điều 1." giả, và chèn dòng quốc hiệu vào Điều cuối.
   - Trước khi sửa có 281 lỗi; sau khi sửa còn 6.
2. **Chống tiêu đề Chương/Mục giả** (`test_cau_bat_dau_bang_chu_Muc_khong_phai_tieu_de`).
   - Nguyên nhân: câu thường bắt đầu bằng "Mục 6 Chương II Nghị định này quy định…" (ND330, khoản 1 Điều 7) bị nhận là tiêu đề Mục.
   - Hậu quả khi chưa sửa: mất khoản 2–4 của Điều 7, sinh ra Mục giả `ND330_2026.CI.M6`.
   - Kiểm tra liên tục KHÔNG bắt được lỗi này. Corpus cũ cũng bị.
   - Cách sửa: tiêu đề chỉ được nhận khi rỗng hoặc viết hoa toàn bộ.
3. **validate thêm hai phép kiểm tra:**
   - độ phủ: mọi dòng của thân văn bản phải nằm nguyên văn trong corpus;
   - tên Chương/Mục phải viết hoa. Phép này bắt được lỗi 2 nếu parser cũ quay lại.

### Sửa lỗi bản text (`data/corrections/L116_2025.csv`, chưa đối chiếu PDF)
- Khoản 4 Điều 15 và khoản 1 Điều 36 Luật 116: thứ tự điểm là d, đ, **c**, g, nên sửa "c)" thành "e)".
- Người soát ghi `chua_xac_nhan`. Nhóm cần kiểm tra lại trên PDF ký số.

### Bảng kiểm kê
- Chuyển từ `docs/inventory_goc_nhom.csv` sang `inventory.xlsx`. Sửa 6 ô, chi tiết ở `docs/sua_kiem_ke.md`.
- Ba quan hệ thay thế bị điền nhầm vào cột `bi_thay_the_boi`, đã chuyển sang `thay_the`:
  - L116 thay thế L86_2015 và L24_2018;
  - ND356 thay thế ND13_2023;
  - ND343 thay thế ND142_2016.
- Ô trống giữ trống.

### Phụ lục (không đưa vào corpus, lưu ở `data/corpus/phu_luc/`)
- **Mẫu biểu** (bỏ khỏi corpus): ND331, ND332 PL I, ND333, ND341 PL III, ND356.
- **Danh mục có tính quy phạm, cần BÁO GVHD:** ND332 PL II (danh mục sản phẩm ANM xuất/nhập khẩu theo giấy phép), ND341 PL I và PL II (danh mục sản phẩm, dịch vụ mật mã dân sự).
- **Quy chuẩn kỹ thuật, cần BÁO GVHD:** QCVN 12:2026/BCA kèm TT47. Quy chuẩn đánh số 1.1, 2.1…, không chia theo Điều, nên TT47 trong corpus chỉ còn 3 Điều của Thông tư.

### Ghi chú cho bảng kiểm kê
- **Luật 116/2025 có 45 Điều** (Điều 44 Hiệu lực thi hành, Điều 45 Điều khoản chuyển tiếp). Ghi chú "58 Điều theo bài tổng hợp" trong bảng là sai.
- **NĐ 356/2025 có 42 Điều**, khớp với ghi chú.
- **Điều 1 TT47** không có tên riêng: cả câu "Ban hành kèm theo Thông tư này Quy chuẩn…" được lấy làm tên Điều. Đây là cách trình bày của bản gốc.
