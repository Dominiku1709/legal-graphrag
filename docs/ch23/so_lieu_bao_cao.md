# Bảng số liệu cho báo cáo (Ch.23, mục 23.1–23.3)

Claude gom ngày 02/11/2026; nhóm kiểm tra trước khi dùng. Chỉ chép số đã có trong file kết quả, không tính số mới. Không chép câu hỏi hay câu trả lời test.

- Cột "Ngày": ngày file được commit lần đầu vào repo (`git log --diff-filter=A`). Với tệp riêng không lên GitHub (đánh dấu *riêng*) thì là ngày sửa cuối trên máy (mtime).
- Giá trị dùng dấu phẩy thập phân. Khoảng tin cậy trong file nguồn viết bằng dấu chấm; ở đây đổi sang dấu phẩy, không đổi số.
- "Tệp riêng" = bị `.gitignore` chặn, chỉ có mã băm trong `docs/ch21/ma_bam_tep_rieng.txt`.

## Chương 2 – Dữ liệu

| Số liệu | Giá trị | Nguồn (file + khóa/dòng) | Ngày |
|---|---|---|---|
| Số văn bản trong corpus | 16 (Luật 4, Nghị định 11, Thông tư 1; layer chính 6, lịch sử 4, tùy chọn 6) | `docs/ch23/thong_ke_du_lieu.json` → `corpus.so_van_ban`, `corpus.van_ban_theo_loai`, `corpus.van_ban_theo_layer` | 02/11/2026 |
| Số đơn vị trong corpus | 4.487 (chương 57, mục 16, Điều 411, khoản 1.680, điểm 2.323) | `thong_ke_du_lieu.json` → `corpus.so_don_vi`, `corpus.don_vi_theo_level` | 02/11/2026 |
| Số đoạn dùng để truy hồi (chỉ mục F1-D2-s42) | 4.056 (điểm 2.323, khoản 1.680, Điều 53) | `thong_ke_du_lieu.json` → `corpus.so_doan_truy_hoi`, `corpus.so_doan_truy_hoi_theo_level`; khớp `data/index/F1-D2-s42/meta.json` → `info.so_doan` | 02/11/2026 |
| Số đoạn chỉ có câu dẫn | 557 (531 khoản, 26 Điều; 12% corpus) | `docs/ch19/bien_ban_ngu_canh_v2.md`, dòng 7 | 26/10/2026 |
| Số đỉnh đồ thị | 4.594 (Điểm 2.323, Khoản 1.680, Điều 411, KhaiNiem 62, Chương 57, ChuThe 23, Mục 16, VanBan 16, CoQuan 6) | `thong_ke_du_lieu.json` → `do_thi.so_dinh`, `do_thi.dinh_theo_nhan` | 02/11/2026 |
| Số cạnh đồ thị | 10.804 (THUOC 4.487, KE_TIEP 3.452, DE_CAP 1.044, THAM_CHIEU 831, AP_DUNG_CHO 789, QUY_DINH_CHI_TIET 64, DINH_NGHIA 54, UY_QUYEN 47, BAN_HANH 16, HUONG_DAN 11, THAM_CHIEU_VB 4, THAY_THE 4, CAN_CU 1) | `thong_ke_du_lieu.json` → `do_thi.so_canh`, `do_thi.canh_theo_loai` | 02/11/2026 |
| Số câu QA dev | 50 (có căn cứ 48, không có căn cứ 2) | `thong_ke_du_lieu.json` → `qa.dev.so_cau`, `qa.dev.co_can_cu`, `qa.dev.khong_can_cu` | 02/11/2026 |
| Dev: phân bố loại câu | điều kiện 8, chế tài 7, quyền nghĩa vụ 7, định nghĩa 5, hiệu lực 5, so sánh 5, thời hạn/con số 5, hành vi cấm 3, tổng hợp 3, ngoài phạm vi 2 | `thong_ke_du_lieu.json` → `qa.dev.theo_type` | 02/11/2026 |
| Dev: số bước (0/1/2/3) / cần đồ thị / độ khó (dễ/TB/khó) | 2/35/11/2; 11 câu; 11/26/13 | `thong_ke_du_lieu.json` → `qa.dev.theo_hops`, `theo_needs_graph`, `theo_difficulty` | 02/11/2026 |
| Số câu dev dùng chấm truy hồi (Ch.15–16) | 48 | `docs/ch15/bang_chung/README.md`, dòng 8 và 18 | 26/10/2026 |
| Số câu QA test | 177 | `docs/ch21/ket_qua_test.json` → `tom_tat.P.so_cau` | 28/10/2026 |
| Test: câu có căn cứ / ngoài phạm vi | 168 / 9 | `docs/ch21/ket_qua_test.json` → `tom_tat.P.co_can_cu`, `tom_tat.P.ngoai_pham_vi` | 28/10/2026 |
| Test: nhóm mục tiêu (cần đồ thị) | 67 | `docs/ch21/ket_qua_test.json` → `tom_tat.P.nhom_muc_tieu` | 28/10/2026 |
| Test: duyệt bộ câu hỏi (giữ / sửa / loại) | 145 / 12 / 0 trên 177; 20 câu đã duyệt từ trước | `docs/ch21/duyet_test_tom_tat.json` → `giu`, `sua`, `loai`, `da_duyet_truoc` | 28/10/2026 |
| Test: số câu sửa căn cứ chính | 1 (Q038) | `docs/ch21/duyet_test_tom_tat.json` → `sua_theo_truong.gold`, `sua_can_cu_chinh` | 28/10/2026 |
| Test: số câu / có căn cứ / không có căn cứ | 177 / 168 / 9 (khớp `ket_qua_test.json`) | `thong_ke_du_lieu.json` → `qa.test.so_cau`, `co_can_cu`, `khong_can_cu` | 02/11/2026 |
| Test: phân bố loại câu | điều kiện 30, chế tài 26, quyền nghĩa vụ 26, thời hạn/con số 18, định nghĩa 17, hiệu lực 17, so sánh 15, hành vi cấm 10, tổng hợp 9, ngoài phạm vi 9 | `thong_ke_du_lieu.json` → `qa.test.theo_type` | 02/11/2026 |
| Test: số bước (0/1/2/3/4) / cần đồ thị / độ khó (dễ/TB/khó) | 9/111/49/7/1; 38 câu; 50/80/47 | `thong_ke_du_lieu.json` → `qa.test.theo_hops`, `theo_needs_graph`, `theo_difficulty` | 02/11/2026 |
| Số cặp huấn luyện PhoBERT (F1-D2-s42) | 10.800 | `finetune/models/F1-D2-s42/train_log.json` → `n_train` (*riêng*) | 25/10/2026 |

