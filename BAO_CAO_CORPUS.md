# Báo cáo xây dựng corpus pháp luật – bản corpus-v1.0-rc6

**Đề tài:** GraphRAG-Enhanced Fine-tuned PhoBERT for Legal QA
**Nội dung báo cáo:** corpus văn bản pháp luật về bảo vệ dữ liệu cá nhân và an ninh mạng
**Ngày dựng:** 30/09/2026; sửa theo góp ý rà soát ngày 05/10/2026 (rc6)
**Nguồn dữ liệu:**
- Bảng kiểm kê nhóm đã xác nhận: `docs/inventory_nhom_xac_nhan_2026-09-30.csv`.
- Bộ 12 file .docx nhóm gửi ngày 30/09/2026 (`Data_docx`), lưu trong `data/raw/`.
- 12 file PDF bản quét văn bản gốc nhóm gửi cùng ngày, dùng để đối chiếu (Chương 6).

> **Thay đổi ở rc6 (theo góp ý rà soát và yêu cầu của thầy).** Bảng phản hồi từng góp ý: [`docs/phan_hoi_gop_y_corpus.md`](docs/phan_hoi_gop_y_corpus.md).
> - Corpus chính thức là **một** file `units.jsonl` cho toàn bộ corpus, kèm `documents.json`. Bỏ các file tách theo văn bản.
> - Thêm 4 văn bản lớp lịch sử (chỉ metadata), để quan hệ thay thế khai báo hai chiều.
> - Cập nhật trạng thái nguồn và đối chiếu PDF trong `documents.json`. Chốt quan hệ của TT47.
> - Phiếu kiểm tra thủ công có thêm trường hợp khó và số trang PDF.
> - Thêm cổng kiểm tra trước khi gắn tag.
>
> Nội dung `units.jsonl` **không đổi** so với rc5 (cùng mã băm SHA-256).

---

## 1. Tóm tắt

| Chỉ số | Giá trị |
|---|---|
| Số văn bản có toàn văn | **12**: 2 Luật, 9 Nghị định, 1 Thông tư |
| Văn bản lớp lịch sử (chỉ metadata) | **4**: L24_2018, L86_2015, ND13_2023, ND142_2016 (đã hết hiệu lực, bị L116, ND356, ND343 thay thế) |
| Định dạng (theo GVHD) | **Một** file `data/corpus/units.jsonl` cho toàn bộ corpus + **một** file `data/corpus/documents.json` (16 mục) |
| Tổng số đơn vị | **4.487**: 57 Chương, 16 Mục, 411 Điều, 1.680 Khoản, 2.323 Điểm |
| Cấu trúc | Lồng nhau theo thứ bậc 7 cấp của Luật 64/2025/QH15 (Phần → Chương → Mục → Tiểu mục → Điều → Khoản → Điểm), ghi trong `units.jsonl` qua `parent_id`, `path`, `order` |
| Kiểm tra tự động của bộ tách (`parse_legal.py validate`) | **0 lỗi** |
| Kiểm tra thứ bậc và thứ tự | **0 lỗi** |
| Kiểm tra độc lập khi bàn giao | **0 lỗi**. Nguyên văn trong file gốc: **4.540/4.540** trường tên và nội dung; định dạng một file và metadata hai chiều: đạt |
| Đối chiếu với bản gốc (PDF, Chương 6) | **5.580/5.580** chỗ lệch giữa bản text và OCR đã có kết luận. Phát hiện **4 lỗi của bản text**, đã sửa |
| Kiểm thử đơn vị | **72** test pass (1 bỏ qua), gồm cả test của phần thử nghiệm |
| Tái lập | Chạy lại từ đầu bằng một lệnh, lần nào cũng ra đúng cùng mã băm SHA-256 |

Bản này là bản ứng viên (**rc6**), chưa gắn tag `corpus-v1.0`. Việc đối chiếu với PDF (Chương 6) đã xong cho cả 12 văn bản.

Cổng kiểm tra `python src/kiem_tra_truoc_tag.py corpus-v1.0` hiện đạt 4/8 hạng mục; cả 4 hạng mục tự động đều đạt. Các việc còn lại cần người làm (xem mục 9):
- kiểm tra thủ công chéo `review_sheet.csv`;
- xác nhận hiệu lực ở nguồn thứ 2;
- thành viên nhóm ký biên bản Chương 6;
- ghi CHANGELOG khi phát hành.

---

## 2. Phạm vi văn bản

