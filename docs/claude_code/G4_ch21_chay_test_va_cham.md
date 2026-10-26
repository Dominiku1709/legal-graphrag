# G4 – Chương 21: chạy test MỘT lần, nhập kết quả, chấm người

## Bạn làm tay (trên Kaggle, một lần duy nhất)

1. Datasets → New Dataset → upload `kaggle_nb10.zip`, đặt tên `legal-graphrag-nb10`. Để chế độ **Private**: tập test không công khai.
2. Notebook mới → Import `notebooks/nb10_ch21_test.ipynb`. Cài đặt: GPU T4, Internet On.
3. Add Input:
   - dataset `legal-graphrag-nb10`;
   - **output của notebook2 Version 1** (chứa mô hình F1-D2-s42 bản V2, ngày 10/10).
4. Save Version → Save & Run All. Ước tính vài giờ, xem mục 6 của kế hoạch.
5. **Nếu notebook dừng ở phần kiểm tra C hoặc D2** (mã băm, mô hình, digest, truy hồi dev, M2): không sửa, không chạy lại. Tải log về và gửi cho Claude.
6. **Nếu Kaggle sập giữa chừng** (sự cố kỹ thuật): làm theo mục 6 của kế hoạch và ghi biên bản.
7. Chạy xong: tab Output → tải `ket_qua_nb10_test.zip` về Downloads.

## Prompt cho Claude Code (bước 1: nhập kết quả, ngay sau khi tải về)

```
Giai đoạn G4 bước 1 (Chương 21 – nhập kết quả test). Đọc CLAUDE.md trước. Nêu các bước trước khi làm.
File: ket_qua_nb10_test.zip trong Downloads.

1. Mở zip, liệt kê. Chép vào repo đúng đường dẫn: data/runs/*, docs/ch21/*, data/index/M2-e5/kiem_dev.json,
   data/index/M2-e5/meta.json, finetune/ket_qua/ch20/* (nếu có). Không ghi đè file đã có trong repo mà khác nội dung;
   gặp trường hợp đó thì DỪNG và báo.
2. Kiểm tra tính toàn vẹn (chỉ đếm, chưa diễn giải):
   - Mỗi hệ P B1 B1v A1 A2 A3 B0 có e2e_<hệ>_test.jsonl, .meta.json và TEST_DA_CHAY_<hệ>.json;
     số dòng bằng số câu test.
   - Mọi meta có cùng git_commit (trên Kaggle lấy từ BAN_NB10.txt, git_commit_nguon); commit này trùng
     git rev-parse ch21-chot. Nếu khác (ví dụ đóng gói NB10 sau một commit mới hơn tag): kiểm tra commit đó có cùng mã
     băm chốt không (git diff ch21-chot <commit> --stat chỉ khác ngoài danh sách ma_bam_chot.py) và báo tôi.
   - ke_hoach_sha trong meta khớp 12 ký tự đầu SHA-1 nội dung docs/ch21/ke_hoach.md (cách tính giống hàm sha trong
     finetune/ch21_chay.py: đọc file dạng text UTF-8, rồi hashlib.sha1(text.encode("utf-8")).hexdigest()[:12]).
   - Thời gian bắt đầu/kết thúc từng hệ; phiên bản Ollama; digest Qwen.
   - kiem_dev.json của M2: dat = true.
   Có điểm nào không khớp thì DỪNG và báo, không chạy bước 3.
3. python scripts/bam_tep_rieng.py --ghi (mã băm của mọi file kết quả test). Kiểm tra git status KHÔNG có file
   data/runs/*_test.* hay phieu_cham* (đã nằm trong .gitignore). Sau đó git add -A; git commit -m "Ch21: ket qua TEST
   (NB10, chay 1 lan) + ma bam". Commit TRƯỚC khi phân tích. Hỏi tôi rồi mới push (push sớm để có mốc thời gian công
   khai). Nhắc tôi sao lưu data/runs và ket_qua_nb10_test.zip vào chỗ riêng tư của nhóm.
4. Báo trong chat các bảng có sẵn trong docs/ch21/ket_qua_test.md (do NB10 tạo), chép nguyên số, không làm tròn lại:
   tóm tắt từng hệ, RQ2, RQ3, bảng loại bỏ. Ghi rõ cỡ mẫu và KTC. Không viết nhận định kiểu "vượt trội" hay
   "chứng minh". Câu nào có KTC chứa 0 thì nói "chưa thấy khác biệt có ý nghĩa thống kê".
5. Kiểm tra docs/ch21/phieu_cham.xlsx có đúng 2 × 100 phiếu, và phieu_cham_khoa.json tồn tại.
   Tạo 2 bản phiếu: docs/ch21/phieu_cham_Phuc.xlsx và docs/ch21/phieu_cham_Bac.xlsx (chép từ phieu_cham.xlsx).
   KHÔNG mở file khóa, KHÔNG gửi file khóa đi đâu.
```

## Bạn làm tay (chấm người)

1. Gửi `phieu_cham_Phuc.xlsx` cho Phúc. Bắc chấm `phieu_cham_Bac.xlsx`. Nếu có người ngoài nhóm thì tạo thêm một bản.
2. Chấm độc lập, không trao đổi, không mở file khóa. Mỗi tiêu chí chấm 0, 1 hoặc 2 theo sheet Huong_dan, đối chiếu sheet Can_cu.
3. Lưu phiếu đã chấm đè lên đúng tên file cũ.

## Prompt cho Claude Code (bước 2: tính điểm người)

```
G4 bước 2. Phiếu đã chấm: docs/ch21/phieu_cham_Phuc.xlsx và docs/ch21/phieu_cham_Bac.xlsx.
1. python finetune/ch21_cham_nguoi.py docs/ch21/phieu_cham_Phuc.xlsx docs/ch21/phieu_cham_Bac.xlsx --key docs/ch21/phieu_cham_khoa.json
2. Nếu còn phiếu thiếu điểm: liệt kê mã phiếu, KHÔNG tự điền.
3. Nếu có tiêu chí kappa < 0,6: báo tiêu chí nào. Đề xuất các bước theo kế hoạch mục 5 (họp thống nhất, chấm lại một
   mẫu nhỏ) và chờ nhóm. Chưa dùng điểm của tiêu chí đó.
4. Báo bảng kappa, điểm TB, P − B1 (toàn mẫu và nhóm mục tiêu) từ docs/ch21/ket_qua_cham_nguoi.md.
5. Gom docs/ch21/ket_qua.md (nhiệm vụ 21.4) gồm các phần, phần nào cũng ghi file nguồn:
   - RQ1: lấy NGUYÊN số từ kết quả NB3 (docs/ch15/bang_chung/v2_10_10/ket_qua_nb3_test.zip). Không chạy lại.
   - RQ2, RQ3, bảng loại bỏ: từ docs/ch21/ket_qua_test.md.
   - Chấm người: từ docs/ch21/ket_qua_cham_nguoi.md.
   - Chi phí, thời gian (mục 21.5): TB và p95 của ms, token vào/ra, tỉ lệ sinh lại và dự phòng (từ e2e_*_test.jsonl);
     chi phí huấn luyện từ finetune/models/F1-D2-s42/train_log.json.
   Ghi chú cuối: "Số liệu chép từ file kết quả, chưa có diễn giải. Diễn giải do nhóm viết."
6. python scripts/bam_tep_rieng.py --ghi (phiếu đã chấm); git add docs/ch21; commit "Ch21: cham nguoi + bang ket qua".
   Không push nếu chưa hỏi tôi.
```
