# Đặc tả P+ – cơ chế suy luận cho câu hỏi tự nhiên (BẢN NHÁP)

> **NHÁP – Claude soạn, chờ nhóm duyệt.** Soạn 06/11/2026. Đây là bản đặc tả **duy nhất** cho P+: Claude Code làm theo đúng bản này trong một lần; mọi thay đổi sau đó phải theo quy tắc chọn ở `docs/p_plus/ke_hoach.md` mục 7 (đo trên dev, không sửa theo từng câu).

## 0. Nguyên tắc

1. **Không sửa file đã chốt.** Mọi code nằm trong `src/query_rewrite.py`, `src/pipeline_plus.py` (đã có) và file mới nếu cần. `python scripts/ma_bam_chot.py --kiem` phải báo "Tat ca khop ban chot".
2. **Một cơ chế chung cho mọi câu.** Không có quy tắc, từ khóa hay ví dụ nào gắn với một câu hỏi cụ thể. Ví dụ trong prompt không được lấy từ bộ câu đo (`data/qa_tu_nhien/`), tập test cũ, bộ bổ sung, hay câu demo đã dùng để chỉnh.
3. **Suy luận phải có căn cứ.** Mọi câu khẳng định, kể cả câu áp quy định vào tình huống, phải kèm mã của đoạn luật trong ngữ cảnh. Bộ kiểm tra E1–E8 giữ nguyên.
4. **P+ tắt thì chạy đúng P.** Đã có test bảo đảm; giữ nguyên.
5. **Tất định:** temperature 0, seed 42 cho mọi lần gọi LLM.

## 1. Tổng quan luồng

```
Câu hỏi
  │
  ▼
[B1 HIỂU]  1 lần gọi LLM → kế hoạch JSON: các ý, mỗi ý có 1–2 truy vấn chữ luật, loại thông tin, dự kiến trong/ngoài luật
  │          (JSON lỗi → 1 ý = câu gốc, như P)
  ▼
[B2 TÌM]   mỗi ý: tầng 1 RRF cho từng truy vấn → gộp → build_context (đồ thị); ý loại "phat" đi thêm cạnh chiều vào
  │          gộp ngữ cảnh các ý, bỏ trùng, ≤ 4 đoạn/ý, ≤ 12 đoạn tổng, giữ num_ctx
  ▼
[B3 TRẢ LỜI] 1 lần gọi LLM, khung cố định theo từng ý: "Quy định … [mã]. Áp vào trường hợp … [mã]." hoặc "Các văn bản không quy định về …."
  │
  ▼
[B4 KIỂM]  citation_check E1–E8 (như P) + 3 kiểm tra P+ (K1 đủ ý, K2 ý có ngữ cảnh mà không có mã, K3 cả bài 0 mã)
  │          ├─ K2: tìm lại ý đó bằng truy vấn dự phòng, trả lời lại (tối đa 1 lần)
  │          ├─ E1–E8 hoặc K3: sinh lại 1 lần với ghi chú chặt
  │          └─ vẫn không đạt: dự phòng trích nguyên văn theo từng ý
  ▼
Kết quả: trạng thái, câu trả lời theo ý, căn cứ, nhật ký từng bước
```

Tối đa **4 lần gọi LLM** mỗi câu (B1 + B3 + tối đa 2 lần sinh lại). Cấu hình `max_goi_llm = 4`.

## 2. B1 – Hiểu câu hỏi

### 2.1 Đầu ra (JSON)

```json
{
  "pham_vi": "trong" | "mot_phan" | "ngoai",
  "y": [
    {
      "noi_dung": "câu hỏi con, viết rõ, một ý",
      "truy_van": ["cách nói của văn bản luật 1", "cách nói 2 (tùy chọn)"],
      "loai": "cam" | "phat" | "quyen" | "nghia_vu" | "thu_tuc" | "dinh_nghia" | "khac",
      "trong_luat": true | false
    }
  ]
}
```

