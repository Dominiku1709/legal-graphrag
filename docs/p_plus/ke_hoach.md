# Kế hoạch đánh giá P+ – câu hỏi tự nhiên (BẢN NHÁP, chờ duyệt)

> **NHÁP – Claude soạn, chờ nhóm duyệt.** Soạn 06/11/2026 theo yêu cầu của Bắc; khai báo dùng AI theo mục 23.5.
> Kế hoạch phải được nhóm duyệt **trước** khi soạn xong bộ câu hỏi và **trước** khi chạy bất kỳ hệ nào trên bộ này.

## 1. Mục đích và phạm vi

- **P** = hệ đã chốt (tag `ch21-chot`), đã đánh giá một lần trên test ngày 28/10/2026. Kết quả của P **giữ nguyên**, là kết quả chính của quyển đồ án.
- **P+** = cải tiến **sau đánh giá**, nhằm trả lời câu hỏi đời thường: nhiều ý, kể tình huống, dùng chữ khác chữ luật. P+ nằm trong file mới (`src/query_rewrite.py`, `src/pipeline_plus.py`), không sửa file đã chốt. Kiểm bằng `python scripts/ma_bam_chot.py --kiem`, phải báo "Tat ca khop ban chot".
- P+ **không** dùng tập test cũ (`qa_test.jsonl`) và **không** dùng bộ bổ sung 103 câu, vì cả hai đã dùng để báo cáo.
- Trong quyển, P+ được trình bày là "Cải tiến sau đánh giá" (lệch so với tài liệu hướng dẫn, ghi rõ).

## 2. Câu hỏi nghiên cứu

**RQ-P+:** với câu hỏi tự nhiên, P+ có trả lời được nhiều ý hơn P mà không tăng lỗi trích dẫn và từ chối nhầm không?

## 3. Sáu kiểu câu hỏi tự nhiên

| Mã | Kiểu | Định nghĩa | Ví dụ (không dùng trong bộ câu hỏi) |
|---|---|---|---|
| K1 | Nhiều ý | một câu chứa từ 2 ý hỏi độc lập trở lên | "bị lộ số điện thoại thì báo ai, công ty làm lộ bị phạt bao nhiêu" |
| K2 | Tình huống | kể sự việc, người hỏi cần biết quy định áp vào việc đó | "bạn tôi đăng ảnh tôi lên mạng không xin phép thì sao" |
| K3 | Chữ đời thường | không dấu, viết tắt, tiếng lóng, sai chính tả | "bi lo sdt thi bao ai" |
| K4 | Ghép luật – nghị định | ý hỏi cần cả quy định cấm/nghĩa vụ (Luật) và mức phạt (Nghị định) | "lấy dữ liệu khách hàng không xin phép có sai luật không, phạt bao nhiêu" |
| K5 | Một phần ngoài luật | một hoặc vài ý luật không quy định; hệ phải trả lời phần có và nói rõ phần không có | "nhấn vào link lạ có bị lộ dữ liệu không, kẻ lừa đảo bị xử lý ra sao" |
| K6 | Ngoài phạm vi | toàn bộ câu nằm ngoài 12 văn bản đang có hiệu lực | luật đất đai, luật cũ đã hết hiệu lực |

Một câu có thể thuộc nhiều kiểu; trường `kieu` ghi **kiểu chính** và `kieu_phu` ghi các kiểu còn lại.

## 4. Bộ câu hỏi

- **Số câu:** 60, gồm 10 câu cho mỗi kiểu chính K1–K6.
- **Chia:** mỗi kiểu 5 dev / 5 test, chia ngẫu nhiên phân tầng theo kiểu, `seed 2026`, chia **trước** khi chạy hệ nào. Tổng 30 dev, 30 test.
- **Câu đã nhìn thấy khi làm P+** (câu demo "web lừa đảo, cờ bạc…" và 2 câu thử ngày 06/11) **bắt buộc vào dev**, không vào test.
- **Nguồn:** nhóm tự soạn, cộng nháp do Claude soạn. Câu do AI soạn phải ghi `nguoi_soan = "claude_nhap"` và có thành viên duyệt. Không chép câu từ `qa_test.jsonl`, từ bộ bổ sung, hay từ ví dụ trong prompt của P+.
- **Kiểm trùng:** chạy `scripts/kiem_trung_bo_moi.py` (hoặc kiểm tương đương) với `qa_test.jsonl` và bộ bổ sung; không câu nào trùng quá 0,7 độ trùng từ.
- **Trường của mỗi câu** (`data/qa_tu_nhien/qa_tu_nhien.jsonl`, nằm trong `.gitignore`):

