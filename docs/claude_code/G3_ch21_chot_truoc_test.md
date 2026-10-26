# G3 – Chương 21: chốt mọi thứ trước khi chạy test

## Bạn làm tay (bắt buộc làm trước prompt)

1. Cả nhóm và GVHD đọc `docs/ch21/ke_hoach.md`.
   - Điền các chỗ ⟨…⟩: số câu test, người chấm, GVHD xác nhận bỏ B2.
   - Cập nhật bảng điều kiện mục 2 theo quyết định ở G1.
2. Thêm ở **cuối file** một dòng do nhóm tự viết, bắt đầu bằng `DA DUYET:`, kèm tên người duyệt và ngày. Claude Code không được viết dòng này.
3. Chép `qa_test.jsonl` vào `data/qa/`.

## Prompt cho Claude Code

```
Giai đoạn G3 (Chương 21 – chốt trước test). Đọc CLAUDE.md và docs/ch21/ke_hoach.md trước. Nêu các bước trước khi làm.
Ở giai đoạn này KHÔNG in, KHÔNG tóm tắt nội dung câu hỏi hay đáp án của qa_test.jsonl. Chỉ đếm và kiểm tra định dạng.

1. Kiểm tra điều kiện (thiếu điều kiện nào thì DỪNG và báo):
   a. docs/ch21/ke_hoach.md có một dòng bắt đầu bằng "DA DUYET:" (do nhóm viết; tôi không tự thêm).
   b. data/qa/qa_test.jsonl tồn tại. Đếm số câu, số câu có căn cứ (gold khác rỗng), số câu ngoài phạm vi, phân bố
      "type". Kiểm tra mỗi dòng có qid, question, gold, support, type, hops, needs_graph, as_of. Kiểm tra qid không
      trùng qid trong qa_dev.jsonl, và không câu test nào có question trùng nguyên văn với câu dev. Chỉ báo SỐ LƯỢNG
      trùng, không in câu.
   c. So các số ở bước b với số nhóm điền trong ke_hoach.md mục 2. Lệch thì báo.
   d. finetune/models/F1-D2-s42/train_log.json có phut 6.0 và dev MRR 0.5329019579648675 (mô hình V2).
   e. git status sạch; pytest pass.
2. python finetune/ch21_chon_mau.py --n 100   (chọn mẫu chấm người TRƯỚC khi chạy hệ; seed 2026)
   Báo số câu theo từng loại.
3. python scripts/ma_bam_chot.py --ghi   rồi   python scripts/ma_bam_chot.py --kiem   (phải khớp)
4. python scripts/bam_tep_rieng.py --ghi (ghi mã băm qa_test.jsonl). Kiểm tra git status KHÔNG có qa_test.jsonl
   (đã nằm trong .gitignore). Sau đó: git add -A; git commit -m "Ch21 chot: ke hoach da duyet, mau cham, ma bam";
   git tag ch21-chot
   Hỏi tôi trước khi chạy: git push; git push --tags
5. python scripts/tao_goi_nb10.py   -> kaggle_nb10.zip. Báo dung lượng và danh sách thư mục trong zip.
   Kiểm tra trong zip có data/qa/qa_test.jsonl, data/index/F1-D2-s42, docs/ch21/ma_bam_chot.txt,
   docs/ch21/mau_cham_nguoi.txt. Zip KHÔNG được chứa finetune/models (mô hình gắn riêng trên Kaggle) và không chứa logs/.
6. Nhắc tôi sao lưu data/qa/qa_test.jsonl vào chỗ riêng tư của nhóm (file này không lên GitHub).
7. Nhắc tôi các bước làm trên Kaggle (xem G4).
```
