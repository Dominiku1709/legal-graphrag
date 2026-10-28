# Kế hoạch đánh giá chính thức – Chương 21 (Claude soạn nháp, nhóm và GVHD đã duyệt)

Soạn nháp: Claude, 26/10/2026; danh sách hệ nhóm chốt 26/10/2026, theo tài liệu hướng dẫn Chương 21 (mục 21.1–21.7). Nhóm điền và chốt các mục còn trống ngày 28/10/2026.
Kế hoạch phải được cả nhóm và GVHD duyệt, commit lên Git **trước** khi chạy tập test. Script `finetune/ch21_chay.py --tap test` từ chối chạy nếu file này chưa có dòng `DA DUYET:` ở cuối.

## 1. Nguyên tắc (mục 21.1)

1. Chốt trước, chạy sau: hệ thống, độ đo, kiểm định ghi ở đây; không thêm cấu hình sau khi thấy kết quả test.
2. Tập test chạy **một lần** cho mọi hệ, cùng ngày, cùng corpus, cùng mô hình LLM.
3. Mỗi so sánh cho một RQ chỉ khác **một yếu tố**.
4. Lưu mọi thứ: file kết quả từng câu `data/runs/e2e_<hệ>_test.jsonl` + `.meta.json` (commit hash, phiên bản prompt/ngữ cảnh, tham số LLM), mã băm `docs/ch21/ma_bam_chot.txt`, log Kaggle.

## 2. Điều kiện trước khi chạy test

| # | Việc | Trạng thái |
|---|---|---|
| 1 | Quyết định ngữ cảnh v1/v2 cho `answer_gen.py` theo quy tắc `docs/ch19/bien_ban_ngu_canh_v2.md` (chạy NB9c trên dev) | Xong 26/10: ngữ cảnh **v1**, trích nguyên văn **v2** (NB9c không đạt tiêu chí 3; biên bản mục 6) |
| 2 | Xác nhận 20 câu "nháp" không thuộc `qa_test.jsonl`; tập test cố định 177 câu (168 có căn cứ, 9 ngoài phạm vi) | Xong 28/10/2026. Bản 12/10 có 157 câu AI gợi ý chưa duyệt: Claude rà soát đối chiếu nguyên văn, Phúc, Minh, Bắc xác nhận (giữ 145, sửa 12 – đổi căn cứ chính 1 câu Q038; loại 0). RQ1 chấm lại từ xếp hạng NB3 đã lưu (`docs/ch15/rq1_sau_duyet_test.md`) |
| 3 | NER (Ch.11) theo phương án A – không đổi đồ thị v1.2 | Xong (phương án A, đồ thị v1.2 không đổi) |
| 4 | Mô hình PhoBERT F1-D2-s42 bản V2 (10/10/2026): `train_log.json` có phut 6,0 và dev MRR@10 0,5329019579648675 | Đã tìm lại 25/10; mã băm ghi ở G3 |
| 5 | Chọn mẫu chấm người **trước** khi chạy: `python finetune/ch21_chon_mau.py --n 100` → `docs/ch21/mau_cham_nguoi.txt`, commit | Chưa – làm trước G3 |
| 6 | Ghi mã băm: `python scripts/ma_bam_chot.py --ghi` (code, corpus, đồ thị, chỉ mục, mô hình, bộ câu hỏi), commit, đẩy GitHub, tag `ch21-chot` | Chưa – G3 |

## 3. Hệ thống được đánh giá

Cùng LLM Qwen3.5-4B (Ollama, digest `d8b0f5e9760c`), prompt hệ thống v2 (SHA-1 `b1907aa72cee`), temperature 0, seed 42, num_ctx 8192, max_tokens 600, nạp lại mô hình mỗi lần gọi (keep_alive 0) như Ch.19; cùng bộ kiểm tra trích dẫn E1–E8 và chính sách 19.4 (sinh lại 1 lần, rồi trích nguyên văn).

Nhóm chốt 7 hệ, chạy cùng một phiên trên tập test (26/10/2026). Các hệ A1–A3 là thí nghiệm loại bỏ cho Chương 22 (mục 22.3) – phải chạy cùng lần với P vì tập test chỉ chạy một lần.