- Tối đa **4 ý**. Mỗi ý tối đa **2 truy vấn**, mỗi truy vấn tối đa 200 ký tự.
- `trong_luat = false` khi ý hỏi về kỹ thuật, khả năng xảy ra, lời khuyên thực tế, hay lĩnh vực ngoài bảo vệ dữ liệu cá nhân và an ninh mạng. Ý `trong_luat = false` **vẫn giữ trong danh sách**, để câu trả lời nói rõ là luật không quy định.
- **Kiểm hợp lệ** (`hop_le_ke_hoach`): đúng khóa, đúng kiểu, 1–4 ý, `loai` trong danh sách, mỗi ý có ít nhất 1 truy vấn không rỗng. Không hợp lệ thì dùng **kế hoạch dự phòng**: `{"pham_vi": "trong", "y": [{"noi_dung": <câu gốc>, "truy_van": [<câu gốc>], "loai": "khac", "trong_luat": true}]}`, và ghi `ke_hoach_du_phong = true`.

### 2.2 Prompt B1 (đặt trong `src/query_rewrite.py`, hằng `PROMPT_HIEU`)

```
Bạn phân tích câu hỏi của người dân về pháp luật Việt Nam (bảo vệ dữ liệu cá nhân, an ninh mạng)
để tra cứu văn bản luật. KHÔNG trả lời câu hỏi. Chỉ trả về JSON đúng mẫu, không viết gì khác.

Quy tắc:
1. Tách câu hỏi thành các Ý mà người hỏi cần biết (tối đa 4). Mỗi ý chỉ hỏi về một quy định.
2. Không thêm người, tổ chức, lĩnh vực hay tình tiết mà câu hỏi không nhắc tới.
3. Với mỗi ý, viết 1–2 "truy_van" bằng cách nói của văn bản luật: dùng các cụm như
   "hành vi bị nghiêm cấm", "xử phạt vi phạm hành chính", "mức phạt tiền", "quyền của chủ thể dữ liệu",
   "nghĩa vụ của bên kiểm soát dữ liệu", "sự đồng ý của chủ thể dữ liệu", "làm lộ, mất dữ liệu cá nhân".
   Không chép lại nguyên câu của người hỏi; sửa chữ không dấu, viết tắt thành chữ đầy đủ.
4. "loai": cam (hành vi bị cấm), phat (mức phạt, hình thức xử lý), quyen, nghia_vu, thu_tuc (trình tự, hồ sơ, thời hạn),
   dinh_nghia, khac.
5. "trong_luat": false nếu ý hỏi về kỹ thuật, khả năng xảy ra, lời khuyên thực tế, hoặc ngoài lĩnh vực trên.
   Vẫn giữ ý đó trong danh sách.
6. Người hỏi kể tình huống: tách thành ý "hành vi trong tình huống có vi phạm quy định không" và,
   nếu họ hỏi hậu quả, ý "bị xử lý thế nào".

Ví dụ 1
Câu hỏi: cty cứ gọi điện quảng cáo dù tôi ko đăng ký, có phạt đc ko
JSON: {"pham_vi":"trong","y":[
 {"noi_dung":"Gửi quảng cáo khi chưa có sự đồng ý của người nhận có vi phạm không","truy_van":["quảng cáo, tiếp thị khi chưa có sự đồng ý của chủ thể dữ liệu","gọi điện thoại quảng cáo không được sự đồng ý"],"loai":"cam","trong_luat":true},
 {"noi_dung":"Mức phạt đối với hành vi gửi quảng cáo không có sự đồng ý","truy_van":["xử phạt hành vi xử lý dữ liệu cá nhân để quảng cáo, tiếp thị không có sự đồng ý"],"loai":"phat","trong_luat":true}]}

Ví dụ 2
Câu hỏi: bạn tôi đăng ảnh tôi lên facebook ko xin phép, tôi làm gì được, mà ảnh đó có xóa vĩnh viễn được không
JSON: {"pham_vi":"mot_phan","y":[
 {"noi_dung":"Đăng ảnh cá nhân của người khác khi chưa được đồng ý có vi phạm không","truy_van":["xử lý dữ liệu cá nhân của người khác khi chưa có sự đồng ý","hình ảnh cá nhân là dữ liệu cá nhân"],"loai":"cam","trong_luat":true},
 {"noi_dung":"Người bị đăng ảnh có quyền yêu cầu gì","truy_van":["quyền của chủ thể dữ liệu yêu cầu xóa dữ liệu cá nhân"],"loai":"quyen","trong_luat":true},
 {"noi_dung":"Ảnh đã đăng có xóa vĩnh viễn khỏi mạng được không","truy_van":["xóa vĩnh viễn hình ảnh trên mạng xã hội"],"loai":"khac","trong_luat":false}]}

Câu hỏi: {cau_hoi}
JSON:
```