| Mã | Văn bản | Loại | Ban hành | Hiệu lực | Lớp | Quan hệ |
|---|---|---|---|---|---|---|
| L91_2025 | Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15 | Luật | 26/06/2025 | 01/01/2026 | chính | được hướng dẫn bởi ND356, ND330 |
| L116_2025 | Luật An ninh mạng 116/2025/QH15 | Luật | 10/12/2025 | 01/07/2026 | chính | thay thế L86_2015, L24_2018 |
| ND356_2025 | Nghị định 356/2025/NĐ-CP (hướng dẫn Luật BVDLCN) | Nghị định | 31/12/2025 | 01/01/2026 | chính | hướng dẫn L91; thay thế ND13_2023 |
| ND330_2026 | Nghị định 330/2026/NĐ-CP (xử phạt VPHC về ANM và BVDLCN) | Nghị định | 19/08/2026 | 19/08/2026 | chính | hướng dẫn L91, L116 |
| ND333_2026 | Nghị định 333/2026/NĐ-CP (hướng dẫn Luật ANM) | Nghị định | 19/08/2026 | 19/08/2026 | chính | hướng dẫn L116 |
| ND331_2026 | Nghị định 331/2026/NĐ-CP (bảo vệ ANM đối với hệ thống thông tin) | Nghị định | 19/08/2026 | 19/08/2026 | chính | hướng dẫn L116 |
| ND332_2026 | Nghị định 332/2026/NĐ-CP (kinh doanh sản phẩm, dịch vụ ANM) | Nghị định | 19/08/2026 | 19/08/2026 | tuỳ chọn | hướng dẫn L116 |
| ND329_2026 | Nghị định 329/2026/NĐ-CP (lực lượng bảo vệ ANM) | Nghị định | 19/08/2026 | 19/08/2026 | tuỳ chọn | hướng dẫn L116 |
| ND341_2026 | Nghị định 341/2026/NĐ-CP (mật mã dân sự) | Nghị định | 01/09/2026 | 01/09/2026 | tuỳ chọn | hướng dẫn L116 |
| ND343_2026 | Nghị định 343/2026/NĐ-CP (phạm vi Bộ Quốc phòng; xung đột thông tin) | Nghị định | 03/09/2026 | 03/09/2026 | tuỳ chọn | hướng dẫn L116; thay thế ND142_2016 |
| ND327_2026 | Nghị định 327/2026/NĐ-CP (phòng ngừa, xử lý thông tin vi phạm) | Nghị định | 19/08/2026 | 19/08/2026 | tuỳ chọn | hướng dẫn L116 |
| TT47_2026 | Thông tư 47/2026/TT-BCA (ban hành QCVN 12:2026/BCA) | Thông tư | 12/05/2026 | 01/07/2026 | tuỳ chọn | hướng dẫn L116 (thực hiện khoản 5 Điều 27 Luật 116); căn cứ ban hành: L91, L116 |

Cả 12 văn bản đều **còn hiệu lực**. Số hiệu, ngày ban hành, ngày hiệu lực, cơ quan ban hành và loại văn bản trong bảng kiểm kê đã được đối chiếu với nội dung văn bản: **khớp 12/12**.

### Lớp lịch sử (chỉ metadata, không có toàn văn)

| Mã | Văn bản | Ban hành | Hiệu lực | Hết hiệu lực | Bị thay thế bởi | Căn cứ hết hiệu lực |
|---|---|---|---|---|---|---|
| L24_2018 | Luật An ninh mạng 24/2018/QH14 | 12/06/2018 | 01/01/2019 | 01/07/2026 | L116_2025 | khoản 2 Điều 44 Luật 116 |
| L86_2015 | Luật An toàn thông tin mạng 86/2015/QH13 | 19/11/2015 | 01/07/2016 | 01/07/2026 | L116_2025 | khoản 2 Điều 44 Luật 116 |
| ND13_2023 | Nghị định 13/2023/NĐ-CP về bảo vệ dữ liệu cá nhân | 17/04/2023 | 01/07/2023 | 01/01/2026 | ND356_2025 | khoản 2 Điều 42 NĐ 356 |
| ND142_2016 | Nghị định 142/2016/NĐ-CP về ngăn chặn xung đột thông tin trên mạng | 14/10/2016 | 01/12/2016 | 03/09/2026 | ND343_2026 | khoản 1 Điều 49 NĐ 343 |

- **Vì sao thêm:** trước đây cột `replaces` của 3 văn bản trong corpus trỏ tới 4 văn bản này nhưng chúng không có trong `documents.json`. Quan hệ vì thế chỉ có một chiều, cạnh THAY_THE bị bỏ khi dựng đồ thị, và RQ4 không đo được.
- **Kết quả:** quan hệ nay hai chiều; đồ thị có 4 cạnh THAY_THE. Khi câu hỏi nhắc tới các văn bản này, hệ hỏi đáp thêm câu lưu ý ngày hết hiệu lực và văn bản thay thế.
- **Nguồn ngày tháng:** ngày hết hiệu lực lấy từ điều khoản hiệu lực của văn bản thay thế trong corpus. Ngày ban hành và ngày hiệu lực đối chiếu trên trang tra cứu (thuvienphapluat.vn, caselaw.vn, luatvietnam.vn; tra 05/10/2026).
  - NĐ 343 viết "Nghị định số 142/2016/NĐ-CP ngày 01 tháng 12 năm 2016", nhưng đó là ngày hiệu lực; các trang tra cứu ghi ngày ban hành là 14/10/2016. Nhóm cần kiểm tra lại trên vbpl.vn.