## Chương 3 – Phương pháp (cấu hình chốt)

| Số liệu | Giá trị | Nguồn | Ngày |
|---|---|---|---|
| BM25 k1 / b | 0,9 / 0,3 (chọn theo R@5 dev, hòa: nDCG@10) | `finetune/ket_qua/bm25_tham_so.json` → `k1`, `b`, `chon_theo`; `docs/ch18/chot_cau_hinh.md`, dòng 5 | 26/10/2026 |
| RRF k / n / w | 10 / 50 / 2 | `finetune/ket_qua/ch16/chon_rrf.json` → `chon.k`, `chon.n`, `chon.w` | 26/10/2026 |
| RRF trên dev: R@5 / nDCG@10 | 0,7917 / 0,6779 | `finetune/ket_qua/ch16/chon_rrf.json` → `chon.R@5`, `chon.nDCG@10` | 26/10/2026 |
| Bi-encoder F1-D2-s42 trên dev: R@5 | 0,7222 | `finetune/ket_qua/ch16/chon_rrf.json` → `cac_buoc[2]` | 26/10/2026 |
| Re-ranker | không dùng (quy tắc (c) Ch.16 không đạt) | `docs/ch18/chot_cau_hinh.md`, dòng 6 | 26/10/2026 |
| GraphRAG m / n_seed / e | 5 / 3 / 3; cạnh THAM_CHIEU + QUY_DINH_CHI_TIET, chiều ra | `docs/ch18/chot_cau_hinh.md`, dòng 7 | 26/10/2026 |
| Mô hình PhoBERT chính thức | F1-D2-s42 (V2, 10/10/2026); 3 epoch, batch 32, lr 2e-5, 6,0 phút trên Tesla T4, 5,47 GB GPU | `finetune/models/F1-D2-s42/train_log.json` → `epochs`, `batch`, `lr`, `phut`, `gpu`, `gpu_gb` (*riêng*) | 25/10/2026 |
| F1-D2-s42 dev MRR@10 (cặp) / accuracy@1 | 0,5329 / 0,4036 | `train_log.json` → `dev.dev_cosine_...`; `docs/ch15/bang_chung/README.md`, dòng 17 | 25/10/2026 |
| LLM | Qwen3.5-4B qua Ollama, temperature 0, seed 42, num_ctx 8192 | `CLAUDE.md`, dòng 13; `data/runs/e2e_P_test.meta.json` → `model`, `llm_seed` (*riêng*) | 26/10/2026 |
| Prompt / ngữ cảnh / trích nguyên văn | prompt v2 (SHA-1 hệ thống `b1907aa72cee`), ngữ cảnh v1, trích v2 | `data/runs/e2e_P_test.meta.json` → `prompt_version`, `ngu_canh_version`, `trich_version`, `sha_system` (*riêng*); `docs/ch19/bien_ban_ngu_canh_v2.md`, mục 6 | 28/10/2026 |
| Ch.19 (dev, prompt v2, ngữ cảnh v1): câu có lỗi E1–E8 trước / sau kiểm tra | 8/50 / 0/50 | `finetune/ket_qua/ch19/danh_gia_v2_qwen4b.md`, bảng 1 | 26/10/2026 |
| Ch.19 dev: độ chính xác trích dẫn trước / sau | 0,498 / 0,513 | `danh_gia_v2_qwen4b.md`, bảng 3 | 26/10/2026 |
| Ch.19 dev: sinh lại / dự phòng | 8/50 / 5/50 | `danh_gia_v2_qwen4b.md`, bảng 2 | 26/10/2026 |
| Ch.19 dev: token vào / ra trung bình; thời gian | 1365 / 210 token; 14,6 s/câu | `danh_gia_v2_qwen4b.md`, dòng gần cuối | 26/10/2026 |
| Quyết định ngữ cảnh G1: độ chính xác trích dẫn v2 / v1 (ngưỡng ≥ 0,49) | 0,4833 / 0,5128 → không đạt, giữ ngữ cảnh v1 | `docs/ch19/quyet_dinh_v2_tu_dong.json` → `tieu_chi[2]`; `bien_ban_ngu_canh_v2.md`, mục 6 | 26/10/2026 |
| Quyết định G1: từ chối nhầm v2 / v1 | 3/48 / 2/48 | `quyet_dinh_v2_tu_dong.json` → `tieu_chi[1]` | 26/10/2026 |
| Quyết định G1: số câu dev có kết quả khác giữa v1, v2 | 38 | `quyet_dinh_v2_tu_dong.json` → `so_cau_khac` | 26/10/2026 |
| Phiên bản Ollama: NB9 / NB9c / NB10 | 0.40.6 / 0.40.11 / 0.40.12 | `bien_ban_ngu_canh_v2.md`, mục 6; `data/runs/moi_truong_nb10.txt`, dòng 1 | 26/10 và 28/10/2026 |