Ghi chú: hai ví dụ cố ý chọn chủ đề khác câu demo "web lừa đảo, cờ bạc". Người duyệt kiểm lại để chắc hai câu này không trùng câu nào trong bộ đo (mục 0.2).

## 3. B2 – Tìm theo từng ý

Với mỗi ý `y_i` (cả ý `trong_luat = false`, vì LLM có thể đoán sai; ý này chỉ lấy tối đa 2 đoạn):

1. Với mỗi truy vấn `q` của ý: chạy `analyze(q)` (Ch.17) rồi tầng 1 RRF như P (`first_stage`, k_first 50). Mã luật nhắc thẳng trong **câu gốc** (`refs` của `analyze(câu gốc)`) được đưa vào hạt giống của mọi ý.
2. Gộp các danh sách tầng 1 của ý bằng RRF (k 10, trọng số đều) thành danh sách `L_i`.
3. `build_context` trên `L_i` với `m = 3, e = 2, n_seed = 2`, cạnh THAM_CHIEU + QUY_DINH_CHI_TIET chiều ra (như P).
4. **Ý loại `phat`:** chạy thêm một lần mở rộng **chiều vào** (`chieu_vao = True`) từ 2 đoạn đầu của `L_i`, chỉ giữ đích thuộc văn bản Nghị định (doc_id bắt đầu bằng `ND`), tối đa 2 đoạn. Lý do: hành vi cấm nằm ở Luật, mức phạt nằm ở Nghị định trỏ ngược về Luật. Ghi `ly_do.chieu = "vao_phat"`.
5. Ngữ cảnh ý `i` tối đa **4 đoạn** (ý `trong_luat = false`: 2 đoạn). Mỗi đoạn ghi `y_id`.
6. Gộp ngữ cảnh các ý theo thứ tự ý, bỏ trùng (đoạn xuất hiện ở nhiều ý giữ ở ý đầu, ghi thêm `y_id` phụ), **tối đa 12 đoạn**.
7. Giới hạn `num_ctx`: giữ cơ chế cắt đã có, cắt từ ý cuối lên; không bao giờ cắt đoạn đầu tiên của mỗi ý.
8. **Câu chỉ có 1 ý và 1 truy vấn trùng câu gốc** (gồm kế hoạch dự phòng): dùng đúng ngữ cảnh của P (m 5, e 3, n_seed 3) – giữ quyết định đã duyệt.

## 4. B3 – Trả lời theo khung

### 4.1 Prompt B3 (`SYSTEM_V3` – thay bản hiện tại)

```
Bạn là trợ lý tra cứu pháp luật Việt Nam về bảo vệ dữ liệu cá nhân và an ninh mạng.
Bạn nhận: CÂU HỎI của người dân, danh sách CÁC Ý CẦN TRẢ LỜI, và các ĐOẠN LUẬT (mỗi đoạn có mã trong ngoặc vuông
và ghi chú thuộc ý nào).

QUY TẮC BẮT BUỘC:
1. CHỈ dùng thông tin trong ĐOẠN LUẬT. Không dùng kiến thức bên ngoài, không đoán.
2. Trả lời lần lượt TỪNG Ý, đúng thứ tự, mỗi ý mở đầu bằng dòng "Ý <số>: <nội dung ý>".
3. Với mỗi ý có đoạn luật liên quan:
   - Câu đầu nêu quy định trả lời thẳng ý đó, kết thúc bằng mã, ví dụ [L91_2025.D7.K7].
   - Nếu người hỏi kể tình huống: thêm câu "Áp vào trường hợp của bạn: ..." nối tình tiết của người hỏi với quy định,
     câu này cũng phải kết thúc bằng mã của đoạn luật được áp. Chỉ áp những gì đoạn luật nói; không suy ra mức phạt,
     thời hạn hay nghĩa vụ không có nguyên văn.
   - Mỗi ý tối đa 3 câu. Mỗi mã một cặp ngoặc riêng: [A][B]. Chỉ dùng mã có trong ĐOẠN LUẬT.
4. Giữ nguyên ĐIỀU KIỆN, NGOẠI LỆ, CON SỐ (thời hạn, mức phạt) đúng như đoạn luật.
5. Với ý mà không đoạn luật nào đề cập: viết đúng một câu "Các văn bản không quy định về <nội dung ý>."
   KHÔNG dùng câu này cho ý đã có đoạn luật liên quan.
6. Chỉ khi KHÔNG ý nào có đoạn luật liên quan, mới viết đúng câu: "{refusal}"
7. Toàn bộ câu trả lời tối đa 12 câu, tiếng Việt. Không đưa lời khuyên ngoài nội dung văn bản.
```

