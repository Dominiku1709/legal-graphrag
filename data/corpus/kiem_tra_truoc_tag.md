# Kiểm tra trước khi gắn tag `corpus-v1.0`

Chạy: `python src/kiem_tra_truoc_tag.py corpus-v1.0` (gan_tag_corpus.sh gọi script này). Danh sách theo mục kiểm tra phát hành của tài liệu (hướng dẫn bước 1.2 mục 11, Chương 7 mục 7.12) và Chương 6.

**Kết luận: CHƯA ĐỦ ĐIỀU KIỆN GẮN TAG**

| Nhóm | Hạng mục | Kết quả | Chi tiết |
|---|---|---|---|
| Tự động | 1. File gốc không bị sửa (checksum.py --verify) | ☑ ĐẠT | 25 file OK |
| Tự động | 2. documents.json: không [LOI], quan hệ khai báo hai chiều | ☑ ĐẠT | 0 [LOI] |
| Tự động | 3. Kiểm tra tự động: validate 0 lỗi + kiem_tra_ban_giao.py ĐẠT | ☑ ĐẠT | validate: 0 lỗi; kiem_tra_ban_giao: ĐẠT |
| Tự động | 4. Chương 6: mọi văn bản PDF quét đã đối chiếu, không còn chỗ chưa soát | ☑ ĐẠT | 12 văn bản đã đối chiếu |
| Người làm | 5. Kiểm tra thủ công chéo (review_sheet.csv): đủ, 0 lỗi nghiêm trọng, lỗi nhẹ < 2%, không tự kiểm | ☐ CHƯA | 0/117 dòng đã điền; nghiêm trọng 0; nhẹ 0 (0.0%); tự kiểm văn bản mình tải: 0 |
| Người làm | 6. Hiệu lực xác nhận trên 2 nguồn (bảng kiểm kê) | ☐ CHƯA | thiếu nguồn 2: 12 văn bản |
| Người làm | 7. Chương 6: thành viên nhóm ký biên bản và xác nhận các dòng sửa | ☐ CHƯA | biên bản chưa ký: 12; dòng sửa chưa có người nhóm xác nhận: 4 |
| Người làm | 8. CHANGELOG.md có mục cho tag `corpus-v1.0` | ☐ CHƯA | chưa có mục |

Không kiểm được bằng máy: GVHD đã xem `corpus_stats.md` và `review_sheet.csv` (ghi vào CHANGELOG khi có).