- **Không đưa toàn văn.** Nhóm quyết định ngày 05/10/2026 không đưa toàn văn Luật 24/2018 và NĐ 13/2023 vào corpus vì đã hết hiệu lực. Metadata đủ cho quan hệ thay thế hai chiều và cho bộ lọc hiệu lực. RQ4 đo bằng câu hỏi bẫy nhắc văn bản cũ: hệ thống phải nêu đúng văn bản đã hết hiệu lực và văn bản thay thế, rồi trả lời theo văn bản đang có hiệu lực.

### Nguồn nội dung

- **Nội dung lấy từ file, không từ link.** Toàn bộ nội dung corpus được đọc trực tiếp từ 12 file .docx của nhóm. Đây là bản text của thuvienphapluat.vn, là **bản làm việc** theo Chương 5.
  - Không có nội dung nào được tải từ các đường link trong bảng kiểm kê.
  - Link chỉ được ghi lại làm nguồn tham chiếu trong `documents.json` và `data/raw/SOURCES.md`.
- **Ghép file với văn bản.** Mỗi file được ghép với dòng tương ứng trong bảng kiểm kê theo số hiệu và mã văn bản thuvienphapluat trong tên file. Ví dụ, `91_2025_QH15_625628.docx` có mã 625628, trùng mã ở cuối URL bản text của L91_2025. Kết quả khớp 12/12, và tên file cũng trùng với tên file Drive ghi trong bảng.
- **So với bộ file trước.** Bộ file nhóm gửi ngày 30/09 cho **phần thân văn bản giống hệt** bộ file đã dùng trước đó ở cả 12 văn bản.
  - Ở 4 văn bản (ND356, ND331, ND333, ND341), nhóm đã xoá phụ lục mẫu biểu khỏi file. Phần này vốn không vào corpus.
  - Chi tiết từng file và mã băm nằm trong `data/raw/SOURCES.md`.
- **Bản tham chiếu.** 12 file PDF là bản quét văn bản gốc, có chữ ký và dấu, do nhóm tải từ thuvienphapluat.vn. Bản text đã được đối chiếu từng chữ với các PDF này (xem mục 6). Đây chưa phải PDF ký số trên Cổng TTĐT Chính phủ.
- **Kiểm tra lớp chữ PDF** (`check_pdf.py`, kết quả `docs/check_pdf.json`): 11 PDF là ảnh quét, không có lớp chữ. TT47 có lớp chữ một phần (28/47 trang), nên bảng kiểm kê sửa `co_lop_chu` thành `mot_phan`. Kết quả này và kết quả đối chiếu (Chương 6) được ghi vào `documents.json`, ở trường `kiem_tra_pdf` và `doi_chieu_pdf`.

---

## 3. Cấu trúc corpus

### 3.1. Định dạng chính thức: MỘT `units.jsonl` + `documents.json`

Theo yêu cầu của thầy, corpus chính thức gồm **hai file**:

| File | Nội dung | Dùng cho |
|---|---|---|
| `data/corpus/units.jsonl` | **Một** file cho cả 12 văn bản; mỗi dòng một đơn vị (Chương, Mục, Điều, Khoản, Điểm): 4.487 dòng | Truy hồi, sinh QA, fine-tune PhoBERT, dựng đồ thị |
| `data/corpus/documents.json` | **Một** file, mỗi văn bản một mục (12 văn bản + 4 văn bản lịch sử chỉ có metadata) | Hiệu lực, quan hệ thay thế / hướng dẫn / căn cứ, nguồn, mã băm, kết quả đối chiếu PDF |

- Đặc tả từng trường: [`data/corpus/README.md`](data/corpus/README.md).
- Không còn file tách theo từng văn bản; `kiem_tra_ban_giao.py` kiểm điều này ở mục 6.
- Thứ bậc lồng nhau nằm ngay trong `units.jsonl`, qua `parent_id` (đơn vị cha), `path` (chuỗi cấp cha) và `order` (thứ tự).

Một dòng thật của `units.jsonl` (Điểm a khoản 2 Điều 9 Luật 91):

```json
{"id": "L91_2025.D9.K2.Pa", "doc_id": "L91_2025", "level": "diem", "number": "a", "parent_id": "L91_2025.D9.K2", "order": 83,
 "heading": "", "lead": "", "text": "Loại dữ liệu cá nhân được xử lý, mục đích xử lý dữ liệu cá nhân;", "status": "con_hieu_luc",
 "path": ["Chương II. BẢO VỆ DỮ LIỆU CÁ NHÂN", "Mục 1. BẢO VỆ DỮ LIỆU CÁ NHÂN TRONG QUÁ TRÌNH XỬ LÝ DỮ LIỆU CÁ NHÂN", "Điều 9. Sự đồng ý của chủ thể dữ liệu cá nhân", "Khoản 2"],
 "text_with_context": "Luật BVDLCN 2025 > Điều 9. Sự đồng ý của chủ thể dữ liệu cá nhân > Khoản 2: Sự đồng ý … biết rõ các thông tin sau đây: > Điểm a: Loại dữ liệu cá nhân được xử lý, mục đích xử lý dữ liệu cá nhân;"}
```