## Chương 4 – Kết quả

### RQ1 – truy hồi (NB3, test, chấm lại sau duyệt; 168 câu có căn cứ)

| Số liệu | Giá trị | Nguồn | Ngày |
|---|---|---|---|
| F1-D2-s42: R@5 [KTC 95%] / MRR@10 / nDCG@10 | 0,7569 [0,6999; 0,8165] / 0,6699 / 0,6807 | `docs/ch15/rq1_sau_duyet_test.json` → `he.F1-D2-s42.sau_duyet`, `ktc95_R@5_sau_duyet` | 28/10/2026 |
| RRF(B1,F1-D2-s42): R@5 [KTC] / MRR@10 / nDCG@10 | 0,7093 [0,6443; 0,7723] / 0,6392 / 0,6359 | cùng file → `he.RRF(B1,F1-D2-s42)` | 28/10/2026 |
| B1 (BM25): R@5 [KTC] / MRR@10 / nDCG@10 | 0,4995 [0,4246; 0,5724] / 0,4107 / 0,4199 | cùng file → `he.B1` | 28/10/2026 |
| M0 (PhoBERT chưa fine-tune): R@5 / MRR@10 / nDCG@10 | 0,3110 / 0,2856 / 0,2895 | `docs/ch15/rq1_sau_duyet_test.md`, bảng 1 dòng M0 | 28/10/2026 |
| M2 (đối chứng e5): R@5 / MRR@10 / nDCG@10 | 0,6473 / 0,5682 / 0,5810 | `rq1_sau_duyet_test.md`, dòng M2 | 28/10/2026 |
| F1-D2-s42 − M0: ΔR@5 / ΔMRR@10 / ΔnDCG@10 (p) | 0,4459 / 0,3843 / 0,3912 (p 0,0000) | `rq1_sau_duyet_test.json` → `so_sanh."F1-D2-s42 vs M0"` | 28/10/2026 |
| F1-D2-s42 − M2: ΔR@5 (p) / ΔMRR@10 (p) / ΔnDCG@10 (p) | 0,1096 (0,0035) / 0,1017 (0,0030) / 0,0997 (0,0010) | `so_sanh."F1-D2-s42 vs M2"` | 28/10/2026 |
| F1-D2-s42 − B1: ΔR@5 / ΔMRR@10 / ΔnDCG@10 (p) | 0,2574 / 0,2592 / 0,2608 (p 0,0000) | `so_sanh."F1-D2-s42 vs B1"` | 28/10/2026 |
| RRF(B1,F1-D2-s42) − RRF(B1,M2): ΔR@5 (p) | 0,0704 (0,0050) | `rq1_sau_duyet_test.md`, bảng 2 | 28/10/2026 |
| Mô hình có R@5 test cao nhất trong ma trận | F3-D2-s42: 0,8125 (không phải mô hình đã chọn theo dev) | `rq1_sau_duyet_test.md`, dòng F3-D2-s42 | 28/10/2026 |

