# G6 – Chương 23–24: báo cáo, bảo vệ, bài báo

Báo cáo, slide và bài báo do nhóm viết. Claude Code chỉ làm ba việc: gom số liệu (mỗi số kèm file nguồn), kiểm tra tính nhất quán, và soạn nháp khi được yêu cầu. Mọi bản nháp phải được khai báo theo mục 23.5.

## Prompt cho Claude Code (bước 1: bảng số liệu cho báo cáo)

```
Giai đoạn G6 bước 1 (Chương 23, mục 23.1–23.3). Đọc CLAUDE.md trước. Nêu các bước trước khi làm.
Tạo docs/ch23/so_lieu_bao_cao.md: mọi con số mà báo cáo sẽ dùng, xếp theo chương báo cáo ở mục 23.1:
  2. Dữ liệu: số văn bản, số đơn vị, số đoạn trong corpus, số đỉnh/cạnh đồ thị, số câu QA dev/test và phân bố loại;
  3. Phương pháp: cấu hình chốt (Ch.18 docs/ch18/chot_cau_hinh.md; Ch.19 prompt v2; quyết định ngữ cảnh G1);
  4. Kết quả: RQ1 (NB3), RQ2, RQ3, chấm người + kappa, bảng loại bỏ, chi phí và thời gian;
  5. Thảo luận: phân bố công đoạn lỗi, nguyên nhân gốc.
Mỗi dòng gồm: tên số liệu | giá trị (dấu phẩy thập phân, 2–3 chữ số) | file nguồn + khóa JSON hoặc dòng | ngày tạo file.
KHÔNG tính số mới nếu chưa có trong file kết quả. Thiếu thì ghi "CHƯA CÓ – cần <việc gì>".
Cuối file liệt kê các số xuất hiện ở hai nơi mà khác nhau (nếu có).
Commit "Ch23: bang so lieu bao cao". Không push.
```

## Prompt cho Claude Code (bước 2: phụ lục tái lập, mục 23.6)

```
G6 bước 2. Soạn docs/ch23/tai_lap.md (NHÁP, nhóm duyệt):
- Đường dẫn repo, tag ch21-chot, commit hash; requirements.txt (Python 3.13);
- Thứ tự lệnh từ đầu đến cuối, chỉ lấy lệnh có thật trong repo và trong notebooks; ghi rõ bước nào chạy Kaggle (GPU T4),
  bước nào chạy CPU;
- Nơi lưu checkpoint mô hình (output notebook2 Version 1 trên Kaggle) và mã băm (docs/ch21/ma_bam_chot.txt,
  docs/ch15/bang_chung/SHA256SUMS);
- Thời gian chạy: chỉ ghi số đã đo trong log hoặc meta (ví dụ train_log phut, ms trong e2e). Không đo thì ghi "chưa đo".
Sau đó tự thử các bước không cần GPU trên máy (ít nhất python -m pytest -q tests) và báo bước nào chạy được, bước nào
lỗi. Kết quả chạy thử chỉ để kiểm tra tái lập, không đưa vào báo cáo.
```

## Prompt cho Claude Code (bước 3: khai báo dùng AI, mục 23.5)

```
G6 bước 3. Soạn NHÁP mục "Khai báo sử dụng công cụ AI" (docs/ch23/khai_bao_ai_nhap.md). Tách 2 phần:
(a) LLM là thành phần của hệ thống: Qwen3.5-4B qua Ollama (sinh câu trả lời); LLM dùng để sinh dữ liệu huấn luyện
    (lấy đúng tên mô hình từ docs/ và log của Ch.14; không có thì ghi "nhóm điền");
(b) Trợ lý AI hỗ trợ nhóm: Claude (Anthropic) dùng để viết code, phân tích, soạn nháp tài liệu; nhóm kiểm tra bằng:
    test tự động (pytest), đối chiếu với file kết quả, duyệt từng biên bản. Liệt kê các tài liệu có dòng "NHÁP – Claude
    soạn" bằng cách tìm trong repo.
Chừa chỗ để nhóm ghi quy định của trường. Không tự viết cam kết thay nhóm.
```

## Bạn làm tay (Chương 23–24)

- Viết báo cáo theo cấu trúc mục 23.1 và quy tắc mục 23.2. Mọi con số lấy từ `docs/ch23/so_lieu_bao_cao.md`.
- Nhờ một người ngoài nhóm thử phần tái lập không cần GPU (mục 23.6).
- Slide bảo vệ (mục 23.7). Dùng bảng "Câu hỏi hội đồng thường gặp" và câu trả lời mẫu "Log huấn luyện ở đâu?" trong `docs/ch15/bang_chung/README.md`.
- Ch.24: bài báo tri thức đồ thị cho ICCIT (hạn 30/10) đang làm riêng. Nếu viết thêm một bài về GraphRAG sau khi có kết quả, chọn hướng có bằng chứng mạnh nhất sau Ch.21–22 (mục 24.1) và đi theo danh sách kiểm tra ở mục 24.8.
