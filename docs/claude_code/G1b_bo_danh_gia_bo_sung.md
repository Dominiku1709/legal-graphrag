# G1b – Cài bộ đánh giá bổ sung (88 câu AI luật VN) – prompt cho Claude Code

Làm SAU G1 (đã chốt ngữ cảnh v1), TRƯỚC khi ghi mã băm chốt (G3). Dán nguyên khối dưới đây cho Claude Code trong VS Code.

```
Đọc CLAUDE.md trước. Bắc giao việc: cài bộ đánh giá bổ sung từ goi_bo_sung_28_10.zip. Nêu các bước trước khi làm,
trả lời tiếng Việt.

0. TRƯỚC khi giải nén: git status phải sạch (không có file code đang sửa dở). Không sạch -> dừng, báo Bắc.
   Commit hiện tại phải là 3aaaffc (kiem_trung_bo_moi) hoặc sau nó; khác -> báo Bắc.
1. Giải nén zip vào thư mục gốc repo (ghi đè). git status phải chỉ thấy:
   .gitignore, finetune/ch21_chay.py, finetune/ch21_thong_ke.py, scripts/ma_bam_chot.py, scripts/bam_tep_rieng.py,
   scripts/tao_goi_nb10.py, src/validate_qa.py, tests/test_ch21.py, notebooks/tao_nb10.py, notebooks/nb10_ch21_test.ipynb,
   docs/claude_code/G1b_bo_danh_gia_bo_sung.md, docs/ch21/ke_hoach_muc9_NHAP.md.
   data/qa_bo_sung/ có QA_bo_moi_NHAP.xlsx, qa_moi_NHAP.jsonl (bị .gitignore chặn – đúng).
2. Chèn nội dung docs/ch21/ke_hoach_muc9_NHAP.md (bỏ dòng chú thích <!-- -->) vào docs/ch21/ke_hoach.md ngay TRƯỚC
   dòng '---' cuối file. Không sửa chỗ nào khác của ke_hoach.md. Xóa file ke_hoach_muc9_NHAP.md sau khi chèn.
3. conda activate legal; python -m pytest -q tests -> phải pass hết (47 test). Lỗi -> báo nguyên văn, KHÔNG tự sửa.
4. python src/validate_qa.py data/qa_bo_sung/QA_bo_moi_NHAP.xlsx -> báo số câu, số [LOI] (phải 0), số [CANH BAO].
   KHÔNG đổi trang_thai, KHÔNG điền nguoi_duyet (luật 7).
5. Kiểm chốt chặn: python finetune/ch21_chay.py --tap bo_sung --he P --ke_hoach docs/ch21/ke_hoach.md
   -> PHẢI dừng. Báo câu dừng. Không chạy bo_sung theo cách nào khác.
6. git add các file ở bước 1 (trừ ke_hoach_muc9_NHAP.md) + docs/ch21/ke_hoach.md, KHÔNG add data/qa_bo_sung. Commit:
   "Bo danh gia bo sung 88 cau AI luat VN: ch21_chay --tap bo_sung (giu kin, chay 1 lan), thong ke tang1 R@k,
    can cu tuong duong, NB10 muc E2, ke hoach muc 9 (nhap)". Không push trừ khi Bắc bảo.
7. Báo lại ngắn kết quả từng bước. Nhắc Bắc: nhóm duyệt bộ câu (sheet Huong_dan trong xlsx) và mục 9 kế hoạch; rồi lưu
   file thành data/qa_bo_sung/QA_bo_moi.xlsx, chạy
   python src/validate_qa.py data/qa_bo_sung/QA_bo_moi.xlsx --out data/qa_bo_sung/qa_moi.jsonl, rồi mới tới G3 (ma_bam_chot --ghi).
```