### Tầng 1 trong hệ hoàn chỉnh (NB10, test)

| Số liệu | Giá trị | Nguồn | Ngày |
|---|---|---|---|
| P: tầng 1 R@5 / R@10 / MRR@10 | 0,8041 / 0,8695 / 0,7024 | `docs/ch21/ket_qua_test.json` → `tom_tat.P.tang1_R@5`, `tang1_R@10`, `tang1_MRR@10` | 28/10/2026 |
| A3 (chỉ NFC): tầng 1 R@5 / R@10 / MRR@10 | 0,7939 / 0,8572 / 0,7006 | `docs/ch21/ket_qua_test.md`, bảng tóm tắt, cột A3 | 28/10/2026 |

### RQ2 – P (GraphRAG) so với B1 (cùng ngân sách)

| Số liệu | Giá trị | Nguồn | Ngày |
|---|---|---|---|
| Phủ đầy đủ P / B1 (168 câu) | 0,8008 / 0,7839 | `ket_qua_test.json` → `tom_tat.P.phu_day_du`, `tom_tat.B1.phu_day_du` | 28/10/2026 |
| Phủ đầy đủ nhóm mục tiêu P / B1 (67 câu) | 0,7194 [0,6398; 0,7935] / 0,6995 [0,6214; 0,7781] | `tom_tat.*.phu_day_du_muc_tieu`, `ktc_phu_day_du_muc_tieu` | 28/10/2026 |
| Chênh P − B1, nhóm mục tiêu, phủ đầy đủ | 0,0199 [−0,0149; 0,0597], p 0,1505, thắng/thua/hòa 5/2/60 | `ket_qua_test.json` → `rq2."nhom_muc_tieu\|phu_day_du"` | 28/10/2026 |
| Chênh P − B1, tất cả, phủ đầy đủ | 0,0169 [−0,001; 0,0367], p 0,0365, 7/2/159 | `rq2."tat_ca\|phu_day_du"` | 28/10/2026 |
| Chênh P − B1, tất cả, phủ chính | 0,0119 [−0,003; 0,0327], p 0,13, 3/1/164 | `rq2."tat_ca\|phu_chinh"` | 28/10/2026 |
| Chênh P − B1, trích dẫn R | −0,006 [−0,0268; 0,0149], p 0,7425, 2/3/163 | `rq2."tat_ca\|trich_dan_R"` | 28/10/2026 |
| Chênh P − B1, trích dẫn P | −0,0073 [−0,0213; 0,0056], p 0,849, 8/11/149 | `rq2."tat_ca\|trich_dan_P"` | 28/10/2026 |
| B1 dùng lại nguyên kết quả P | 133/177 | `ket_qua_test.md`, bảng loại bỏ, cột "Dùng lại P" | 28/10/2026 |

