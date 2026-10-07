# Số token truyền đi: LLM và PhoBERT

Đo ngày 2026-10-03 trên corpus-v1.0-rc6 (4,056 passage) và bộ câu hỏi thử (49 câu). Số token là token **nội dung** (chưa cộng khung hội thoại của từng nhà cung cấp, thường thêm khoảng 10–30 token/lượt). Mã nguồn: `thu_nghiem/tinh_token.py`; bảng từng câu: `token_tung_cau.csv`.

> Bộ câu hỏi thử chưa được duyệt; con số token ít phụ thuộc vào chất lượng câu hỏi nên dùng được để ước lượng ngân sách, nhưng cần đo lại trên bộ test chính thức.

> Quy ước số trong file này (máy in ra): dấu phẩy ngăn cách hàng nghìn, dấu chấm thập phân — `1,031` là một nghìn không trăm ba mươi mốt, `0.5` là một nửa.

## 1. Một passage dài bao nhiêu token

Passage = `text_with_context` (đường dẫn Văn bản > Điều > Khoản > Điểm + nội dung), là đúng chuỗi được đưa vào prompt.

| Bộ tách từ | Dùng cho | TB | Trung vị | P95 | Max |
|---|---|---|---|---|---|
| o200k | GPT-4o / GPT-5.x | 107 | 98 | 186 | 490 |
| cl100k | OpenAI cũ; tạm cho Claude | 177 | 160 | 321 | 846 |
| qwen3 | Qwen3 | 113 | 104 | 194 | 495 |
| llama3 | Llama 3.1 | 102 | 94 | 178 | 470 |
| gemma3 | Gemma 3 ≈ Gemini | 108 | 100 | 186 | 462 |

### PhoBERT (bi-encoder / re-ranker, giới hạn 256 token gồm `<s>` `</s>`)

PhoBERT nhận văn bản đã tách từ; bộ tách từ BPE của PhoBERT không tải được trong môi trường này nên ước lượng bằng khoảng [số từ sau tách từ pyvi ; số âm tiết + dấu câu], cả hai đã cộng 2 token đặc biệt.

| Ước lượng | TB | Trung vị | P95 | Max | Passage > 256 token (bị cắt) |
|---|---|---|---|---|---|
| Thấp (từ) | 65 | 60 | 114 | 288 | 0.1% |
| Cao (âm tiết) | 94 | 85 | 167 | 437 | 2.2% |

Hệ quả cho phần của Minh: khoảng 0.1%–2.2% passage dài hơn 256 token, phần đuôi sẽ bị cắt khi mã hoá. Theo ước lượng cao, các passage này thuộc: ND327_2026 69, ND330_2026 6, ND341_2026 4, ND333_2026 3, ND331_2026 2, ND332_2026 2, ND329_2026 1, ND356_2025 1. Cách xử lý: (a) chấp nhận cắt vì phần đầu (đường dẫn + câu dẫn) mang nhiều tín hiệu nhất; (b) chia passage dài thành cửa sổ 256 token chồng 64 token, điểm của passage = max các cửa sổ. Số thật đo bằng `colab_dense.py --chi-dem-token`.

5 passage dài nhất (qwen3): `ND327_2026.D7.K2.Ph` (495), `ND329_2026.D16.K2.Pb` (435), `ND327_2026.D7.K1.Pdd` (427), `ND327_2026.D7.K1.Pe` (427), `ND333_2026.D19.K3.Pa` (422)

## 2. Một lần gọi LLM truyền đi bao nhiêu token

Đầu vào = system + user. Đầu ra ước lượng bằng độ dài đáp án mẫu (đã có mã trích dẫn); trần cứng `max_tokens = 600`.

| Thành phần (TB/câu) | o200k | cl100k | qwen3 | llama3 | gemma3 |
|---|---|---|---|---|---|
| System prompt B1/P (5 quy tắc) | 228 | 361 | 225 | 226 | 230 |
| System prompt B0 (+ danh sách 12 văn bản) | 777 | 1155 | 853 | 721 | 849 |
| Câu hỏi | 22 | 38 | 22 | 21 | 21 |
| **Đầu vào B0** (hỏi thẳng) | 825 | 1,224 | 905 | 767 | 901 |
| **Đầu vào B1** (RAG, 5 passage) | 924 | 1,476 | 968 | 892 | 970 |
| Đầu vào P không đồ thị (5 passage + ngày) | 948 | 1,511 | 996 | 915 | 998 |
| **Đầu vào P** (5 + ≤3 passage + ngày) | 1,031 | 1,638 | 1,086 | 994 | 1,091 |
| Đầu vào P – P95 | 1,421 | 2,271 | 1,464 | 1,366 | 1,454 |
| Đầu vào P – max | 1,442 | 2,457 | 1,545 | 1,395 | 1,527 |
| Đầu ra (đáp án mẫu) TB | 55 | 84 | 62 | 53 | 63 |
| Đầu ra – max | 127 | 186 | 139 | 119 | 143 |

P đưa trung bình 5.65 passage/câu (0.65 từ đồ thị). Mỗi mã trích dẫn như `[L91_2025.D23.K1]` tốn 10.8 (o200k), 10.8 (cl100k), 14.9 (qwen3), 10.8 (llama3), 17.6 (gemma3) token; đáp án mẫu có trung bình 1.3 mã.

