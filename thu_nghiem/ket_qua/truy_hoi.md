# Baseline truy hồi trên bộ câu hỏi thử

Corpus-v1.0-rc6: 4487 đơn vị → **4056 passage** (Khoản, Điểm, Điều có nội dung riêng; dùng `text_with_context`). Bộ thử: 49 câu, 47 câu có căn cứ (bỏ 2 câu ngoài phạm vi khỏi độ đo truy hồi).

> **Bộ câu hỏi thử chưa được duyệt** (20 câu mẫu của tài liệu + 29 câu Claude soạn). Số liệu chỉ để minh hoạ đường ống và so sánh sơ bộ, **không** dùng cho báo cáo RQ1/RQ2. KTC 95% rộng vì cỡ mẫu nhỏ.

## 1. Baseline truy hồi (Chương 13)

| Hệ thống | R@1 | R@5 | R@10 | MRR@10 | nDCG@10 | R@5 KTC 95% |
|---|---|---|---|---|---|---|
| BM25 | 0.337 | 0.539 | 0.667 | 0.438 | 0.481 | [0.40; 0.68] |
| TF-IDF | 0.266 | 0.496 | 0.560 | 0.369 | 0.411 | [0.35; 0.64] |
| LSA-128 | 0.191 | 0.351 | 0.447 | 0.270 | 0.311 | [0.22; 0.49] |
| RRF(BM25, LSA) | 0.223 | 0.348 | 0.539 | 0.309 | 0.358 | [0.21; 0.48] |

So sánh ghép cặp RRF(BM25, LSA) với BM25 trên R@5: chênh lệch -0.191, p một phía ≈ 1.00.

R@5 của BM25 theo nhóm câu:

| Nhóm | Số câu | R@5 |
|---|---|---|
| nhom_vb = 11 văn bản còn lại (câu mới) | 28 | 0.607 |
| nhom_vb = Luật 91 (20 câu mẫu) | 19 | 0.439 |
| type = che_tai | 6 | 0.500 |
| type = dieu_kien | 6 | 0.833 |
| type = dinh_nghia | 6 | 0.667 |
| type = hanh_vi_cam | 2 | 0.500 |
| type = hieu_luc | 8 | 0.500 |
| type = quyen_nghia_vu | 6 | 0.333 |
| type = so_sanh | 1 | 0.000 |
| type = thoi_han_con_so | 11 | 0.545 |
| type = tong_hop | 1 | 0.333 |
| hops = 1 | 36 | 0.556 |
| hops = 2 | 10 | 0.500 |
| hops = 3 | 1 | 0.333 |

Câu BM25 không tìm thấy căn cứ nào trong top-10: Q001, Q003, Q004, Q006, Q007, Q010, Q012, Q013, T001, T003, T005, T011, T017, T025, T026.

## 2. GraphRAG đính kèm so với BM25 cùng ngân sách (Chương 18)

Tầng 1 = BM25 (kèm mã người dùng nhắc thẳng, Ch.17). Ngữ cảnh = 5 passage tầng 1 + tối đa 3 passage đi 1 bước theo cạnh `THAM_CHIEU`/`QUY_DINH_CHI_TIET` từ 3 hạt giống đầu. Đối chứng: BM25 lấy **đúng bằng** số passage đó.

| Nhóm | Số câu | Passage TB | Phủ căn cứ chính: BM25 → +đồ thị | Phủ căn cứ đầy đủ: BM25 → +đồ thị |
|---|---|---|---|---|
| Tất cả | 47 | 5.66 | 0.582 → 0.560 | 0.497 → 0.522 |
| Cần đồ thị | 9 | 6.67 | 0.593 → 0.481 | 0.430 → 0.559 |
| Không cần đồ thị | 38 | 5.42 | 0.579 → 0.579 | 0.513 → 0.513 |

Đồ thị làm **tăng** độ phủ đầy đủ ở 4 câu, **giảm** ở 1 câu (trung bình 0.66 passage đính kèm/câu).

- Q005: 0.33 → 0.67; đính kèm: L91_2025.D4.K3 (← L91_2025.D14.K1.Pa); L91_2025.D14.K1 (← L91_2025.D14.K3)
- Q008: 0.33 → 1.00; đính kèm: L91_2025.D8.K3 (← L91_2025.D8.K6); L91_2025.D8.K4 (← L91_2025.D8.K6); L91_2025.D8.K5 (← L91_2025.D8.K6)
- T014: 0.67 → 1.00; đính kèm: L91_2025.D21.K1 (← L91_2025.D38.K3); L91_2025.D21.K2 (← L91_2025.D38.K3); L91_2025.D21.K3 (← L91_2025.D38.K3)
- T020: 0.50 → 1.00; đính kèm: ND333_2026.D22.K2 (← ND333_2026.D22.K3); L116_2025.D25.K2.Pb (← ND333_2026.D20.K3)
