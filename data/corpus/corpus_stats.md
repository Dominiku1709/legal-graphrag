# Thống kê corpus

Corpus chính thức = **một** file `data/corpus/units.jsonl` (mỗi dòng một đơn vị, của mọi văn bản) + `data/corpus/documents.json` (mỗi văn bản một mục).

| Văn bản | Lớp | Chương | Mục | Điều | Khoản | Điểm | TB số từ/đoạn | Max số từ |
|---|---|---|---|---|---|---|---|---|
| L91_2025 | chinh | 5 | 2 | 39 | 170 | 119 | 70.9 | 162 |
| L116_2025 | chinh | 8 | 0 | 45 | 207 | 282 | 73.6 | 177 |
| ND356_2025 | chinh | 5 | 0 | 42 | 195 | 182 | 74.9 | 273 |
| ND330_2026 | chinh | 4 | 6 | 82 | 344 | 910 | 76.0 | 277 |
| ND333_2026 | chinh | 6 | 0 | 32 | 150 | 221 | 83.0 | 343 |
| ND331_2026 | chinh | 6 | 0 | 40 | 149 | 171 | 72.0 | 325 |
| ND332_2026 | tuy_chon | 4 | 0 | 22 | 82 | 80 | 78.7 | 296 |
| ND329_2026 | tuy_chon | 4 | 0 | 21 | 96 | 89 | 84.4 | 329 |
| ND341_2026 | tuy_chon | 5 | 0 | 19 | 46 | 45 | 81.7 | 289 |
| ND343_2026 | tuy_chon | 5 | 8 | 50 | 163 | 135 | 67.5 | 176 |
| ND327_2026 | tuy_chon | 5 | 0 | 16 | 76 | 89 | 181.5 | 390 |
| TT47_2026 | tuy_chon | 0 | 0 | 3 | 2 | 0 | 71.5 | 99 |

Tổng số đơn vị: 4487 (của 12 văn bản có toàn văn)
Số lỗi: 0

Văn bản chỉ có metadata trong documents.json (không có đơn vị): L24_2018 (lich_su, het_hieu_luc), L86_2015 (lich_su, het_hieu_luc), ND13_2023 (lich_su, het_hieu_luc), ND142_2016 (lich_su, het_hieu_luc)

## Đoạn dài so với giới hạn PhoBERT (256 token)

Tính trên `text_with_context` của Khoản/Điểm, là chuỗi đưa vào mô hình truy hồi. "Từ" = âm tiết (tách theo dấu cách); số token PhoBERT sau tách từ thường ít hơn số âm tiết, nhưng dấu câu và từ hiếm làm tăng lại (ước lượng chi tiết: `thu_nghiem/ket_qua/token.md`). **Chưa sửa corpus**; xử lý ở Chương 15.

| Văn bản | Số đoạn | TB từ | TB từ nội dung | TB từ tiền tố ngữ cảnh | Max | > 256 từ | > 320 từ |
|---|---|---|---|---|---|---|---|
| L116_2025 | 489 | 73.6 | 36.3 | 37.3 | 177 | 0 | 0 |
| L91_2025 | 289 | 70.9 | 37.9 | 33.0 | 162 | 0 | 0 |
| ND327_2026 | 165 | 181.5 | 48.9 | 132.6 | 390 | 60 | 5 |
| ND329_2026 | 185 | 84.4 | 47.3 | 37.1 | 329 | 1 | 1 |
| ND330_2026 | 1254 | 76.0 | 33.4 | 42.6 | 277 | 1 | 0 |
| ND331_2026 | 320 | 72.0 | 37.2 | 34.8 | 325 | 2 | 1 |
| ND332_2026 | 162 | 78.7 | 42.3 | 36.4 | 296 | 2 | 0 |
| ND333_2026 | 371 | 83.0 | 41.1 | 41.8 | 343 | 1 | 1 |
| ND341_2026 | 91 | 81.7 | 47.0 | 34.7 | 289 | 1 | 0 |
| ND343_2026 | 298 | 67.5 | 36.5 | 31.0 | 176 | 0 | 0 |
| ND356_2025 | 377 | 74.9 | 36.9 | 38.0 | 273 | 1 | 0 |
| TT47_2026 | 2 | 71.5 | 58.5 | 13.0 | 99 | 0 | 0 |

Đơn vị > 320 từ (8): `ND327_2026.D7.K2.Ph` 390 từ (nội dung 117, tiền tố 273); `ND333_2026.D19.K3.Pa` 343 từ (nội dung 286, tiền tố 57); `ND327_2026.D7.K1.Pdd` 343 từ (nội dung 75, tiền tố 268); `ND327_2026.D7.K1.Pe` 340 từ (nội dung 72, tiền tố 268); `ND329_2026.D16.K2.Pb` 329 từ (nội dung 247, tiền tố 82); `ND327_2026.D7.K8` 329 từ (nội dung 114, tiền tố 215); `ND331_2026.D31.K2.Pc` 325 từ (nội dung 296, tiền tố 29); `ND327_2026.D7.K2.Pg` 325 từ (nội dung 52, tiền tố 273).

Nhận xét: ở 5/8 đơn vị trên, **tiền tố ngữ cảnh dài hơn chính nội dung** (NĐ 327 Điều 7: tên Điều và câu dẫn cấp Điều đều dài, lặp lại ở mọi Khoản/Điểm của Điều đó); các đơn vị còn lại dài do nội dung. Vì tiền tố đứng trước, nếu mã hoá rồi cắt phần đuôi thì mất chính nội dung đơn vị. Chương 15 nên: (a) rút gọn tiền tố (giữ tên văn bản + số Điều + tên Điều, cắt câu dẫn dài) hoặc đặt nội dung lên trước; hoặc (b) cửa sổ trượt 256 token, chồng 64 token, điểm đoạn = max các cửa sổ.

## Lỗi

Không có lỗi.