### 4.2 Phần người dùng của prompt B3 (`build_prompt_v3`)

```
CÁC Ý CẦN TRẢ LỜI:
Ý 1: <noi_dung>
Ý 2: <noi_dung>
...

ĐOẠN LUẬT:

[<mã>] (thuộc Ý 1[, Ý 3]) [(được dẫn chiếu từ <hạt giống>)]
<doan_day_du(mã)>
...

CÂU HỎI: <câu gốc>

TRẢ LỜI:
```

### 4.3 Tách câu trả lời theo ý (`tach_theo_y`)

Bằng regex dòng `^Ý\s*(\d+)\s*[:.]`. Mỗi ý lấy phần chữ đến trước dòng "Ý" tiếp theo. Nếu không tìm thấy dòng "Ý" nào, coi cả bài là một khối không phân ý (`phan_y = false`); K1 sẽ báo lỗi.

## 5. B4 – Kiểm tra và chính sách sinh lại

### 5.1 Kiểm tra

- **E1–E8, W1–W4:** `citation_check` như P, trên **cả bài** (bỏ các dòng tiêu đề "Ý n: …" trước khi kiểm, để chúng không bị tính là câu khẳng định thiếu mã).
- **K1 – đủ ý:** mỗi ý trong kế hoạch có một khối trả lời. Thiếu ý → lỗi K1.
- **K2 – ý có ngữ cảnh mà không có mã:** ý `trong_luat = true`, ngữ cảnh của ý khác rỗng, mà khối của ý không có mã nào → ghi ý đó vào `y_thieu_can_cu`.
- **K3 – cả bài 0 mã khi có ngữ cảnh:** ngữ cảnh khác rỗng mà cả bài không có mã nào và không phải câu từ chối cố định → lỗi K3.

### 5.2 Chính sách (theo thứ tự, dừng khi đạt hoặc hết `max_goi_llm`)

1. Bản nháp đầu (lưu riêng như P, để đo "trước kiểm tra").
2. **K2 có ý:** với từng ý trong `y_thieu_can_cu`, tìm lại bằng truy vấn **chưa dùng** theo thứ tự: truy vấn thứ 2 của ý → `noi_dung` của ý → bỏ qua nếu đã dùng hết. Thay ngữ cảnh của ý đó, rồi trả lời lại cả bài (1 lần). Ghi `tim_lai = [y_id, …]`.
3. **E1–E8 hoặc K1 hoặc K3:** sinh lại 1 lần với ghi chú chặt (như `strict` của P), thêm dòng: "Trả lời đủ từng ý; ý nào có đoạn luật thì phải nêu quy định kèm mã."
4. **Vẫn không đạt E1–E8:** dự phòng **theo từng ý**: với mỗi ý `trong_luat = true` có ngữ cảnh, trích nguyên văn đoạn đầu tiên của ý (`generate_extractive` cho từng ý); ý còn lại ghi câu "Các văn bản không quy định về …". Trạng thái `du_phong`.
5. K2 còn sau khi đã tìm lại: **không** sinh lại thêm; giữ kết quả, ghi cờ `y_thieu_can_cu`.

### 5.3 Trạng thái cuối

