# G2b – Duyệt lại tập TEST (hướng A, 28/10/2026) – làm TRƯỚC G3

Lý do: bản `qa_test.jsonl` (commit 54a92f6, 12/10) có 157/177 câu `llm_goi_y` ở trạng thái `nhap`, chưa người duyệt.
Claude không đọc tập test: phiếu duyệt do Claude Code tạo trên máy Bắc, người trong nhóm duyệt.

## Phần 1 – tạo phiếu (dán cho Claude Code)

```
Đọc CLAUDE.md. Nêu các bước trước khi làm. Việc này KHÔNG được in, tóm tắt hay trích nội dung câu hỏi/đáp án test –
chỉ báo số lượng và mã câu. Gặp lỗi: báo nguyên văn, KHÔNG tự sửa code.
0. git status sạch; commit hiện tại là 915bd90 hoặc sau. Không đúng -> dừng, báo Bắc.
1. Giải nén goi_duyet_test_28_10.zip (ở Downloads) vào gốc repo, ghi đè. git status chỉ được thấy:
   .gitignore, src/validate_qa.py, scripts/bam_tep_rieng.py, scripts/tao_phieu_duyet_test.py,
   scripts/so_sanh_duyet_test.py, scripts/rq1_cham_lai.py, tests/test_duyet_test.py, docs/claude_code/G2b_duyet_test.md.
2. conda activate legal; python -m pytest -q tests -> phải pass hết (51 test).
3. Sao lưu bản gốc: copy data/qa/qa_test.jsonl -> data/qa/qa_test_goc_12_10.jsonl (giữ nguyên byte; so SHA-256 hai file
   phải bằng nhau). git check-ignore phải chặn cả hai file.
4. python scripts/tao_phieu_duyet_test.py -> data/qa/phieu_duyet_test.xlsx. Báo đúng dòng script in ra
   (số câu, cần duyệt, đã duyệt trước, số dòng nguyên văn). Dự kiến 177 / 157 / 20.
   git check-ignore phải chặn phieu_duyet_test.xlsx.
5. git add 8 file ở bước 1; commit "Duyet lai tap test (huong A): phieu duyet, so sanh, cham lai RQ1 tu xep hang NB3".
   Không push.
6. Báo ngắn kết quả rồi dừng. KHÔNG mở/đọc ket_qua_nb3_test.zip hay data/runs.
```

## Việc của nhóm (người làm, không dùng AI)

- Chia 157 câu cho Phúc, Minh, Bắc (ví dụ lọc cột `ket_luan_duyet` trống, chia 3 phần theo thứ tự qid). Mỗi người làm trên
  bản sao của file, xong thì Bắc gộp các dòng vào `data/qa/phieu_duyet_test.xlsx` (chỉ sheet QA).
- Làm đúng sheet `Huong_dan` trong file: KHÔNG sửa câu hỏi, KHÔNG xem kết quả hệ thống trên test, không dán nội dung vào
  chatbot/AI. Mỗi câu: `ket_luan_duyet` = giu / sua / loai, `ly_do_duyet` (bắt buộc với sua, loai), `nguoi_duyet`,
  `trang_thai` = da_duyet (hoặc loai).
- Ghi biên bản `docs/ch21/bien_ban_duyet_test.md`: ai duyệt những câu nào, ngày, cách làm, khai báo không dùng AI khi duyệt.

## Phần 2 – sau khi duyệt xong (dán cho Claude Code)

```
Đọc CLAUDE.md. Không in nội dung câu hỏi/đáp án test – chỉ số lượng và mã câu. Gặp lỗi: báo nguyên văn, dừng.
1. python src/validate_qa.py data/qa/phieu_duyet_test.xlsx --out data/qa/qa_test_duyet_tho.jsonl
      --cho_phep_llm "tap test 12/10 do AI goi y, nguoi duyet lai 28/10"
   Chỉ báo: số câu, số [LOI] (phải 0), số [CANH BAO] theo loại (không in nội dung cảnh báo có câu hỏi).
2. python scripts/so_sanh_duyet_test.py  -> báo nguyên khối JSON script in ra. Có [LOI] -> báo mã câu và loại lỗi, dừng
   (người sửa phiếu rồi chạy lại từ bước 1).
3. python scripts/rq1_cham_lai.py   (lúc này data/qa/qa_test.jsonl VẪN là bản gốc 12/10 – script tự kiểm với bản gốc).
   Phải in "KHOP TOAN BO" ở bước 1. Nếu LECH -> dừng, báo nguyên văn. Báo bảng trong docs/ch15/rq1_sau_duyet_test.md.
4. Thay bản test: data/qa/qa_test.jsonl <- data/qa/qa_test_duyet.jsonl (copy). Bản gốc đã có ở qa_test_goc_12_10.jsonl.
   Đếm: số câu, số câu có gold, số câu ngoai_pham_vi; mọi câu da_duyet = true.
5. python scripts/bam_tep_rieng.py --ghi. git status KHÔNG được có file nào trong data/qa/ ngoài qa_dev.jsonl.
   git add docs/ch21/ma_bam_tep_rieng.txt docs/ch21/duyet_test_tom_tat.json docs/ch15/rq1_sau_duyet_test.json
   docs/ch15/rq1_sau_duyet_test.md docs/ch21/bien_ban_duyet_test.md (nếu Bắc đã viết);
   commit "Tap test da duyet lai: tom tat (chi ma cau), RQ1 cham lai tu xep hang NB3". Không push.
6. Báo: số câu giữ / sửa / loại, số câu đổi căn cứ chính, số câu test mới (tổng, có căn cứ, ngoài phạm vi), bảng RQ1.
   Nhắc Bắc: cập nhật số câu ở ke_hoach.md mục 2 (dòng 2) và mục 6 nếu khác 177/168/9, nhóm + GVHD ký lại dòng
   DA DUYET (ghi ngày mới); rồi mới tới chọn mẫu chấm người và G3.
```