**Bản xem dạng cây** (không phải corpus chính thức, không chương nào đọc làm đầu vào): `data/xem_cay/corpus_cay.json` (một file) và `data/xem_cay/corpus_cay.txt` (đọc bằng Notepad, thụt lề theo cấp). Bản này sinh từ `units.jsonl` và được dựng ngược lại để đối chiếu từng trường: **lệch 0/4.487**.

### 3.2. Thứ bậc 7 cấp

Mỗi cấp nằm **bên trong** cấp cha. Trong `units.jsonl`, quan hệ này ghi bằng `parent_id` và `path`. Trong bản xem dạng cây, khoá chứa danh sách con mang đúng tên cấp:

```
văn bản
└── phan            (Phần: chỉ có khi văn bản chia Phần)
    └── chuong      (Chương)
        └── muc     (Mục)
            └── tieu_muc  (Tiểu mục)
                └── dieu      (Điều)
                    └── khoan (Khoản)
                        └── diem (Điểm)
```

- Văn bản không có cấp nào thì bỏ qua cấp đó. Chương không có Mục thì chứa thẳng `dieu`. TT47 không có Chương nên bắt đầu bằng `dieu`.
- Cấu trúc thực tế của 12 văn bản:
  - **L91_2025, ND330_2026, ND343_2026:** Chương > Mục > Điều > Khoản > Điểm.
  - **8 Nghị định và Luật còn lại:** Chương > Điều > Khoản > Điểm.
  - **TT47_2026:** Điều > Khoản.
- Không văn bản nào dùng Phần hay Tiểu mục. Bộ tách vẫn nhận đủ hai cấp này; đã chạy thử trên Bộ luật Hình sự 2015 (có Phần).

### 3.3. Mã định danh

| Cấp | Mẫu mã | Ví dụ |
|---|---|---|
| Phần | `<văn bản>.PH<n>` | `BLHS_2015.PH1` (minh hoạ) |
| Chương | `<văn bản>.C<số La Mã>` | `L91_2025.CII` |
| Mục | `<Chương>.M<n>` | `L91_2025.CII.M1` |
| Tiểu mục | `<Mục>.TM<n>` | `X.CI.M1.TM1` (minh hoạ) |
| Điều | `<văn bản>.D<n>` | `L91_2025.D9` |
| Khoản | `<Điều>.K<n>` | `L91_2025.D9.K2` |
| Điểm | `<Khoản>.P<chữ>` (đ viết là `dd`) | `L91_2025.D9.K2.Pa`, `L116_2025.D15.K4.Pdd` |

Mã Điều không kèm Chương, nên câu hỏi QA và đồ thị có thể trích dẫn thẳng "Điều 9 Luật 91" là `L91_2025.D9`.

### 3.4. Cùng ví dụ ở bản xem dạng cây (trích `data/xem_cay/corpus_cay.json`, rút gọn)

```json
{"doc_id": "L91_2025", "ten": "Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15",
 "thong_tin": {"number": "91/2025/QH15", "effective_from": "2026-01-01", "status": "con_hieu_luc",
               "guided_by": ["ND356_2025", "ND330_2026"], "so_don_vi": {"tong": 335, "chuong": 5, "muc": 2, "dieu": 39, "khoan": 170, "diem": 119}},
 "chuong": [
  {"id": "L91_2025.CII", "so": "II", "ten": "BẢO VỆ DỮ LIỆU CÁ NHÂN",
   "muc": [
    {"id": "L91_2025.CII.M1", "so": "1", "ten": "BẢO VỆ DỮ LIỆU CÁ NHÂN TRONG QUÁ TRÌNH XỬ LÝ DỮ LIỆU CÁ NHÂN",
     "dieu": [
      {"id": "L91_2025.D9", "so": "9", "ten": "Sự đồng ý của chủ thể dữ liệu cá nhân",
       "khoan": [
        {"id": "L91_2025.D9.K2", "so": "2",
         "noi_dung": "Sự đồng ý của chủ thể dữ liệu cá nhân chỉ có hiệu lực khi dựa trên sự tự nguyện và biết rõ các thông tin sau đây:",
         "diem": [
          {"id": "L91_2025.D9.K2.Pa", "so": "a", "noi_dung": "Loại dữ liệu cá nhân được xử lý, mục đích xử lý dữ liệu cá nhân;"},
          {"id": "L91_2025.D9.K2.Pb", "so": "b", "noi_dung": "Bên kiểm soát dữ liệu cá nhân hoặc bên kiểm soát và xử lý dữ liệu cá nhân;"}]}]}]}]}]}
```

Trong bản phẳng, mỗi đơn vị có thêm `text_with_context`: tên văn bản > Điều > câu dẫn của Khoản > nội dung. Nhờ đó một Điểm đứng riêng vẫn đủ nghĩa khi đưa vào mô hình.

---

## 4. Số liệu theo văn bản