### RQ3 – kiểm tra trích dẫn (P: bản nháp đầu so với bản cuối)

| Số liệu | Giá trị | Nguồn | Ngày |
|---|---|---|---|
| Câu có lỗi E1–E8: nháp / cuối | 39/177 / 0/177; McNemar b = 39, c = 0, p = 0,0 | `ket_qua_test.json` → `rq3.cau_co_loi_nhap`, `cau_co_loi_cuoi`, `mcnemar_*` | 28/10/2026 |
| Lỗi nháp theo loại E1/E2/E3/E4/E5/E6/E7/E8 | 3/1/0/7/22/9/4/0 | `tom_tat.P.loi_nhap_theo_loai` | 28/10/2026 |
| Độ chính xác trích dẫn, cuối − nháp | 0,0105 [−0,0153; 0,0342], p 0,2005, 16/11/141 | `rq3.trich_dan_P_cuoi_tru_nhap` | 28/10/2026 |
| P: độ chính xác / độ phủ trích dẫn (cuối) | 0,5481 [0,4887; 0,6081] / 0,7684 [0,7093; 0,8254] | `tom_tat.P.trich_dan_P`, `ktc_trich_dan_P`, `trich_dan_R`, `ktc_trich_dan_R` | 28/10/2026 |
| P: sinh lại / dự phòng | 39 / 15 | `tom_tat.P.sinh_lai`, `du_phong` | 28/10/2026 |
| P: từ chối đúng / từ chối nhầm | 6/9 / 6/168 | `tom_tat.P.tu_choi_dung`, `tu_choi_nham` | 28/10/2026 |

### Bảng loại bỏ (Ch.22, mục 22.3) – chênh hệ − P, KTC 95%

| Cấu hình | Phủ đầy đủ | Trích dẫn P | Dùng lại P | Nguồn | Ngày |
|---|---|---|---|---|---|
| − đồ thị (B1) | −0,0169 [−0,0367; 0,001] | 0,0073 [−0,0056; 0,0213] | 133 | `docs/ch21/ket_qua_test.md`, bảng loại bỏ (chép nguyên: `docs/ch22/bang_loai_bo.md`, mục 1) | 28/10/2026 |
| − BM25 (A1) | −0,0525 [−0,0912; −0,0174] | −0,0073 [−0,0584; 0,0424] | 0 | như trên | 28/10/2026 |
| − fine-tune (A2, M2 e5) | −0,1216 [−0,1819; −0,0599] | −0,0606 [−0,1186; −0,0008] | 0 | như trên | 28/10/2026 |
| − tiền xử lý câu hỏi (A3) | 0,0 [0,0; 0,0] | 0,0006 [−0,0026; 0,0046] | 159 | như trên; `ket_qua_test.json` → `loai_bo.A3` | 28/10/2026 |
| − BM25 − đồ thị (B1v) | −0,0564 [−0,0971; −0,0181] | −0,0107 [−0,0615; 0,0399] | 0 | như trên | 28/10/2026 |
| − toàn bộ truy hồi (B0) | – | −0,5481 [−0,6081; −0,4887] | 0 | như trên | 28/10/2026 |

| Số liệu | Giá trị | Nguồn | Ngày |
|---|---|---|---|
| A3: câu có câu trả lời khác P / ngữ cảnh khác P | 10 / 0 (trong 18 câu không dùng lại P) | `docs/ch22/bang_loai_bo.md`, mục 2 | 02/11/2026 |
| − re-ranker / − lọc hiệu lực | không áp dụng / không chạy (RQ4 đã lược) | `docs/ch22/bang_loai_bo.md`, mục 2 | 02/11/2026 |