| Hệ | Mô tả | Khác P ở | Dùng cho |
|---|---|---|---|
| **P** | Tầng 1 RRF(BM25 k1 0,9 b 0,3 + PhoBERT F1-D2-s42; k 10, n 50, w 2) 5 đoạn + đính kèm đồ thị ≤ 3 đoạn (cấu hình chốt Ch.18) | – | RQ2, RQ3, Ch.22 |
| **B1** | RAG **cùng ngân sách**: không đồ thị, lấy từ tầng 1 đúng số đoạn mà P dùng cho câu đó (như Ch.18) | chỉ đồ thị | RQ2 |
| **B1v** | RAG chỉ vector (PhoBERT F1-D2-s42, không BM25, không đồ thị), cùng ngân sách P – "RAG truyền thống vector" của proposal | đồ thị + BM25 | đối chiếu proposal |
| **A1** | Bỏ BM25: tầng 1 chỉ PhoBERT F1-D2-s42, vẫn đính kèm đồ thị (m 5, e 3) | BM25 | Ch.22 |
| **A2** | Bỏ fine-tune: thay F1-D2-s42 bằng M2 = `intfloat/multilingual-e5-base` (bi-encoder có sẵn tốt nhất Ch.13; tiền tố "query: "/"passage: ", không tách từ, max_len 512); chỉ mục riêng `data/index/M2-e5` tạo trên Kaggle trước test; dừng nếu R@5 dev của M2 lệch Ch.13 (0,6146) quá 1/48 | mô hình vector | Ch.22 (bổ sung RQ1 ở mức đầu cuối) |
| **A3** | Tắt tiền xử lý câu hỏi Ch.17: chỉ chuẩn hóa NFC – không mở rộng viết tắt, không dẫn chiếu thẳng, không văn bản gợi ý, không thực thể | tiền xử lý | Ch.22 |
| **B0** | Hỏi thẳng LLM, không truy hồi (`build_prompt_closed`); trích dẫn kiểm với toàn bộ mã trong corpus; dự phòng = câu từ chối | toàn bộ truy hồi | mốc sàn |

Không chạy:
- **B1_5** (RAG 5 đoạn): khác P hai yếu tố, không phục vụ RQ nào – bỏ.
- **B2** (Microsoft GraphRAG, có trong proposal): chưa có mã, chi phí dựng đồ thị cộng đồng bằng LLM vượt khung thời gian – **lệch proposal, cần GVHD đồng ý**; ghi vào mục hạn chế của báo cáo. GVHD đồng ý ngày 28/10/2026.

**Dùng lại kết quả P (B1, A3).** Câu nào có prompt đưa LLM giống hệt P (B1: cùng danh sách đoạn; A3: tắt Ch.17 không đổi câu hỏi, tầng 1, dẫn chiếu, văn bản gợi ý) thì chép kết quả P (cờ `dung_lai_tu_P`) thay vì gọi LLM lại. Hợp lệ vì LLM tất định (temperature 0, seed 42, keep_alive 0; NB9b: 50/50 câu dev trùng giữa hai phiên). Trên dev (chạy thử với LLM giả): B1 dùng lại 43 câu; A3 chỉ 3 câu khác (Q035, Q072, Q133) – nghĩa là Ch.17 tác động tới ít câu; kết quả A3 phải báo kèm số câu thực sự khác. Có thể tắt bằng `--khong_dung_lai`.

**Bảng loại bỏ (Ch.22):** mỗi hệ so với P (hệ − P), bootstrap ghép cặp 2.000 lần, KTC 95%: độ phủ đầy đủ (toàn bộ và nhóm mục tiêu), độ chính xác / độ phủ trích dẫn, tỉ lệ câu còn lỗi E1–E8 ở bản cuối. Dòng "− kiểm tra trích dẫn" = RQ3.

RQ3 lấy trong P: bản nháp đầu (= hệ không kiểm tra) so với bản cuối (sau 19.4), cùng một lần chạy, nên khác đúng một yếu tố.

## 4. Câu hỏi nghiên cứu, độ đo, kiểm định (mục 21.4; RQ4 đã lược)

| RQ | So sánh | Độ đo chính | Độ đo phụ | Kiểm định |
|---|---|---|---|---|
| RQ1 – Fine-tune | Đã chạy ở Ch.15 (test 11/10, một lần) – chỉ đưa vào bảng | R@5, MRR@10, nDCG@10 | – | bootstrap ghép cặp, 3 seed (Ch.15) |
| RQ2 – Đồ thị | P vs B1 | Độ phủ căn cứ đầy đủ (gold + support) trong ngữ cảnh, **nhóm mục tiêu** (needs_graph hoặc hops ≥ 2) | độ phủ toàn bộ câu; độ phủ chính; độ chính xác / độ phủ trích dẫn; điểm người chấm ở câu nhiều bước | bootstrap ghép cặp 2.000 lần (seed 42): chênh, KTC 95%, p một phía |
| RQ3 – Kiểm tra trích dẫn | P nháp vs P cuối | Tỉ lệ câu có lỗi E1–E8 | độ chính xác trích dẫn; điểm "trích dẫn hỗ trợ" của người chấm | McNemar chính xác (nhị thức, hai phía); bootstrap ghép cặp |