| Văn bản | Chương | Mục | Điều | Khoản | Điểm | Tổng đơn vị | Phụ lục để ngoài corpus |
|---|---|---|---|---|---|---|---|
| L91_2025 | 5 | 2 | 39 | 170 | 119 | 335 | – |
| L116_2025 | 8 | 0 | 45 | 207 | 282 | 542 | – |
| ND356_2025 | 5 | 0 | 42 | 195 | 182 | 424 | Mẫu biểu (nhóm đã xoá khỏi file) |
| ND330_2026 | 4 | 6 | 82 | 344 | 910 | 1.346 | – |
| ND333_2026 | 6 | 0 | 32 | 150 | 221 | 409 | Mẫu biểu (nhóm đã xoá khỏi file) |
| ND331_2026 | 6 | 0 | 40 | 149 | 171 | 366 | Mẫu biểu (nhóm đã xoá khỏi file) |
| ND332_2026 | 4 | 0 | 22 | 82 | 80 | 188 | PL I mẫu biểu; **PL II danh mục** |
| ND329_2026 | 4 | 0 | 21 | 96 | 89 | 210 | – |
| ND341_2026 | 5 | 0 | 19 | 46 | 45 | 115 | **PL I, II danh mục**; PL III mẫu biểu (nhóm đã xoá khỏi file) |
| ND343_2026 | 5 | 8 | 50 | 163 | 135 | 361 | – |
| ND327_2026 | 5 | 0 | 16 | 76 | 89 | 186 | – |
| TT47_2026 | 0 | 0 | 3 | 2 | 0 | 5 | **QCVN 12:2026/BCA** |
| **Tổng** | **57** | **16** | **411** | **1.680** | **2.323** | **4.487** | |

- Số Điều của cả 12 văn bản khớp cột `expected_articles` trong bảng kiểm kê.
- Có 4.056 đơn vị mang nội dung, tổng 152.856 từ (âm tiết). Riêng phần nội dung: trung bình mỗi đơn vị 37,7 từ, trung vị 32, dài nhất 296 từ.
- **Đoạn dài so với giới hạn 256 token của PhoBERT** (mục mới trong `corpus_stats.md`, tính trên `text_with_context`):
  - Có 8 đơn vị dài hơn 320 từ. Trong đó 5 đơn vị thuộc NĐ 327 Điều 7; NĐ 327 có 60/165 đoạn dài hơn 256 từ.
  - Ở NĐ 327, độ dài chủ yếu đến từ **tiền tố ngữ cảnh**: trung bình 132,6 từ tiền tố so với 48,9 từ nội dung. Nguyên nhân là tên Điều 7 (41 từ) và câu dẫn Điều 7 (166 từ) lặp lại ở mọi Khoản/Điểm của Điều 7; cả 60 đoạn > 256 từ đều thuộc Điều này. Tiền tố đứng trước, nên nếu cắt phần đuôi thì mất chính nội dung.
  - Corpus **giữ nguyên**. Cách xử lý (rút gọn tiền tố hoặc cửa sổ trượt) thuộc Chương 15.

---

## 5. Quy trình dựng

```
bảng kiểm kê (nhóm) ──► csv_to_inventory.py ──► inventory.xlsx ──► inventory_to_json.py ──► documents.json
data/raw/*.pdf ──► ocr_pdf.py (2 lần) ──► doi_chieu_pdf.py + soat_anh.py ──► docs/ch06/ ──► data/corrections/   (Chương 6)
data/raw/*.pdf ──► check_pdf.py ──► docs/check_pdf.json ──► (documents.json: kiem_tra_pdf)
data/raw/*.docx ──► parse_legal.py extract → parse → validate ──► units.jsonl (MỘT file) ──► build_tree.py ──► data/xem_cay/
                    (+ data/corrections/)                          tach_phu_luc.py ──► data/phu_luc/
kiểm tra: checksum --verify · validate · kiem_tra_thu_bac · kiem_tra_ban_giao · pytest
trước khi gắn tag: kiem_tra_truoc_tag.py ──► gan_tag_corpus.sh (chỉ gắn khi ĐẠT)
```

Toàn bộ quy trình chạy bằng một lệnh, `bash chay_corpus.sh`, mất khoảng 40 giây; phần lớn thời gian là tính số trang PDF cho phiếu kiểm tra và chạy test. Nguyên tắc tuân theo Chương 5–7:
- File gốc chỉ được thêm, không bị sửa; `SHA256SUMS` được kiểm trước mỗi lần chạy.
- Lỗi của bản text được sửa trong `data/corrections/<mã>.csv`, không sửa trên file gốc.
- Mọi văn bản đi qua một hàm chuẩn hoá duy nhất là `text_norm.normalize_text`.
- Mỗi lần sửa bộ tách đều có test viết trước và được ghi vào `CHANGELOG.md`.

---

## 6. Đối chiếu bản text với bản gốc (Chương 6)

Kết quả chi tiết nằm ở `docs/ch06/`:
- `TONG_HOP.md`: bảng tổng hợp.
- `doi_chieu_<doc_id>.md`: 12 biên bản.
- `<doc_id>_lech.csv`: từng chỗ lệch, kèm kết luận và căn cứ.
- `anh_soat/xem_lai/`: ảnh các chỗ đã soát bằng mắt.