### Chấm câu trả lời (100 câu × P, B1 = 200 phiếu)

Ghi chú bắt buộc: **Claude chấm, nhóm không sửa; kappa không đo được.** Tỷ lệ phiếu bị sửa của hai người duyệt = 0,0 và 0,0. Mọi kappa = 1,0 do người duyệt giữ nguyên điểm Claude, nên không phản ánh độ tin cậy giữa hai người chấm độc lập (`docs/ch21/ke_hoach_cham_claude.md`, mục 4).

| Tiêu chí | TB P | TB B1 | Chênh P − B1 [KTC 95%] | Nguồn | Ngày |
|---|---|---|---|---|---|
| Đúng nội dung | 1,63 | 1,64 | −0,01 [−0,05; 0,03] | `docs/ch21/phieu_cham_ket_qua_duyet.json` → `dung_noi_dung` (*riêng*) | 30/10/2026 |
| Giữ điều kiện | 1,46 | 1,48 | −0,02 [−0,06; 0,02] | → `giu_dieu_kien` | 30/10/2026 |
| Trích dẫn hỗ trợ | 1,67 | 1,66 | 0,01 [−0,02; 0,04] | → `trich_dan_ho_tro` | 30/10/2026 |
| Trả lời đúng trọng tâm | 1,71 | 1,74 | −0,03 [−0,08; 0,02] | → `tra_loi_dung_trong_tam` | 30/10/2026 |
| Tỷ lệ phiếu bị sửa (người 1 / người 2) | 0,0 / 0,0 | | | → `ty_le_phieu_sua_nguoi_1`, `ty_le_phieu_sua_nguoi_2` | 30/10/2026 |

### Chi phí và thời gian

| Số liệu | Giá trị | Nguồn | Ngày |
|---|---|---|---|
| Thời gian trả lời P: trung bình / p95 | 14,19 s / 29,67 s | `ket_qua_test.json` → `tom_tat.P.giay_tb`, `giay_p95` | 28/10/2026 |
| Thời gian trung bình B1 / B1v / A1 / A2 / A3 / B0 | 13,93 / 14,0 / 13,75 / 13,6 / 14,16 / 13,54 s | `ket_qua_test.md`, dòng `giay_tb` | 28/10/2026 |
| Phiên NB10 (7 hệ, chạy nối tiếp) | bắt đầu 2026-10-28 09:27:43; P xong 10:09:43; B0 (hệ cuối) xong 13:07:47 | `data/runs/e2e_P_test.meta.json`, `e2e_B0_test.meta.json` → `bat_dau`, `ket_thuc` (*riêng*) | 28/10/2026 |
| Phần cứng NB10 | Tesla T4, 15.360 MiB (2 GPU được liệt kê) | `data/runs/moi_truong_nb10.txt`, dòng 4–6 | 28/10/2026 |
| Huấn luyện F1-D2-s42 | 6,0 phút, Tesla T4 | `train_log.json` → `phut`, `gpu` (*riêng*) | 25/10/2026 |
| Token test P: tổng vào / ra; TB mỗi câu; số lần gọi LLM | 252.077 / 34.186; 1.424,2 / 193,1; 216 lần cho 177 câu | `thong_ke_du_lieu.json` → `token_test.P` | 02/11/2026 |
| Token test B1: tổng vào / ra; TB mỗi câu | 246.091 / 33.436; 1.390,3 / 188,9 (133 câu chép từ P) | `token_test.B1` | 02/11/2026 |
| Token test B1v / A1 / A2: TB vào mỗi câu | 1.373,4 / 1.350,8 / 1.560,3 | `token_test.B1v`, `token_test.A1`, `token_test.A2` (tb_in_tok_moi_cau) | 02/11/2026 |
| Token test A3: TB vào / ra mỗi câu | 1.417,1 / 192,5 (159 câu chép từ P) | `token_test.A3` | 02/11/2026 |
| Token test B0 (hỏi thẳng LLM): TB vào / ra mỗi câu | 895,4 / 230,3 | `token_test.B0` | 02/11/2026 |
| Ghi chú token | Câu `dung_lai_tu_P` chép nguyên dòng của P, nên token B1, A3 gồm cả token của các câu đó (không gọi LLM lại) | `thong_ke_du_lieu.json` → `ghi_chu_token` | 02/11/2026 |
| Chi phí GPU / tiền | CHƯA CÓ – cần nhóm đo trên máy demo (Ch.20) | – | – |
| Thời gian trên máy demo | CHƯA CÓ – cần nhóm đo trên máy demo (Ch.20) | – | – |