Nhận xét:
- Prompt dài nhất là 2,457 token (đếm theo cl100k, bộ tốn nhất), rất xa cửa sổ ngữ cảnh của mọi mô hình đang xét (Qwen3-8B: 32K gốc; API thương mại: từ 128K trở lên). Không cần cắt ngữ cảnh.
- Đầu ra thật của LLM thường dài hơn đáp án mẫu (đáp án mẫu viết gọn 1–2 câu, prompt cho phép tối đa 6 câu). Bảng chi phí bên dưới vì vậy có thêm kịch bản đầu ra 300 token/lần gọi.
- Bộ tách từ ảnh hưởng mạnh tới tiếng Việt: cl100k tốn hơn o200k/qwen3/gemma3 khoảng 1,5 lần trên cùng văn bản. Vì vậy so chi phí giữa các mô hình phải dùng **số token theo bộ tách từ của chính mô hình đó**.
- System prompt của B1/P chỉ khoảng 225–361 token, dưới ngưỡng tối thiểu để hưởng prompt caching (khoảng 1.024 token trở lên, tuỳ nhà cung cấp); chi phí chủ yếu nằm ở 5–8 passage thay đổi theo câu hỏi.

## 3. Chi phí ước tính

Giả định: mỗi lần gọi dùng số token đầu vào TB ở bảng trên, đầu ra = TB đáp án mẫu (chặn trên 600). Cấu hình P có sinh lại cho khoảng 20% câu không qua kiểm tra (đo thật khi chạy). Giá USD/1 triệu token, lấy ngày 2026-10-03; nguồn [A] chính thức, [G]/[O] trang tổng hợp bên thứ ba — **phải đối chiếu lại trang giá chính thức trước khi đưa vào báo cáo**.

| Mô hình | Bộ tách từ dùng để đếm | Giá vào / ra | Nguồn | B0 / câu | B1 / câu | P / câu | 1.000 câu (P) | 1 lượt đánh giá (250 câu × 4 cấu hình) | Như cột trước, đầu ra 300 token |
|---|---|---|---|---|---|---|---|---|---|
| Claude Sonnet 5 | cl100k (tạm tính, đo lại bằng count_tokens) | $2.00 / $10.00 | A | $0.00329 | $0.00379 | $0.00494 | $4.94 | $4.16 | $6.54 |
| Claude Haiku 4.5 | cl100k (tạm tính, đo lại bằng count_tokens) | $1.00 / $5.00 | A | $0.00164 | $0.00189 | $0.00247 | $2.47 | $2.08 | $3.27 |
| Gemini 3 Flash | gemma3 (Gemma 3 dùng chung bảng từ vựng với Gemini) | $0.50 / $3.00 | G | $0.00064 | $0.00067 | $0.00088 | $0.88 | $0.76 | $1.54 |
| Gemini 2.5 Flash | gemma3 (Gemma 3 dùng chung bảng từ vựng với Gemini) | $0.30 / $2.50 | G | $0.00043 | $0.00045 | $0.00058 | $0.58 | $0.50 | $1.15 |
| GPT-5 mini | o200k (o200k_base) | $0.25 / $2.00 | O | $0.00032 | $0.00034 | $0.00044 | $0.44 | $0.38 | $0.92 |
| Qwen3-8B (tự chạy, vLLM) | qwen3 (bộ tách từ thật của Qwen3) | 0 (tự chạy) | - | — | — | — | — | chi phí = giờ GPU (xem dưới) | — |

Cách tính: chi phí/câu = (1 + tỷ lệ sinh lại) × (token vào × giá vào + token ra × giá ra) / 10⁶. Trần xấu nhất cho P (mọi câu đều sinh lại, đầu ra chạm 600 token) bằng khoảng 2–3 lần dòng P ở trên.

Tổng token đầu vào cho một lượt đánh giá (250 câu × 4 cấu hình, một mô hình): khoảng 1.03 triệu (o200k), 1.62 triệu (cl100k), 1.09 triệu (qwen3).

Kết luận chi phí: cả 4 cấu hình × 250 câu với **một** mô hình API tốn tối đa khoảng $7 (kịch bản đầu ra 300 token, mô hình đắt nhất trong bảng); chạy lặp 3 lần × 2 mô hình API vẫn dưới $39. Chi phí không phải yếu tố quyết định chọn mô hình; yếu tố quyết định là chất lượng tiếng Việt, độ tuân thủ định dạng trích dẫn và khả năng tái lập (xem BAO_CAO_PHUONG_PHAP.md mục 5).

Qwen3-8B tự chạy: không tốn tiền API; trọng số bf16 khoảng 16 GB nên cần GPU 24 GB (Colab L4/A100) hoặc bản lượng tử 4-bit trên T4 16 GB. Thời gian chạy đo bằng trường `ms` trong kết quả `chay_llm.py`.

## 4. Đo lại cho chính xác (việc nhóm cần làm)

1. Claude: `ANTHROPIC_API_KEY=... python thu_nghiem/dem_token_claude.py` — đếm lại toàn bộ `prompts_mau.jsonl` bằng API `count_tokens` (miễn phí), ghi `token_claude.csv`, rồi thay cột cl100k tạm tính.
2. PhoBERT: chạy `thu_nghiem/colab_dense.py --chi-dem-token` trên Colab (cần tải `vinai/phobert-base-v2`).
3. Khi chạy thật, `chay_llm.py` ghi `in_tok`/`out_tok` do chính nhà cung cấp báo về: đó là số liệu đưa vào báo cáo, bảng ở đây chỉ để lập ngân sách.