Báo cáo kèm cỡ mẫu, KTC, p cho mọi so sánh; không báo độ đo đơn lẻ. Tỉ lệ từ chối báo riêng: từ chối đúng (câu ngoài phạm vi) và từ chối nhầm (câu có căn cứ); câu ngoài phạm vi không tính vào độ phủ. Mức ý nghĩa 0,05. Không hiệu chỉnh đa so sánh cho bảng loại bỏ (mô tả, báo KTC); RQ2 và RQ3 là hai kiểm định chính.

## 5. Đánh giá bằng người (mục 21.3)

- Mẫu: 100 câu test chọn ngẫu nhiên phân tầng theo loại câu hỏi (`ch21_chon_mau.py`, seed 2026), chọn **trước** khi chạy hệ.
- Hệ được chấm: chỉ P và B1 (200 phiếu); các hệ khác chỉ đánh giá tự động.
- Phiếu ẩn tên hệ, trộn thứ tự (`ch21_phieu_cham.py` → `human_eval.py make`); khóa lưu riêng, người chấm không xem. Sheet "Can_cu" có nguyên văn đầy đủ từng căn cứ.
- 4 tiêu chí, thang 0–2: đúng nội dung; giữ điều kiện/ngoại lệ/con số; trích dẫn hỗ trợ; trả lời đúng trọng tâm.
- Người chấm (bảng nhiệm vụ 21.7): Trần Hoàng Phúc, Nguyễn Lê Hoài Bắc – chấm độc lập, không trao đổi.
- Đồng thuận: kappa có trọng số bậc hai từng tiêu chí; tiêu chí nào < 0,6 → họp thống nhất cách hiểu, chấm lại một mẫu nhỏ (20 phiếu) rồi mới dùng điểm. Báo kappa cạnh điểm.

## 6. Chạy

- Nơi chạy: Kaggle GPU T4, notebook `notebooks/nb10_ch21_test.ipynb`; dataset gồm repo đã chốt + `qa_test.jsonl`; mô hình V2 gắn làm Input.
- Trước test, notebook kiểm (dừng nếu sai): mã băm khớp `ma_bam_chot.txt`; digest Qwen `d8b0f5e9760c`; truy hồi bằng PhoBERT thật trên dev cho ngữ cảnh giống Ch.19 ≥ 49/50 câu.
- Lệnh: `python finetune/ch21_chay.py --chuan_bi_m2` (chỉ mục A2), rồi `python finetune/ch21_chay.py --tap test --he P B1 B1v A1 A2 A3 B0 --ke_hoach docs/ch21/ke_hoach.md`, rồi `ch21_thong_ke.py --tap test`.
- Ước lượng: khoảng 13 giây mỗi lần gọi LLM trên T4 (Ch.19) → 177 câu × khoảng 5 hệ gọi LLM thật (B1, A3 phần lớn dùng lại P) × ~1,2 lần gọi; cộng ~10 phút mã hóa M2. Nếu vượt 12 giờ/phiên Kaggle: chia hai phiên theo hệ (P trước), ghi biên bản.
- Sự cố kỹ thuật giữa chừng (mất phiên, hết giờ – không phải do đã xem kết quả): chạy lại **toàn bộ** hệ bị ngắt một lần, ghi biên bản kèm log Kaggle. Không chạy lại hệ đã chạy xong.
- Ollama trên Kaggle cài bản mới nhất lúc chạy (Ch.19 NB9: 0.40.6; NB9c 26/10: 0.40.11). Đổi phiên bản làm câu chữ thay đổi (NB9c: chỉ 11/27 bản nháp giống khi prompt giống hệt), nên mọi hệ của Ch.21 chạy cùng một phiên và cùng một phiên bản; phiên bản ghi vào meta và báo cáo. Kết quả Ch.21 không so trực tiếp với số dev của Ch.19.

## 7. Chi phí và thời gian (mục 21.5)