## Chương 5 – Thảo luận

### Phân bố công đoạn lỗi (177 câu mỗi hệ)

| Công đoạn | P | B1 | Nguồn | Ngày |
|---|---|---|---|---|
| ngoai_pham_vi_khong_tu_choi | 3 (2%) | 4 (2%) | `docs/ch22/phan_bo_loi_test.md`, bảng 1 | 30/10/2026 |
| tu_choi_nham | 6 (3%) | 6 (3%) | như trên | 30/10/2026 |
| truy_hoi_tang1 | 8 (5%) | 8 (5%) | như trên | 30/10/2026 |
| xep_hang | 27 (15%) | 28 (16%) | như trên | 30/10/2026 |
| do_thi | 4 (2%) | 4 (2%) | như trên | 30/10/2026 |
| sinh_tra_loi | 8 (5%) | 6 (3%) | như trên | 30/10/2026 |
| trich_dan | 65 (37%) | 65 (37%) | như trên | 30/10/2026 |
| dat_tu_dong | 56 (32%) | 56 (32%) | như trên | 30/10/2026 |
| Số câu đổi công đoạn giữa B1 và P | 12 | | `phan_bo_loi_test.md`, mục 2 | 30/10/2026 |

### Nguyên nhân gốc – hệ P (127 câu)

Ghi chú bắt buộc: **Claude đề xuất, nhóm chấp nhận.** Không có ghi nhận duyệt từng câu, không có xem chéo mù, không đo mức khớp.

| Nguyên nhân gốc | Số câu | Nguồn | Ngày |
|---|---|---|---|
| tu_vung_khac_tu | 13 | `docs/ch22/nguyen_nhan_goc_test.md`, mục 1 | 02/11/2026 |
| sinh_bo_dieu_kien_sai_so | 12 | như trên | 02/11/2026 |
| doan_ngan_trung_tu_khoa | 10 | như trên | 02/11/2026 |
| can_cu_o_dieu_khac | 6 | như trên | 02/11/2026 |
| cau_nhieu_y | 6 | như trên | 02/11/2026 |
| ngoai_pham_vi_chua_tu_chung | 3 | như trên | 02/11/2026 |
| loi_du_lieu_dap_an (Claude nghi ngờ, chưa kiểm chứng: Q039, Q142) | 2 | như trên, mục 3 | 02/11/2026 |
| can_cu_ngoai_corpus | 0 | như trên | 02/11/2026 |
| khac (tổng) | 75 | như trên | 02/11/2026 |
| khac – trích thừa / trích không hỗ trợ ý | 53 | như trên, mục 2 (phân nhóm thêm sau khi đọc dữ liệu) | 02/11/2026 |
| khac – ngữ cảnh thiếu mục con | 10 | như trên | 02/11/2026 |
| khac – từ chối đúng | 6 | như trên | 02/11/2026 |
| khac – thiếu căn cứ phụ, câu trả lời đủ ý | 4 | như trên | 02/11/2026 |
| khac – lỗi độ đo / quy công đoạn | 2 | như trên | 02/11/2026 |

## Số xuất hiện ở hai nơi mà khác nhau