**Bản tham chiếu.** 12 PDF, tổng 522 trang.
- Đây là ảnh quét, không có lớp chữ. Riêng TT47 có lớp chữ một phần.
- Độ phân giải bản quét: 300 dpi (L116, ND327, ND331, ND333), 200 dpi (L91, ND332, ND341, ND343, ND356) và chỉ 110–130 dpi (ND329, ND330, TT47).

**Cách làm (kịch bản "có bản text" của Chương 6):**
1. OCR mỗi PDF 2 lần bằng Tesseract tiếng Việt, 300 dpi:
   - lần 1: mô hình fast;
   - lần 2: mô hình best_int, có lọc nhiễu.
2. Căn thân văn bản của bản text với OCR lần 1 theo từng từ. Kết quả: CER 0,007–0,013, WER 0,027–0,050, tổng **5.580 chỗ lệch**. Hầu hết là OCR mất dấu, ví dụ "thể" thành "thê", "tổ" thành "tô", "đối" thành "đôi".
3. Kết luận **từng chỗ lệch**:

| Cách kết luận | Số chỗ | Kết luận |
|---|---|---|
| OCR lần 2 đọc **đúng nguyên văn** bản text ở chỗ đó | 2.218 | `ocr_sai` |
| Cắt riêng vùng chữ trên ảnh, phóng to, OCR lại bằng 3 động cơ; một lần đọc đúng nguyên văn bản text | 1.876 | `ocr_sai` |
| Soát bằng mắt trên ảnh cắt từ PDF: chữ in giống bản text | 1.317 | `ocr_sai` |
| Số trang, ký hiệu lề, dấu mờ, chỉ khác chữ hoa/thường (tự động và soát ảnh) | 165 | `trinh_bay` |
| Soát ảnh: **chữ in khác bản text** | **4** | `text_sai` |
| Không đọc rõ / chưa kết luận | 0 | — |

**Bốn lỗi của bản text (thuvienphapluat), đã sửa qua `data/corrections/`, không sửa file gốc:**

| Văn bản | Vị trí | Bản text | Bản gốc (PDF) | Trang PDF |
|---|---|---|---|---|
| L116_2025 | khoản 4 Điều 15 | `c) Thanh tra, kiểm tra…` | `e) Thanh tra, kiểm tra…` | 17 |
| L116_2025 | khoản 1 Điều 36 | `c) Giải quyết nguy cơ…` | `e) Giải quyết nguy cơ…` | 29 |
| L116_2025 | khoản 3 Điều 43 | `Luật số 90/2017/QH14` | `Luật số 09/2017/QH14` | 34 |
| ND343_2026 | tên Mục 3 Chương II | `…, BAO ĐẢM AN NINH THÔNG TIN MẠNG` | `…, BẢO ĐẢM AN NINH THÔNG TIN MẠNG` | 15 |

- Hai dòng đầu là hai chỗ đã sửa từ trước (suy từ thứ tự điểm); nay đã được xác nhận trên bản gốc.
- Hai dòng sau mới được phát hiện nhờ đối chiếu. Một trong số đó là **số hiệu luật bị gõ sai**: lỗi này mà lọt vào corpus sẽ làm sai trích dẫn trong câu trả lời.

**Một lỗi của chính bản gốc.** ND331, trang 12 in "xây dựollollng". Bản text đã ghi đúng "xây dựng", nên corpus giữ theo bản text. Xin báo GVHD.

**Kiểm tra lại độc lập.** Một phiên kiểm tra riêng được giao 54 chỗ: 50 chỗ `ocr_sai` chọn ngẫu nhiên và 4 chỗ `text_sai`.
- Phiên này chỉ nhận hai phương án đã xáo trộn, không biết phương án nào là bản text.
- Họ tự cắt ảnh từ PDF và chọn theo chữ in.
- Kết quả trùng kết luận **54/54**.

---

## 7. Kiểm tra chất lượng