Từ file kết quả: thời gian trả lời trung bình và p95 (tách truy hồi / sinh), số token vào/ra mỗi câu, tỉ lệ sinh lại và dự phòng; chi phí huấn luyện lấy từ `train_log.json` (Ch.15).

## 8. Đầu ra

`docs/ch21/ket_qua_test.md` (bảng RQ1–RQ3 kèm KTC, kiểm định, cỡ mẫu), kết quả chấm người + kappa, file kết quả từng câu cho Chương 22.

## 9. Đánh giá bổ sung – bộ 103 câu AI luật VN (Claude soạn nháp 28/10/2026, nhóm đã duyệt)

Mục đích: đo thêm trên bộ câu hỏi **thu thập từ người dùng thật** (bộ câu hỏi–đáp của AI luật VN), độc lập với cách nhóm soạn DEV/TEST, để kiểm tra kết quả RQ2/RQ3 có giữ được ngoài tập test hay không. Đây là đánh giá **phụ**: không thay RQ1–RQ3 trên test, không dùng để chọn hay chỉnh gì.

- Bộ câu hỏi: `data/qa_bo_sung/qa_moi.jsonl`, 103 câu (95 có căn cứ, 8 ngoài phạm vi), xuất bằng `src/validate_qa.py` từ `QA_bo_moi.xlsx` đã duyệt. Câu hỏi giữ nguyên văn từ AI luật VN (29 câu bộ 40 câu, 59 câu bộ 84 câu, 15 câu bộ 30 câu); đã kiểm trùng với DEV + TEST (`scripts/kiem_trung_bo_moi.py`, 28/10: bỏ 1 câu trùng TEST, nhóm xác nhận 25 câu "xem lại" không trùng ý; bộ 30 câu: Claude kiểm trùng với DEV, TEST và 88 câu, loại 15 câu – 12 trùng ý, 3 không xác định được đáp án). Căn cứ và đáp án viết từ nguyên văn corpus, **không** lấy từ câu trả lời của AI luật VN.
- Điều kiện chạy (script tự kiểm, dừng nếu thiếu): mọi câu `trang_thai = da_duyet`, `nguoi_duyet` khác `nguoi_soan`; file nằm trong `docs/ch21/ma_bam_chot.txt` (ghi mã băm **sau** khi duyệt bộ này, **trước** khi chạy); kế hoạch có dòng duyệt. Giữ kín như test: không lên GitHub, chạy **một lần** (`data/runs/BO_SUNG_DA_CHAY_<hệ>.json`).
- Hệ chạy: **P và B1**. Lệnh (NB10, mục E2, sau khi chạy xong test): `python finetune/ch21_chay.py --tap bo_sung --he P B1 --ke_hoach docs/ch21/ke_hoach.md`, rồi `python finetune/ch21_thong_ke.py --tap bo_sung --he P B1` → `docs/ch21/ket_qua_bo_sung.md`.
- Độ đo: như mục 4 (RQ2: độ phủ căn cứ đầy đủ P − B1, nhóm mục tiêu = needs_graph hoặc hops ≥ 2; RQ3: lỗi E1–E8 nháp vs cuối, McNemar); thêm truy hồi tầng 1 R@5 / R@10 / MRR@10 trên chính bộ này (từ `tang1_top50`, cùng định nghĩa Ch.13/15). Chỉ số phụ `phu_chinh_td`: chấp nhận "căn cứ tương đương" (khoản trùng nguyên văn ở văn bản khác, cột `can_cu_tuong_duong`, 2 câu) – chỉ báo cạnh chỉ số chính, không thay.
- Hạn chế phải ghi trong báo cáo: bộ nhỏ (95 câu có căn cứ, KTC rộng); chỉ 5 câu `needs_graph`, nhóm mục tiêu chủ yếu do hops ≥ 2 (55 câu); căn cứ do Claude gợi ý rồi nhóm duyệt (khai báo dùng AI, mục 23.5); câu hỏi của một nguồn (AI luật VN), phân bố loại câu khác TEST.
- Bộ câu do một người duyệt (Nguyễn Lê Hoài Bắc), không đo đồng thuận. Không chấm người trên bộ này. Thời gian thêm: 103 câu × khoảng 2 hệ (B1 phần lớn dùng lại P) × ~13 giây × ~1,2 ≈ 40–60 phút trên T4 – ước lượng, số thật lấy từ meta.

---
DA DUYET: Trần Hoàng Phúc, Lê Cao Đăng Minh, Nguyễn Lê Hoài Bắc, GVHD Lê Nhật Tùng, 28/10/2026