1. **Số câu dev: 48 và 50 (đã giải thích, không mâu thuẫn).** `data/qa/qa_dev.jsonl` có 50 câu: 48 câu có `gold`, 2 câu `gold` rỗng (loại `ngoai_pham_vi`) (`thong_ke_du_lieu.json` → `qa.dev`).
   - **48** là số câu dùng để chấm truy hồi. Code chấm truy hồi chỉ lấy câu có gold: `src/evaluate_retrieval.py` dòng 46 (`if q["gold"] and ...`). Các file dùng số này: `finetune/ket_qua/ch16/rrf_dev.md` dòng 1 ("DEV (48 cau co can cu)"), `docs/ch15/bang_chung/README.md` dòng 8 và 18.
   - **50** là toàn bộ dev, dùng ở Ch.19 vì phải chấm cả câu từ chối: `finetune/ket_qua/ch19/danh_gia_v2_qwen4b.md` dòng 3 ("50 câu dev"). Trong file đó, "từ chối nhầm 2/48" là trên 48 câu có căn cứ, "từ chối đúng 1/2" là trên 2 câu ngoài phạm vi.
   - Báo cáo nên viết: "dev 50 câu, trong đó 48 câu có căn cứ (dùng cho chỉ số truy hồi)".
2. **R@5 trên test của truy hồi chọn: 0,7093 (RQ1) và 0,8041 (Ch.21).** `rq1_sau_duyet_test.json` ghi RRF(B1,F1-D2-s42) = 0,7093. `ket_qua_test.json` → `tom_tat.P.tang1_R@5` = 0,8041. Đây là hai cấu hình khác nhau: NB3 dùng B1 của Ch.15, còn Ch.21 dùng BM25 k1 0,9, b 0,3, có tiền xử lý câu hỏi và đầu vào `text_truy_hoi` (`docs/ch18/chot_cau_hinh.md`). Báo cáo phải ghi rõ số nào thuộc cấu hình nào.
3. **Bi-encoder đơn so với RRF: thứ tự trên dev và test ngược nhau.** Trên dev, RRF 0,7917 > F1-D2-s42 0,7222 (`chon_rrf.json`). Trên test RQ1, F1-D2-s42 0,7569 > RRF(B1,F1-D2-s42) 0,7093 (`rq1_sau_duyet_test.json`). Hai số không mâu thuẫn, nhưng phải giải thích trong thảo luận.
4. **Phiên bản Ollama khác nhau giữa các lần chạy:** NB9 0.40.6, NB9c 0.40.11 (`bien_ban_ngu_canh_v2.md`, mục 6), NB10 0.40.12 (`data/runs/moi_truong_nb10.txt`). Số Ch.19 (dev) và Ch.21 (test) không chạy cùng phiên bản.
5. **File được nhắc tới nhưng không có trong repo.** `git log --all` không có commit nào chứa các file sau (kiểm tra 02/11/2026):
   - `finetune/ket_qua/ch18/chon_graphrag.json`, được nhắc trong `docs/ch18/chot_cau_hinh.md`;
   - `docs/ch16/quy_tac_chon.md`, được nhắc trong `finetune/ket_qua/ch16/chon_rrf.json`;
   - `docs/ch18/quy_tac_chon.md`, `finetune/ket_qua/ch18/graphrag_dev.json` và `graphrag_dev.md`, được nhắc trong `finetune/ch18_graphrag_dev.py` dòng 4 và 9.

   Những gì đang có trong repo:
   - **RRF:** kết quả lưới và các bước áp quy tắc chọn có trong `finetune/ket_qua/ch16/rrf_dev.md` (mục "Ap quy tac chon") và `chon_rrf.json` → `cac_buoc`. Ví dụ ngưỡng 0,0208, chênh +0,0903 so với mặc định.
   - **GraphRAG:** cách áp quy tắc nằm trong code `finetune/ch18_graphrag_dev.py` dòng 124–150. Lưới n ∈ {1, 3, 5}, e ∈ {2, 3, 5}, cạnh a/b/c (dòng 28–30). Chọn cấu hình có phủ đầy đủ nhóm mục tiêu cao nhất, nhưng giữ mặc định (3, 3, b) nếu hơn không quá 1/số câu mục tiêu.
   - **Cấu hình đã dùng** (m 5, e 3, n_seed 3) có trong `docs/ch18/chot_cau_hinh.md` dòng 7 và `finetune/ket_qua/ch19/sinh_v2_qwen4b.meta.json` → `cau_hinh`.

   Hiện **không có file kết quả** nào ghi số liệu lưới GraphRAG trên dev (điểm từng cấu hình, các bước chọn). Mình không tạo lại các file này từ trí nhớ; nhóm cần tìm bản gốc (output NB/máy đã chạy) hoặc ghi rõ trong báo cáo là thiếu.