```json
{"qid": "N001", "tap": "dev", "question": "...", "kieu": "K1", "kieu_phu": ["K4"],
 "y": [
   {"y_id": "N001.1", "noi_dung": "hành vi X có bị cấm không", "trong_luat": true,
    "gold": ["L91_2025.D7.K7"], "support": []},
   {"y_id": "N001.2", "noi_dung": "người dùng có bị lộ dữ liệu khi nhấn link không", "trong_luat": false,
    "gold": [], "support": []}
 ],
 "answer_mau": "...", "nguoi_soan": "...", "nguoi_duyet": "..."}
```

  - `y` là danh sách **ý** người hỏi cần biết. Mỗi ý có `trong_luat` (luật có quy định không) và gold riêng.
  - Câu K6: một ý, `trong_luat = false`.
- **Duyệt:** mỗi câu được một thành viên khác người soạn duyệt (đúng ý, đúng gold). Câu do Claude soạn phải được người duyệt đối chiếu nguyên văn `units.jsonl`. Ô `nguoi_duyet` do người duyệt tự ghi.

## 5. Hệ so sánh

| Hệ | Mô tả |
|---|---|
| **P** | đúng cấu hình chốt Ch.18–19 (RRF + đồ thị m 5/e 3/n_seed 3, prompt v2, max_tokens 600) |
| **P+** | `LegalQAPlus` với `tach_cau = True`, `prompt = "v3"`, max_tokens 900 – theo bản đặc tả P+ (một bản duy nhất, ghi ở `docs/p_plus/dac_ta.md`) |

Cùng Qwen3.5-4B, temperature 0, seed 42, num_ctx 8192, **cùng một máy và cùng một phiên bản Ollama** cho cả hai hệ (ghi phiên bản vào kết quả).

## 6. Độ đo

Đơn vị chấm chính là **ý**, không phải câu.

| Độ đo | Định nghĩa | Vai trò |
|---|---|---|
| **Độ phủ ý** (chính) | trong các ý `trong_luat = true`: tỉ lệ ý mà câu trả lời có ít nhất một câu kèm mã thuộc gold của ý đó (hoặc con cháu của gold) | chính |
| Ý ngoài luật nói đúng | trong các ý `trong_luat = false`: tỉ lệ ý mà câu trả lời có câu "Các văn bản không quy định về …" hoặc câu từ chối, và không trích mã nào cho ý đó | phụ |
| Từ chối nhầm | số câu (K1–K5) bị từ chối toàn bộ dù có ít nhất 1 ý `trong_luat = true` | phụ, **không được tăng** |
| Từ chối đúng | số câu K6 được từ chối | phụ |
| Câu còn lỗi E1–E8 | ở bản cuối, như Ch.21 | ràng buộc: phải = 0 như P |
| Độ chính xác / độ phủ trích dẫn | như Ch.21, so với hợp các gold của mọi ý | phụ |
| Độ phủ ngữ cảnh | tỉ lệ gold (mọi ý) có trong ngữ cảnh | chẩn đoán |
| Thời gian TB, p95; token vào/ra | như Ch.21 | chi phí |
| Chấm người (chỉ trên test) | 4 tiêu chí 0–2 như Ch.21, P và P+ ẩn tên, 30 câu × 2 = 60 phiếu, 2 người chấm độc lập | phụ |

Độ phủ ý và các độ đo tự động tính bằng script (`finetune/p_plus_thong_ke.py`), không chấm tay.

## 7. Quy tắc chọn trên dev (ghi trước, không đổi sau khi chạy)