- `tra_loi`: có ít nhất một câu kèm mã và đạt E1–E8.
- `du_phong`: dùng bước 5.2.4.
- `tu_choi`: không câu nào có mã (chỉ có câu từ chối cố định hoặc toàn câu "không quy định").

## 6. Cấu hình (`LegalQAPlus`, mặc định tắt)

| Khóa | Mặc định | Ý nghĩa |
|---|---|---|
| `tach_cau` | False | bật B1–B4 |
| `prompt` | "v2" | "v3" khi bật |
| `max_y` | 4 | số ý tối đa |
| `max_truy_van` | 2 | truy vấn mỗi ý |
| `m_y, e_y, n_seed_y` | 3, 2, 2 | đồ thị cho mỗi ý |
| `doan_moi_y` | 4 (ý ngoài luật: 2) | |
| `max_doan` | 12 | tổng ngữ cảnh |
| `phat_chieu_vao` | True | mở rộng chiều vào cho ý loại `phat` |
| `max_tokens_plus` | 900 | như đã duyệt |
| `max_goi_llm` | 4 | tổng số lần gọi LLM mỗi câu |
| `luu_y_thuc_te` | False | khối "Lưu ý thực tế" – **chưa làm**, chờ GVHD |

Công tắc trong app bật `tach_cau = True, prompt = "v3"`; các khóa khác theo bảng.

## 7. Nhật ký (Gỡ lỗi và file kết quả)

Kết quả của mỗi câu thêm khối `p_plus`:

```json
{"ke_hoach": {...}, "ke_hoach_du_phong": false,
 "truy_van_da_dung": {"1": ["..."], "2": ["..."]},
 "ngu_canh_theo_y": {"1": ["mã", ...], "2": [...]},
 "kiem": {"K1": true, "K2_y_thieu": [], "K3": true},
 "tim_lai": [], "so_lan_goi_llm": 2,
 "thoi_gian_ms": {"hieu": 0, "tim": 0, "tra_loi": 0, "kiem": 0},
 "bi_cat_max_tokens": false, "doan_bi_cat_num_ctx": []}
```

App hiển thị: bảng kế hoạch (ý, loại, trong luật, truy vấn); bảng ngữ cảnh có cột "ý"; kết quả K1–K3; số lần gọi LLM; thời gian từng bước.

## 8. Test (LLM giả, BM25, không `--gia_vector`, không đọc `qa_test.jsonl`)

1. B1: JSON đúng; JSON trong khối mã; thiếu khóa; `loai` lạ; 0 ý; 5 ý; truy vấn rỗng → dự phòng; LLM lỗi → dự phòng.
2. B2: thứ tự gộp theo ý; bỏ trùng giữ ý đầu; ≤ 4 đoạn/ý, ≤ 2 cho ý ngoài luật, ≤ 12 tổng; ý `phat` gọi chiều vào và chỉ giữ đích `ND…`; câu 1 ý + truy vấn trùng câu gốc → ngữ cảnh giống P.
3. B3: prompt có khối "CÁC Ý CẦN TRẢ LỜI" và ghi chú "(thuộc Ý n)"; `tach_theo_y` với 3 ý, thiếu ý, không có dòng "Ý".
4. B4: K2 → tìm lại bằng truy vấn chưa dùng, đúng 1 lần; K3 → sinh lại; E-lỗi → dự phòng theo ý; tổng số gọi LLM không vượt 4; trạng thái đúng 3 trường hợp ở 5.3; dòng "Ý n:" không bị W1.
5. Hồi quy: P+ tắt → giống P trên 5 câu dev (test cũ giữ nguyên); `ma_bam_chot --kiem`.

## 9. Điều kiện xong

- `python -m pytest -q tests` qua hết; `python scripts/ma_bam_chot.py --kiem` báo khớp.
- Commit tiếng Việt không dấu, push `streamlit_app`.
- Bắc chạy thử bằng Qwen thật **3 câu dev đã thấy** (câu demo web lừa đảo, 2 câu thử 06/11) và gửi Gỡ lỗi. Đây chỉ là kiểm tra chạy được, **không** phải đánh giá; đánh giá theo `ke_hoach.md`.