| # | Phép kiểm tra | Công cụ | Kết quả |
|---|---|---|---|
| 1 | File gốc không bị sửa (SHA-256) | `checksum.py --verify` | 25/25 file OK (12 .docx, 12 PDF, `SOURCES.md`) |
| 1b | Lớp chữ của PDF bản gốc | `check_pdf.py` → `docs/check_pdf.json` | 11 PDF quét không có lớp chữ; TT47 một phần (28/47 trang) |
| 2 | Bảng kiểm kê hợp lệ (định dạng, mã, quan hệ hai chiều) | `inventory_to_json.py` | 0 lỗi, 0 cảnh báo (trước rc6: 4 cảnh báo quan hệ một chiều) |
| 3 | Số thứ tự liên tục, không trùng mã, đủ số Điều, độ phủ 100% (mọi dòng thân văn bản đều nằm trong corpus), tên Chương/Mục viết hoa | `parse_legal.py validate` | 0 lỗi |
| 4 | Cây ↔ bản phẳng khớp từng trường | `build_tree.py` | lệch 0/4.487 |
| 5 | Thứ bậc 7 cấp, thứ tự các con | `kiem_tra_thu_bac.py` | 0 lỗi |
| 6 | **Kiểm tra độc lập**: đọc lại .docx bằng zipfile + XML, không dùng bộ tách. Kiểm thứ bậc, số liên tục (Điều 1..N trên cả văn bản; Điểm a, b, c, d, đ, e…), số Điều, cây = phẳng, nguyên văn, **định dạng một file**, **metadata hai chiều** | `kiem_tra_ban_giao.py` → `data/corpus/kiem_tra_ban_giao.md` | 0 lỗi; nguyên văn **4.540/4.540** |
| 7 | Kiểm thử đơn vị: chuẩn hoá, bộ tách, thứ tự bảng trong .docx, cây, Phần/Tiểu mục, bộ kiểm tra bàn giao, căn chỉnh OCR, định dạng, lớp lịch sử, phiếu kiểm tra giữ kết quả | `pytest` | 72 pass (1 bỏ qua) |
| 8 | Đối chiếu chéo với corpus cũ do một bộ tách khác làm độc lập | so sánh mã và nội dung | 11/12 văn bản trùng hoàn toàn. ND330 khác đúng 6 đơn vị: bản cũ mất khoản 2–4 Điều 7 vì nhận nhầm "Mục" giả, bản mới đã sửa |
| 9 | Đối chiếu với kết quả mẫu Luật 91 ở Chương 7 | so từng trường | trùng hoàn toàn |
| 10 | Soát ngẫu nhiên 5 Điều (seed 7) với file gốc, từng đoạn, bằng một phiên kiểm tra riêng không dùng mã của bộ tách | in cạnh nhau, so sánh | 5/5 khớp |
| 11 | Tái lập: xoá sạch, dựng lại; rc6 so với rc5 | so mã băm `units.jsonl` | giống hệt |
| 12 | Đối chiếu từng chữ với PDF bản gốc (Chương 6) | `doi_chieu_pdf.py`, `soat_anh.py` → `docs/ch06/` | 5.580/5.580 chỗ lệch có kết luận; 4 lỗi bản text đã sửa; kiểm lại mù 54/54 |
| 13 | **Cổng trước khi gắn tag** (danh sách phát hành của tài liệu) | `kiem_tra_truoc_tag.py` → `data/corpus/kiem_tra_truoc_tag.md` | 4/8 đạt; 4 hạng mục còn lại cần người (mục 9) |

Các phép kiểm tra đã được thử bằng cách cố ý làm hỏng dữ liệu: đảo thứ tự điểm, nhảy số Điều, đặt Chương vào trong Khoản, chèn câu không có trong văn bản. Lần nào cũng bắt được lỗi.

---

## 8. Các quyết định xử lý dữ liệu (xin GVHD xem)

1. **Phụ lục không đưa vào corpus.** Phụ lục còn trong file được lưu riêng ở `data/phu_luc/` (ngoài thư mục corpus) và phân loại trong `phu_luc.csv`.
   - **Mẫu biểu** (bỏ khỏi corpus):
     - ND332 PL I: vẫn còn trong file.
     - ND356, ND331, ND333, ND341 PL III: nhóm đã xoá khỏi file.
   - **Danh mục có tính quy phạm – xin ý kiến GVHD:**
     - ND332 PL II: danh mục sản phẩm ANM xuất, nhập khẩu theo giấy phép;
     - ND341 PL I và PL II: danh mục sản phẩm, dịch vụ mật mã dân sự.
   - **Quy chuẩn kỹ thuật – xin ý kiến GVHD:** QCVN 12:2026/BCA kèm TT47. Quy chuẩn đánh số 1.1, 2.1…, không chia theo Điều, nên trong corpus TT47 chỉ còn 3 Điều của Thông tư.
2. **Chuẩn hoá ký tự** bằng `text_norm.normalize_text` (Chương 5). Ngoặc kép cong “ ” được đổi thành ngoặc thẳng ", việc này ảnh hưởng 33 đơn vị, chủ yếu ở Điều 43 Luật 116. Dấu gạch và dấu cách đặc biệt cũng được thống nhất. Chữ và dấu câu giữ nguyên.
3. **Đoạn tiếp nối.** Một Khoản hoặc Điểm viết thành nhiều đoạn thì các đoạn được nối vào đúng đơn vị đó bằng một dấu cách (44 đơn vị). Phép kiểm độc lập xác nhận không đoạn nào bị đặt sai chỗ, bỏ sót hay dùng hai lần.
4. **Câu kết của Luật** ("Luật này được Quốc hội … thông qua ngày …") và khối chữ ký nằm ngoài Điều nên không vào corpus. Thông tin này đã có trong `documents.json`.
5. **Sửa bản text** qua `data/corrections/`: 4 dòng, gồm 3 dòng ở L116 và 1 dòng ở ND343, xem mục 6. Tất cả đã được đối chiếu với PDF bản gốc. File gốc trong `data/raw/` không bị sửa.
6. **Điều 1 TT47** không có tên riêng trong bản gốc, nên cả câu "Ban hành kèm theo Thông tư này Quy chuẩn…" được giữ làm tên Điều.
7. **Mã văn bản** thống nhất theo mẫu `<Loại><Số>_<Năm>`, ví dụ `TT47_2026`. Mã đã chốt và không đổi sau phát hành.
8. **Quan hệ của TT47 (rc6).** TT47 giữ lớp tuỳ chọn.
   - "Hướng dẫn L116" được giữ vì khoản 5 Điều 27 Luật 116 giao "Bộ trưởng Bộ Công an ban hành quy chuẩn kỹ thuật quốc gia về an ninh mạng", và TT47 ban hành chính quy chuẩn đó.
   - Luật 91 không có điều khoản giao tương tự (khoản 3 Điều 34 Luật 91 dẫn về pháp luật tiêu chuẩn), nên chỉ ghi là căn cứ ban hành, ở trường `can_cu`. Nhóm xác nhận trên lược đồ.