1. Chạy P và P+ (bản đặc tả) trên 30 câu dev.
2. Một thay đổi của P+ chỉ được giữ nếu **cả ba** điều sau đúng trên dev:
   - độ phủ ý tăng ít nhất **1 ý** so với bản trước;
   - từ chối nhầm **không tăng**;
   - câu còn lỗi E1–E8 ở bản cuối vẫn bằng 0.
3. Tối đa **2 vòng** sửa sau lần chạy đầu. Mỗi vòng ghi biên bản: lỗi gì, sửa gì, số dev trước/sau.
4. Không sửa theo từng câu: mỗi thay đổi phải nêu kiểu câu (K1–K6) nó nhắm tới. Câu demo hỏng mới phát hiện thì **thêm vào dev** (nếu dev còn dưới 35 câu), không sửa code ngay.
5. Sau vòng cuối: khóa P+ bằng tag `p-plus-chot` và mã băm các file P+ (thêm vào `scripts/ma_bam_chot.py` danh sách riêng hoặc file `docs/p_plus/ma_bam.txt`).

## 8. Chạy test và kiểm định

- Chạy **một lần** P và P+ trên 30 câu test, cùng phiên, sau khi có tag `p-plus-chot` và dòng duyệt.
- **Kiểm định:**
  - Độ phủ ý: bootstrap ghép cặp theo câu, 2.000 lần, seed 42; báo chênh, KTC 95%, p một phía, thắng/thua/hòa.
  - Từ chối nhầm: McNemar chính xác.
  - Chấm người: kappa có trọng số bậc hai từng tiêu chí; dưới 0,6 thì ghi hạn chế.
- **Cỡ mẫu nhỏ** (30 câu, khoảng 60–80 ý): báo KTC, không tuyên bố mạnh. Kết luận chỉ áp dụng cho bộ câu hỏi tự nhiên này.

## 9. Đầu ra

- `docs/p_plus/ket_qua_dev.md` (từng vòng), `docs/p_plus/ket_qua_test.md`, kết quả chấm người.
- File kết quả từng câu và bộ câu hỏi nằm trong `.gitignore`; chỉ commit mã băm (`scripts/bam_tep_rieng.py --ghi`).
- Một mục trong quyển: "Cải tiến sau đánh giá: P+ cho câu hỏi tự nhiên", ghi rõ đây là phần lệch so với tài liệu hướng dẫn.

## 10. Lịch dự kiến

| Ngày | Việc | Ai |
|---|---|---|
| 1 | Duyệt kế hoạch này (sửa nếu cần), ghi dòng duyệt | Nhóm |
| 1–2 | Soạn 60 câu (Claude nháp + nhóm soạn thêm), duyệt gold, chia dev/test | Nhóm + Claude |
| 2 | Viết bản đặc tả P+ duy nhất `docs/p_plus/dac_ta.md`, duyệt | Claude nháp, Bắc duyệt |
| 3–4 | Claude Code làm theo đặc tả; script `p_plus_thong_ke.py` | Claude Code |
| 5 | Chạy P và P+ trên dev, vòng sửa 1–2 | Bắc |
| 6 | Khóa `p-plus-chot`, chạy test một lần | Bắc |
| 7 | Chấm người 60 phiếu, viết mục trong quyển | Phúc, Minh / Bắc |

Nếu không kịp trước bảo vệ: dừng sau bước dev, P+ chỉ là bản thử nghiệm cho demo; quyển ghi P+ ở mục "Hướng phát triển" kèm số dev (ghi rõ là dev, lạc quan).

## 11. Rủi ro

- Qwen 4B tách câu không ổn định → JSON lỗi thì quay về câu gốc (P+ khi đó chạy như P); đếm số câu rơi vào trường hợp này.
- Thêm một lần gọi LLM → thời gian tăng; báo số đo thật.
- Bộ câu hỏi phần lớn do AI soạn nháp → duyệt bởi người khác người soạn; ghi hạn chế.
- Câu trả lời dài hơn → dễ trích thừa mã (lỗi lớn nhất Ch.22) → theo dõi độ chính xác trích dẫn.

---
Duyệt (nhóm tự ghi sau khi đồng ý; Claude không điền):
