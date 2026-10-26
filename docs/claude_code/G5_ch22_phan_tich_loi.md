# G5 – Chương 22: phân tích lỗi

Đầu vào: các file kết quả test đã commit ở G4. Ở giai đoạn này **không chạy lại hệ thống nào trên test**: top-50 tầng 1 đã được ghi sẵn trong file kết quả (`tang1_top50`, có ở P và B1).

## Prompt cho Claude Code (bước 1: quy lỗi tự động, nhiệm vụ 22.1)

```
Giai đoạn G5 bước 1 (Chương 22). Đọc CLAUDE.md trước. Nêu các bước trước khi làm.
1. python finetune/ch22_quy_loi.py --tap test --he P B1
   Kết quả: docs/ch22/loi_P_test.csv, docs/ch22/loi_B1_test.csv, docs/ch22/phan_bo_loi_test.md.
2. Báo trong chat bảng phân bố công đoạn của P và B1, và số câu đổi công đoạn giữa B1 và P. Chép nguyên số.
3. Tạo docs/ch22/phan_cong_doc.csv: danh sách câu lỗi của P (cong_doan_loi khác dat_tu_dong, cộng thêm các câu
   ngoai_pham_vi). Cột "nguoi_doc" và "nguoi_xem_cheo" để TRỐNG cho nhóm tự phân công. Giữ nguyên cột xem_cheo = x
   (30%, seed 2026) mà script đã đánh dấu.
4. python scripts/bam_tep_rieng.py --ghi; git add docs/ch22 docs/ch21/ma_bam_tep_rieng.txt; commit "Ch22: quy loi cong doan P, B1".
   File loi_*_test.csv không lên GitHub (.gitignore). Không push.
KHÔNG điền nguyên nhân gốc hay cách sửa. Đó là việc của người (22.2).
```

## Bạn làm tay (nhiệm vụ 22.2, cả nhóm)

1. Mở `docs/ch22/loi_P_test.csv` bằng Excel. Mỗi câu lỗi, người đọc điền 3 cột:
   - `nguyen_nhan_goc`: chọn trong danh mục ở `phan_bo_loi_test.md`;
   - `cach_sua`;
   - `nguoi_doc`.
2. Câu có `xem_cheo = x` thì người thứ hai xem lại và ghi vào `ket_qua_xem_cheo` (đồng ý / không đồng ý + lý do).
3. Nếu thấy **đáp án sai** (hệ thống đúng): ghi `loi_du_lieu_dap_an`. **Không sửa tập test** (Ch.22, mục 22.2).
4. Lưu đè đúng file, nhớ giữ định dạng CSV UTF-8.

## Prompt cho Claude Code (bước 2: tổng hợp, sau khi nhóm điền xong)

```
G5 bước 2. Nhóm đã điền docs/ch22/loi_P_test.csv (và loi_B1_test.csv nếu có).
1. Kiểm tra: còn câu lỗi nào trống nguyên nhân gốc hay người đọc không; câu xem chéo đã có kết quả chưa. Liệt kê,
   KHÔNG tự điền.
2. Thống kê: bảng nguyên nhân gốc × công đoạn (số câu); tỉ lệ đồng ý khi xem chéo; số câu loi_du_lieu_dap_an.
   Ghi ra docs/ch22/nguyen_nhan_goc_test.md, mỗi số kèm file nguồn.
3. Bảng loại bỏ (22.3): lấy NGUYÊN từ docs/ch21/ket_qua_test.md, chép sang docs/ch22/bang_loai_bo.md. Thêm hai dòng
   ghi chú: "− kiểm tra trích dẫn = RQ3 (bản nháp đầu của P)"; "− re-ranker: không áp dụng (cấu hình chốt Ch.18 không
   có re-ranker)"; "− lọc hiệu lực: không chạy (RQ4 đã lược)". Với A3, ghi số câu thực sự khác P (cột Dùng lại P).
   Nếu có điểm người chấm cho P/B1 thì thêm cột.
4. Chờ nhóm chọn 5–10 câu ví dụ (22.4: 2–3 câu tốt nhờ một thành phần, 2–3 câu thất bại điển hình, 1 câu từ chối
   đúng hoặc sai; không chỉ chọn câu đẹp). Khi tôi gửi danh sách qid thì chạy:
   python finetune/ch22_vi_du.py --tap test --qid <danh sách> --he P B1
   File docs/ch22/vi_du_test.md có phần "Nhận xét" để trống cho nhóm viết.
5. Soạn NHÁP docs/ch22/han_che_nhap.md (nhiệm vụ 22.5): mỗi hạn chế gắn với một số liệu cụ thể (công đoạn lỗi
   chiếm nhiều nhất, nguyên nhân gốc phổ biến, kết quả RQ2/RQ3, cấu hình đã bỏ: B2, RQ4, re-ranker; lỗi "áp dụng
   nhầm Điều" nếu G1 chọn v1). Dòng đầu file: "NHÁP – Claude soạn từ số liệu, nhóm duyệt".
6. python scripts/bam_tep_rieng.py --ghi; git add docs/ch22 docs/ch21/ma_bam_tep_rieng.txt; commit "Ch22: nguyen nhan goc,
   bang loai bo, vi du, nhap han che". Không push.
```