9. **Lớp lịch sử chỉ có metadata (rc6).** 4 văn bản bị thay thế có mục trong `documents.json` nhưng không có đơn vị trong `units.jsonl`. Nhóm quyết định không đưa toàn văn vì các văn bản này đã hết hiệu lực.
10. **Đoạn dài.** Corpus giữ nguyên; xử lý ở Chương 15 (xem mục 4).

---

## 9. Hạn chế và việc còn lại trước khi gắn tag `corpus-v1.0`

Cổng kiểm tra: `python src/kiem_tra_truoc_tag.py corpus-v1.0` → `data/corpus/kiem_tra_truoc_tag.md`. Khi cổng ĐẠT, chạy `bash gan_tag_corpus.sh corpus-v1.0` để gắn tag.

| Việc | Người làm | Ghi chú |
|---|---|---|
| Điền `review_sheet.csv`: 117 Điều, gồm 10 Điều ngẫu nhiên mỗi văn bản (TT47 đủ 3 Điều) và các trường hợp khó | Nhóm, kiểm chéo | Người tải văn bản nào thì không kiểm văn bản đó. `ket_qua` = `dat`/`loi`; `loai_loi` = `nghiem_trong`/`nhe`. Ngưỡng: 0 lỗi nghiêm trọng, lỗi nhẹ dưới 2%. Cột `trang_pdf` chỉ trang cần mở |
| Kiểm tra lại kết quả Chương 6 (nhiệm vụ 6.2: "Minh + Phúc kiểm tra lại") | Nhóm | Ký mục "Người kiểm tra lại" của 12 biên bản; xác nhận 4 dòng sửa (cột `nguoi_soat`) |
| Xác nhận hiệu lực ở nguồn thứ 2; điền `nguoi_tai`, `ngay_tai` | Nhóm | Ngày tra nguồn 1 của ND332, ND329, ND327, ND343 trùng ngày ban hành, cần ghi lại ngày tra thật |
| Số văn bản: 12 hay 13 | Nhóm | Mọi file của corpus ghi 12. Nếu tin nhắn nhắc "13" là một văn bản cụ thể thì gửi .docx + PDF để bổ sung |
| Kiểm tra lại ngày ban hành NĐ 142/2016 (lớp lịch sử) | Nhóm | NĐ 343 ghi "ngày 01 tháng 12 năm 2016" (trùng ngày hiệu lực); trang tra cứu ghi ban hành 14/10/2016. Lớp lịch sử chỉ giữ metadata, không đưa toàn văn (nhóm đã quyết định) |
| PDF ký số trên Cổng TTĐT Chính phủ | Nhóm (tuỳ GVHD) | Bản đối chiếu hiện là bản quét văn bản gốc lấy từ thuvienphapluat. Nếu GVHD yêu cầu bản ký số, tải về rồi chạy `bash chay_doi_chieu.sh`; cấu trúc và mã đơn vị không đổi |
| Báo lỗi đánh máy của chính bản gốc ND331 (trang 12) | **GVHD** | Corpus giữ "xây dựng" theo bản text |
| Quyết định về danh mục phụ lục và QCVN 12:2026/BCA | **GVHD** | Xem mục 8.1 |

Các việc trên không làm thay đổi cấu trúc corpus. Khi có lỗi mới, nhóm thêm dòng sửa rồi chạy lại một lệnh; mã các đơn vị giữ nguyên.

---

## 10. Cách xem và chạy lại

```bash
pip install -r requirements.txt
bash chay_corpus.sh                          # dựng lại toàn bộ + mọi phép kiểm tra (Windows: chạy từng dòng python trong file)
python src/xem_cay.py L91_2025.D9 --tom      # in Điều 9 Luật 91 ở dạng phẳng và dạng cây, cạnh nhau
```

- Xem nhanh không cần cài gì: mở `data/xem_cay/corpus_cay.txt` bằng Notepad (cả 12 văn bản trong một file, thụt lề theo cấp).
- Kết quả kiểm tra: `data/corpus/corpus_stats.md`, `data/corpus/kiem_tra_ban_giao.md`, `data/corpus/kiem_tra_truoc_tag.md`.
- Đối chiếu với PDF: `docs/ch06/TONG_HOP.md`. Muốn chạy lại cần có PDF: `bash chay_doi_chieu.sh <thư mục PDF>`.
- Nhật ký rà soát bảng kiểm kê: `docs/sua_kiem_ke.md` và các sheet `Ra_soat`, `Nhom_can_lam` trong `inventory.xlsx`.
