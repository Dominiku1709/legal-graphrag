# Báo cáo phương pháp – bài toán, hệ đề xuất, baseline, LLM, token và chống ảo giác

**Đề tài:** GraphRAG-Enhanced Fine-tuned PhoBERT for Legal QA
**Bản:** làm thử, đi kèm gói `legal-graphrag` rc7 (corpus-v1.0-rc6: `units.jsonl` giống rc5, `documents.json` thêm lớp lịch sử)
**Ngày:** 03/10/2026
**Người thực hiện:** Nguyễn Lê Hoài Bắc (Ch.17–20), dùng corpus và đồ thị của Phúc, khung truy hồi của Minh
**Phản hồi bằng báo cáo này:** 8 ý góp ý của thầy (bảng ở mục 0)

> **Đọc trước.** Mọi con số trong báo cáo được chạy thật trên corpus 12 văn bản. Có hai giới hạn:
> 1. Bộ câu hỏi dùng ở đây là **bộ thử 49 câu, chưa duyệt**, gồm 20 câu mẫu của tài liệu và 29 câu do Claude soạn. Bộ này chỉ dùng để chạy thử đường ống, **không** dùng làm kết quả RQ.
> 2. Môi trường làm thử không có khoá API LLM và không tải được mô hình từ HuggingFace. Vì vậy:
>    - Phần gọi LLM và phần mô hình vector đã viết xong mã, đã kiểm bằng LLM giả lập và máy chủ API giả chạy cục bộ (`tests/test_llm_backends.py`). Nhóm chạy thật bằng notebook Colab kèm theo (mục 8).
>    - Bộ sinh câu trả lời được thay bằng bộ **trích nguyên văn** (extractive).
>    - Truy hồi tầng 1 chỉ dùng **BM25**.

---

## 0. Trả lời từng ý góp ý

| # | Ý của thầy | Trả lời ngắn | Mục | Trạng thái |
|---|---|---|---|---|
| 1 | Tính toán truyền đi bao nhiêu token | Một lần gọi của hệ đề xuất: **khoảng 1,0–1,1 nghìn token vào** (đếm theo bộ tách từ của Qwen3, Gemini, GPT). Nếu đếm theo bộ tách từ tốn nhất (cl100k) là 1,6 nghìn. Đầu ra khoảng **50–300 token**. Một passage đưa vào PhoBERT trung bình 65–94 token; 0,1–2,2% passage vượt 256 token. | §6 | Đã đo. Số của Claude và PhoBERT là ước lượng; đã có script đo thật |
| 2 | Dự kiến dùng LLM nào | **Gemini 2.5 Flash** (API) và **Qwen3-8B** (mô hình mở, tự chạy). Chốt sau khi chạy thử 20 câu dev. | §5 | Đề xuất kèm tiêu chí |
| 3 | Chưa có baseline | **Truy hồi:** 4 baseline đã chạy (BM25, TF-IDF, LSA, RRF); 4 baseline vector có script chạy trên Colab. **Đầu–cuối:** 2 baseline B0, B1. | §4 | Truy hồi đã chạy; phần LLM chờ khoá API/GPU |
| 4 | 2 baseline, triển khai trên 2 mô hình | **B0** hỏi thẳng LLM, **B1** RAG chuẩn. Mỗi baseline chạy trên **cả 2 LLM** ở ý 2, so với hệ đề xuất **P** và bản P bỏ đồ thị. | §4.2 | Mã xong, đã kiểm bằng LLM giả |
| 5 | Viết lại bài toán | Định nghĩa đầu vào, tri thức, đầu ra, 5 ràng buộc của một câu trả lời hợp lệ; tách thành 2 bài toán con. | §1 | Xong |
| 6 | Đầu ra gồm thông tin nào | JSON gồm: trạng thái, câu trả lời có mã, trích dẫn (vị trí, nguyên văn, hiệu lực), kết quả kiểm tra, ngữ cảnh, token, thời gian. Đã cài trong `pipeline.py`. | §3 | Xong, có ví dụ chạy thật |
| 7 | Phương pháp đề xuất | 6 bước. Truy hồi lai có lọc hiệu lực, rồi đính kèm passage theo đồ thị, rồi LLM sinh câu trả lời có ràng buộc. Câu trả lời đi qua **kiểm tra 7 loại lỗi**, sinh lại một lần nếu không đạt, cuối cùng là dự phòng trích nguyên văn. | §2 | Đã cài. PhoBERT fine-tune và re-ranker chờ phần của Minh |
| 8 | Chứng minh hệ thống không bị ảo giác | Không hệ thống nào chứng minh được "không ảo giác" tuyệt đối. Báo cáo chứng minh 3 điều: (a) **theo thiết kế**, không câu trả lời nào còn lỗi mà bộ kiểm tra phát hiện được; (b) **bộ kiểm tra bắt được** lỗi cài sẵn, đo theo từng loại; (c) **đo tỷ lệ còn sót** trên LLM thật bằng người chấm, kèm cận trên. | §7 | (a), (b) đã chạy; (c) có quy trình và công cụ |

---

## 1. Phát biểu bài toán (viết lại)

### 1.1 Đầu vào, tri thức, đầu ra

**Đầu vào**
- Một câu hỏi `q` bằng tiếng Việt tự nhiên. Câu hỏi có thể viết tắt ("dlcn", "NĐ 356"), không dấu, nhắc thẳng điều khoản ("khoản 1 Điều 23"), hoặc nhắc mốc thời gian.
- Ngày áp dụng `t`. Mặc định là ngày hỏi; nếu câu hỏi có mốc thời gian thì lấy mốc đó.

**Tri thức có sẵn**
- **Corpus `C`** gồm 4.487 đơn vị pháp lý của 12 văn bản (Luật 91/2025, Luật 116/2025, 9 nghị định, 1 thông tư). Đơn vị được lồng theo thứ bậc 7 cấp của Luật 64/2025; 12 văn bản hiện dùng 5 cấp: Chương, Mục, Điều, Khoản, Điểm. Mỗi đơn vị `u` có:
  - mã duy nhất (vd. `L91_2025.D23.K1`);
  - nguyên văn;
  - đơn vị cha;
  - văn bản chứa nó, kèm khoảng hiệu lực `[hiệu lực từ, hết hiệu lực]`.
- Từ corpus tách ra **4.056 passage**: các Khoản, Điểm, và Điều có nội dung riêng.
- **Đồ thị `G`** có 4.563 nút (16 nút văn bản, gồm 4 văn bản lịch sử chỉ có metadata). Cạnh gồm:
  - `THUOC` (con → cha);
  - 891 cạnh tham chiếu: `THAM_CHIEU` 825, `UY_QUYEN` 44, `QUY_DINH_CHI_TIET` 18, `THAM_CHIEU_VB` 4 (tới văn bản cũ). Trong đó **86 cạnh nối giữa hai văn bản** khác nhau trong corpus (nghị định → luật);
  - quan hệ văn bản: `HUONG_DAN` 11, `THAY_THE` 4, `CAN_CU` 1, `BAN_HANH` 16; các cạnh khác: `KE_TIEP` 3.452, `DINH_NGHIA` 54.

**Đầu ra** `y = (a, S, z)`
- `a` là câu trả lời gồm các câu khẳng định `c₁ … cₙ`.
- `S ⊆ C` là tập trích dẫn.
- `z ∈ {tra_loi, du_phong, tu_choi}` là trạng thái. Đặc tả đầy đủ ở §3.

### 1.2 Câu trả lời hợp lệ: 5 ràng buộc

Gọi `K(q, t) ⊆ C` là ngữ cảnh hệ thống đã truy hồi và đưa cho LLM. Câu trả lời hợp lệ khi thoả cả 5 ràng buộc:

| Ràng buộc | Phát biểu | Kiểm tự động bằng |
|---|---|---|
| R1 Có căn cứ | Mỗi câu khẳng định `cₖ` gắn ít nhất một mã `s ∈ S` | W1 |
| R2 Căn cứ có thật và đã được đọc | Mọi `s ∈ S` tồn tại trong `C` và thuộc `K(q, t)`, hoặc là cấp cha của một đơn vị trong `K(q, t)` | E1, E2 |
| R3 Còn hiệu lực | Văn bản chứa `s` có hiệu lực tại ngày `t` | E3 |
| R4 Trung thành với căn cứ | Nội dung `cₖ` suy ra được từ nguyên văn các `s` nó trích: con số, phủ định, chủ thể khớp; có từ ngữ trong căn cứ | E4, E5, E6, E7 (một phần; phần còn lại do người chấm) |
| R5 Biết từ chối | Nếu `K(q, t)` không chứa căn cứ thì `a` là câu từ chối cố định | Đo trên câu ngoài phạm vi |

**Ảo giác** trong đề tài này là mọi vi phạm R1–R4: bịa mã, trích sai chỗ, sai con số, đảo nghĩa, gán nội dung cho căn cứ không chứa nó, dùng văn bản hết hiệu lực.

### 1.3 Tách thành hai bài toán con

| Bài toán con | Nhiệm vụ | Độ đo chính | RQ |
|---|---|---|---|
| **P1 – Truy hồi có cấu trúc** | Tìm `K(q, t)` nhỏ (5–8 passage) mà vẫn chứa tập căn cứ vàng `G*(q)`, kể cả căn cứ chỉ tìm được qua dẫn chiếu, và loại văn bản hết hiệu lực | Recall@k, MRR@10, nDCG@10; độ phủ căn cứ chính và căn cứ đầy đủ | RQ1 (PhoBERT fine-tune), RQ2 (đồ thị), RQ4 (hiệu lực) |
| **P2 – Sinh câu trả lời có ràng buộc** | Từ `K(q, t)` sinh `a` thoả R1–R5, đúng và đủ ý so với đáp án | Trích dẫn P/R, tỷ lệ câu trả lời có lỗi kiểm chứng, đúng con số, từ chối đúng/nhầm, điểm người chấm | RQ3 (kiểm tra trích dẫn) |

Bài toán khó hơn tra cứu thông thường ở 4 điểm:
1. Câu trả lời đầy đủ thường nằm ở **nhiều văn bản**: luật đặt nguyên tắc, nghị định quy định chi tiết và mức phạt.
2. Văn bản **dẫn chiếu chéo**, ví dụ "theo quy định tại điểm b khoản 2 Điều 25 của Luật An ninh mạng".
3. **Hiệu lực thay đổi theo thời gian**: Luật An ninh mạng 2018 hết hiệu lực từ 01/7/2026.
4. **Sai một con số hay một chữ "không" là sai luật.**

---

## 2. Phương pháp đề xuất

![Kiến trúc hệ đề xuất](docs/hinh/kien_truc.png)

| Bước | Làm gì | Tham số | Mã nguồn | Trạng thái |
|---|---|---|---|---|
| ① Tiền xử lý (Ch.17) | Chuẩn hoá Unicode và dấu; mở rộng viết tắt; tìm mã điều khoản nhắc thẳng; nhận văn bản được nhắc (12 văn bản + 3 văn bản cũ cho câu bẫy); suy ra ngày áp dụng; đoán loại câu hỏi | — | `query_preprocess.py` | Đã chạy |
| ② Truy hồi tầng 1 (Ch.13–16) | BM25 và bi-encoder PhoBERT fine-tune chạy song song, trộn bằng RRF, **lọc văn bản không có hiệu lực tại ngày `t`** (hiệu lực từ ≤ t < hết hiệu lực), (re-ranker), lấy top 5. Nếu không còn passage nào có hiệu lực thì từ chối luôn, không gọi LLM | RRF k = 60; m = 5 | `retrievers.py`, `graph_retrieval.build_context` | BM25 đã chạy; bi-encoder và re-ranker chờ Minh |
| ③ Mở rộng đồ thị (Ch.18) | Lấy 3 passage đầu làm hạt giống, đi 1 bước theo `THAM_CHIEU`/`QUY_DINH_CHI_TIET` (cả sang văn bản khác). **Giữ nguyên thứ hạng tầng 1** và **đính kèm** tối đa 3 passage; mỗi passage đính kèm ghi lý do (từ hạt giống nào) để LLM biết vì sao nó có mặt | n_seed = 3, e = 3 | `graph_retrieval.py`, `extract_refs.py` | Đã chạy |
| ④ Sinh câu trả lời (Ch.19) | Prompt gồm vai trò, 5 quy tắc bắt buộc, các đoạn luật có mã, câu hỏi, ngày áp dụng. Mỗi câu khẳng định kết thúc bằng `[mã]`. Không đủ căn cứ thì viết đúng câu từ chối | max_tokens 600; temperature 0 nếu mô hình cho phép | `answer_gen.py`, `llm_backends.py` | Mã xong; chờ khoá/GPU |
| ⑤ Kiểm tra trích dẫn | Chặn nếu có lỗi E1–E7, cảnh báo W1–W3 (bảng dưới) | Ngưỡng E6 = 0,35 | `citation_check.py` | Đã chạy; có test cho mọi kiểm tra mới (E2 cấp cha, E3 theo ngày, E4 quy đổi tiền, E5, E6, E7, W1, W3) |
| ⑥ Sinh lại / dự phòng | Không đạt thì sinh lại **đúng 1 lần** với nhắc nhở chặt hơn. Vẫn không đạt thì trả **nguyên văn** passage kèm mã (trạng thái `du_phong`) | — | `pipeline.py` | Đã chạy (LLM giả lập, §7.3) |

**Bộ kiểm tra trích dẫn.** E1–E4, W1–W2 có từ tài liệu hướng dẫn. Các kiểm tra còn lại được bổ sung trong đợt này, theo nhiệm vụ 19.3.

| Mã | Kiểm tra | Mức |
|---|---|---|
| E1 | Mã không tồn tại trong đồ thị (bịa mã) | chặn |
| E2 | Mã không thuộc ngữ cảnh đã đưa LLM. Trích **cấp cha** của passage trong ngữ cảnh thì được; trích cấp con mà LLM không được thấy thì không | chặn |
| E3 | Mã thuộc văn bản không có hiệu lực tại ngày áp dụng (đã hết, hoặc chưa có hiệu lực) | chặn |
| E4 | Con số trong câu (thời hạn, số tiền, tỷ lệ, số lần, độ tuổi) không có trong căn cứ. **Quy đổi** "5 triệu đồng" = "5.000.000 đồng" | chặn |
| E5 *(mới)* | Đảo phủ định: câu nói "không được X" mà căn cứ chỉ có "được X", hoặc ngược lại. Xét trong cùng mệnh đề; bỏ qua "không gian", "không quân"… | chặn |
| E6 *(mới)* | Nội dung gần như không có trong căn cứ: tỷ lệ từ nội dung của câu có mặt trong căn cứ < 0,35 (gắn mã thật cho nội dung bịa) | chặn |
| E7 *(mới)* | Chủ thể hoặc cơ quan cụ thể trong câu (bên kiểm soát, bên xử lý, Bộ Công an, Bộ Quốc phòng…) không có trong căn cứ | chặn |
| W1 | Câu khẳng định không có mã. Bỏ qua câu ≤ 4 từ như "Có.", "Không." | cảnh báo |
| W2 | Tỷ lệ từ của câu có mặt trong căn cứ nằm trong [0,35; 0,5) | cảnh báo |
| W3 *(mới)* | Căn cứ có ngoại lệ ("trừ trường hợp…") nhưng câu trả lời không nhắc ngoại lệ nào | cảnh báo |

"Căn cứ" dùng để đối chiếu một mã gồm: tên Điều, câu dẫn của các cấp cha, nội dung của chính mã, và nội dung mọi cấp con. Lý do: khi trích "khoản 2" thì nội dung thật nằm ở các điểm của nó, còn điều kiện thường nằm ở câu dẫn cấp cha.

**Điểm mới so với RAG chuẩn (B1)**
1. **Truy hồi lai** dùng PhoBERT fine-tune trên dữ liệu pháp lý (RQ1).
2. **Đồ thị dùng ở chế độ đính kèm.** Thứ hạng tầng 1 giữ nguyên; passage được dẫn chiếu được thêm vào kèm lý do, kể cả khi nằm ở văn bản khác (RQ2).
3. **Lọc theo ngày áp dụng** (RQ4).
4. **Kiểm tra trước khi trả lời.** Câu trả lời đến tay người dùng chỉ có thể đã qua 7 kiểm tra, là nguyên văn, hoặc là câu từ chối (RQ3, §7).

---

## 3. Đầu ra: hệ thống trả ra những thông tin gì

### 3.1 Đặc tả (một câu hỏi → một bản ghi JSON)

| Trường | Kiểu | Ý nghĩa | Dùng cho |
|---|---|---|---|
| `question`, `as_of` | chuỗi | Câu hỏi gốc; ngày áp dụng thực tế đã dùng để lọc hiệu lực | hiển thị, RQ4 |
| `trang_thai` | `tra_loi` / `du_phong` / `tu_choi` | `tra_loi`: câu trả lời do LLM viết, đã qua kiểm tra. `du_phong`: LLM không qua kiểm tra nên trả nguyên văn. `tu_choi`: không có căn cứ | người dùng biết mức tin cậy |
| `answer` | chuỗi | Câu trả lời; mỗi câu khẳng định có `[mã]`; cuối có dòng miễn trừ "Thông tin chỉ nhằm tra cứu, không thay thế tư vấn pháp lý." | hiển thị |
| `citations[]` | danh sách | Với mỗi mã được trích: `id`, `vi_tri` dạng người đọc ("khoản 3 Điều 20 NĐ 333/2026"), `van_ban` (tên đầy đủ), `text` (**nguyên văn**), `status`, `hieu_luc_tu`, `nguon` (`tang1`/`do_thi`), `ly_do` (nếu đến từ đồ thị: hạt giống, cạnh) | người dùng tự đối chiếu |
| `check` | đối tượng | `dat`, `loi` [(mã lỗi, số câu, chi tiết)], `canh_bao`, `trich_dan` | minh bạch, RQ3 |
| `first` | đối tượng | Bản nháp đầu tiên của LLM và kết quả kiểm tra của nó, trước khi sinh lại hay dự phòng | đo "trước kiểm tra" (RQ3) |
| `context[]` | danh sách | Các passage đã đưa LLM: `id`, `nguon`, `ly_do` | gỡ lỗi, RQ2 |
| `analysis` | đối tượng | Kết quả tiền xử lý: câu đã chuẩn hoá, mã nhắc thẳng, văn bản được nhắc, ngày, loại câu hỏi | gỡ lỗi |
| `tries`, `fallback` | số, bool | Số lần gọi LLM; có phải dự phòng không | chi phí, RQ3 |
| `usage` | đối tượng | `model`, `in_tok`, `out_tok` (**số do nhà cung cấp báo về**), tham số đã dùng (temperature, thinking) | chi phí, tái lập |
| `ms` | đối tượng | Thời gian truy hồi và tổng | hiệu năng |

Mỗi lần hỏi còn ghi một dòng vào `logs/qa_log.jsonl` (câu hỏi, trạng thái, mã trích, lỗi, token, thời gian) để phân tích lỗi ở Ch.22.

### 3.2 Ví dụ chạy thật

Câu T020: *"Log hệ thống dùng cho việc điều tra phải giữ lại tối thiểu mấy tháng?"* File đầy đủ: `thu_nghiem/ket_qua/vi_du_dau_ra.json`, sinh bằng `python thu_nghiem/vi_du_dau_ra.py`; thời gian `ms` thay đổi theo lần chạy. Bản rút gọn:

```json
{
 "as_of": "2026-10-03", "trang_thai": "du_phong",
 "answer": "Theo các quy định liên quan: Dữ liệu nhật ký hệ thống quy định tại khoản 2 Điều này phải được lưu trữ đầy đủ, liên tục tối thiểu 12 tháng; ... [ND333_2026.D22.K3]. Nhật ký hệ thống để phục vụ điều tra, xử lý hành vi vi phạm pháp luật về an ninh mạng ... được lưu trữ tối thiểu là 12 tháng [ND333_2026.D20.K3].\n\nThông tin chỉ nhằm tra cứu, không thay thế tư vấn pháp lý.",
 "citations": [{"id": "ND333_2026.D20.K3", "vi_tri": "khoản 3 Điều 20 NĐ 333/2026",
                "van_ban": "Nghị định số 333/2026/NĐ-CP quy định chi tiết ... Luật An ninh mạng",
                "text": "Nhật ký hệ thống để phục vụ điều tra, ... được lưu trữ tối thiểu là 12 tháng.",
                "status": "con_hieu_luc", "hieu_luc_tu": "2026-08-19", "nguon": "tang1", "ly_do": null}, "..."],
 "context": [{"id": "ND333_2026.D22.K3", "nguon": "tang1"}, {"id": "ND333_2026.D20.K3", "nguon": "tang1"}, "... 3 passage tầng 1 khác",
             {"id": "ND333_2026.D22.K2", "nguon": "do_thi"},
             {"id": "L116_2025.D25.K2.Pb", "nguon": "do_thi", "ly_do": {"hat_giong": "ND333_2026.D20.K3", "qua": "L116_2025.D25.K2.Pb"}}],
 "check": {"dat": true, "loi": [], "canh_bao": []}, "tries": 1, "fallback": false,
 "usage": {"model": "extractive", "in_tok": 0, "out_tok": 0}, "ms": {"retrieval": 16.6, "total": 18.2}
}
```

- Trạng thái là `du_phong` vì bản làm thử dùng bộ trích nguyên văn thay cho LLM.
- Đồ thị đã đính kèm **điểm b khoản 2 Điều 25 Luật An ninh mạng**. Đó là căn cứ mà nghị định dẫn chiếu tới, BM25 không tự tìm ra, và cũng là căn cứ bổ trợ của đáp án.

Khi có LLM, câu trả lời mong đợi có dạng sau. Câu này viết tay theo đúng quy tắc của prompt và **đã cho chạy qua bộ kiểm tra thật**:

> Nhật ký hệ thống phục vụ điều tra, xử lý hành vi vi phạm pháp luật về an ninh mạng phải được lưu trữ tối thiểu 12 tháng [ND333_2026.D20.K3]. Đây là quy định chi tiết cho điểm b khoản 2 Điều 25 Luật An ninh mạng [L116_2025.D25.K2.Pb]. → **đạt**, trạng thái `tra_loi`.
>
> Bản bị lỗi: "… tối thiểu **24 tháng** [ND333_2026.D20.K3]. **Bộ Quốc phòng** quy định chi tiết việc lưu trữ [L116_2025.D25.K2.Pb]." → **E4** (24 tháng không có trong căn cứ) và **E7** (Bộ Quốc phòng không có trong căn cứ). Hệ thống sinh lại; nếu vẫn lỗi thì trả nguyên văn.

Giao diện chatbot (Ch.20) hiển thị: câu trả lời; danh sách căn cứ, bấm vào xem nguyên văn và hiệu lực; nhãn trạng thái ("Đã kiểm tra căn cứ" / "Trích nguyên văn" / "Không tìm thấy căn cứ"); cảnh báo W nếu có; dòng miễn trừ.

---

## 4. Baseline

### 4.1 Baseline truy hồi (bài toán con P1) – đã chạy

Corpus 4.056 passage; 47 câu thử có căn cứ. Nguồn: `thu_nghiem/ket_qua/truy_hoi.md`.

| Hệ thống | R@1 | R@5 | R@10 | MRR@10 | nDCG@10 | R@5 KTC 95% |
|---|---|---|---|---|---|---|
| **BM25** | 0,337 | **0,539** | 0,667 | 0,438 | 0,481 | [0,40; 0,68] |
| TF-IDF | 0,266 | 0,496 | 0,560 | 0,369 | 0,411 | [0,35; 0,64] |
| LSA-128 | 0,191 | 0,351 | 0,447 | 0,270 | 0,311 | [0,22; 0,49] |
| RRF(BM25, LSA) | 0,223 | 0,348 | 0,539 | 0,309 | 0,358 | [0,21; 0,48] |

- BM25 là mức sàn mạnh nhất. Trộn BM25 với một vector "nghèo" (LSA) làm kết quả **kém đi** (R@5 −0,191). Vì vậy bi-encoder phải đủ tốt thì RRF mới có lợi; đây là lý do RQ1 cần thiết.
- R@5 của BM25 trên 19 câu về Luật 91 là 0,439. Tài liệu hướng dẫn (Ch.21) báo 0,596 khi corpus chỉ có Luật 91. Corpus 12 văn bản làm truy hồi khó hơn rõ rệt.
- 15/47 câu BM25 không có căn cứ nào trong top-10. Ví dụ: "lộ dữ liệu khách hàng" so với "vi phạm quy định bảo vệ dữ liệu cá nhân". Đây là khoảng cách từ vựng mà mô hình vector cần lấp.

**Baseline vector (chạy trên Colab):** `thu_nghiem/colab_dense.py`
- `bkai-foundation-models/vietnamese-bi-encoder`: PhoBERT đã huấn luyện cho truy hồi.
- `intfloat/multilingual-e5-base`.
- `BAAI/bge-m3`.
- `vinai/phobert-base-v2` chưa fine-tune.
- Mỗi mô hình chạy đơn lẻ và RRF với BM25. Chạy cùng bộ câu hỏi, cùng độ đo, cùng kiểm định ghép cặp.
- Mô hình fine-tune của Minh thêm vào bằng `--them <đường dẫn>`.

**GraphRAG so với BM25 cùng ngân sách passage** (RQ2, minh hoạ trên bộ thử)

| Nhóm câu | Số câu | Phủ căn cứ chính: BM25 → +đồ thị | Phủ căn cứ đầy đủ: BM25 → +đồ thị |
|---|---|---|---|
| Tất cả | 47 | 0,582 → 0,560 | 0,497 → 0,522 |
| Cần đồ thị | 9 | 0,593 → 0,481 | **0,430 → 0,559** |
| Không cần đồ thị | 38 | 0,579 → 0,579 | 0,513 → 0,513 |

- Đồ thị tăng độ phủ đầy đủ ở nhóm cần đồ thị và không ảnh hưởng nhóm còn lại.
- Đánh đổi: ở nhóm cần đồ thị, đối chứng BM25 được thêm passage, nên đôi khi tìm ra căn cứ chính mà bản đồ thị bỏ lỡ.
  - Đồ thị tăng độ phủ đầy đủ ở 4 câu (Q005, Q008, T014, T020) và làm giảm ở 1 câu (T029). Độ phủ căn cứ chính giảm ở 2 câu (Q009, T029).
  - Với 9 câu, chưa kết luận được. RQ2 thật cần khoảng 80–100 câu đa bước.

### 4.2 Hai baseline đầu–cuối × hai LLM (bài toán con P2)

Cách hiểu ý 4 của thầy: **2 baseline**, mỗi baseline **triển khai trên 2 mô hình LLM**, so với hệ đề xuất trên cùng 2 LLM đó. Mọi cấu hình dùng **cùng bộ câu hỏi, cùng LLM, cùng tham số sinh**. B1 và P dùng **cùng system prompt**, nên khác biệt chỉ nằm ở truy hồi và kiểm tra.

| Cấu hình | Truy hồi | Đồ thị | Lọc hiệu lực | Kiểm tra + sinh lại + dự phòng | Trả lời câu hỏi nào |
|---|---|---|---|---|---|
| **B0** Hỏi thẳng LLM | không (LLM tự nhớ; prompt có danh sách 12 văn bản và cách ghi mã) | — | — | không (chỉ chạy kiểm tra **để đo**) | LLM biết gì về luật mới 2025–2026? |
| **B1** RAG chuẩn | 5 passage đầu của tầng 1 | không | không | không (chỉ đo) | Truy hồi đơn thuần giúp được bao nhiêu? |
| P − đồ thị (loại bỏ) | như P | **không** (e = 0) | có | có | Đóng góp riêng của đồ thị (RQ2) |
| **P** Hệ đề xuất | tầng 1 (m = 5) | đính kèm ≤ 3 | có | có | — |
| P (nháp đầu) | — | — | — | bản nháp đầu của P, **trước** kiểm tra | Đóng góp riêng của bộ kiểm tra (RQ3) |

Hai LLM: **LLM-A = Gemini 2.5 Flash** (API), **LLM-B = Qwen3-8B** (tự chạy). Tổng là 4 cấu hình gọi LLM × 2 mô hình. Bảng kết quả `danh_gia_llm.py` in cho mỗi mô hình gồm:
- trích dẫn P/R kèm KTC 95%;
- tỷ lệ con số đúng;
- tỷ lệ mã bịa;
- tỷ lệ câu trả lời có lỗi kiểm chứng kèm KTC;
- W1, từ chối nhầm/đúng;
- token vào/ra (số nhà cung cấp báo);
- tỷ lệ sinh lại/dự phòng;
- McNemar cho các cặp B1–B0, P–B1, P–(P−đồ thị), P–(nháp đầu).

Lệnh chạy:
```bash
python thu_nghiem/chay_llm.py --qa data/qa/qa_test.jsonl --models gemini:gemini-2.5-flash vllm:Qwen/Qwen3-8B
python thu_nghiem/danh_gia_llm.py
```

**Đã chạy thử** với bộ trích nguyên văn thay LLM (`llm_extractive.md`): 49/49 câu chạy hết đường ống, 0 lỗi kiểm chứng. Trích dẫn P = 0,245, R = 0,379. B1 = P vì bộ trích nguyên văn chỉ lấy 2 passage đầu, không bao giờ dùng tới passage đồ thị. Hai con số này chỉ cho thấy đường ống chạy đúng, **không phải kết quả**. Chúng minh hoạ nhận xét của tài liệu: *hợp lệ ≠ đúng*.

---

## 5. LLM dự kiến sử dụng

### 5.1 Tiêu chí

| Tiêu chí | Vì sao quan trọng với đề tài |
|---|---|
| Chất lượng tiếng Việt pháp lý | Câu trả lời phải giữ đúng thuật ngữ, điều kiện, ngoại lệ |
| Tuân thủ định dạng trích dẫn | Đặt `[mã]` sau mỗi câu là điều kiện để kiểm tra tự động hoạt động |
| Tái lập | Cần cố định phiên bản mô hình và đặt được temperature = 0, tắt chế độ suy nghĩ. Không phải mô hình nào cũng cho phép: Claude từ Opus 4.7 trở đi báo lỗi khi đặt temperature; GPT-5 (mô hình suy luận) không nhận temperature; Google khuyên giữ temperature mặc định với Gemini 3 |
| Chi phí, quyền truy cập | Sinh viên phải chạy được: có gói miễn phí hoặc chi phí thấp, hoặc tự chạy trên Colab |
| Dữ liệu ra ngoài | Đề tài nói về Luật Bảo vệ dữ liệu cá nhân, nên cần có một phương án chạy cục bộ, không gửi câu hỏi ra ngoài |

### 5.2 Đề xuất

| Vai trò | Mô hình | Lý do | Cách chạy |
|---|---|---|---|
| **LLM-A (API)** | **Gemini 2.5 Flash**, hoặc bản Flash ổn định mới nhất lúc chạy; ghi đúng chuỗi phiên bản | Nhóm đã có quyền truy cập Gemini API (có gói miễn phí rate-limited để thử); giá thấp ($0,30/$2,50 mỗi triệu token); đặt được temperature = 0 và thinking_budget = 0, nên tái lập tốt và không tốn token suy nghĩ | `gemini:<tên>`, khoá `GEMINI_API_KEY` trong Colab Secrets |
| **LLM-B (mở)** | **Qwen3-8B**, chế độ không suy nghĩ | Trọng số mở (Apache-2.0), hỗ trợ tiếng Việt, cửa sổ 32K token (prompt của ta < 2,5K). Chạy cục bộ nên dữ liệu không ra ngoài, tái lập tuyệt đối (greedy, seed). Đúng hướng "mô hình mở cục bộ" mà tài liệu nêu | vLLM trên Colab L4/A100; bản `Qwen3-8B-AWQ` trên T4 |
| Dự phòng / kiểm tra độ bền | Claude Haiku 4.5 ($1/$5) hoặc Sonnet 5 ($2/$10); GPT-5 mini | Nếu Gemini không ổn định định dạng, hoặc thầy muốn thêm một mô hình thương mại thứ hai | `anthropic:` / `openai:` (đã cài) |

**Chốt mô hình trước khi chạy test** (nhiệm vụ 19.1)
1. Chạy 20 câu dev với từng ứng viên.
2. Chọn theo bốn tiêu chí: tỷ lệ tuân thủ định dạng mã, tỷ lệ đạt kiểm tra ngay lần đầu, từ chối đúng, thời gian.
3. Ghi biên bản và chuỗi phiên bản vào `experiments.csv`.
4. Không đổi mô hình sau khi đã xem kết quả test.
5. Chạy lặp 3 lần trên 50 câu để báo độ dao động (quan trọng với mô hình không cho đặt temperature).

Giá và tên mô hình thay đổi nhanh. Giá Claude lấy từ trang chính thức. Giá Gemini/OpenAI lấy từ trang tổng hợp bên thứ ba ngày 01/10/2026 và 21/8/2026; **phải đối chiếu trang chính thức trước khi đưa vào luận văn** (nguồn ở cuối báo cáo).

---

## 6. Số token truyền đi và chi phí

Chi tiết: `thu_nghiem/ket_qua/token.md`; số liệu từng câu: `token_tung_cau.csv`. Đếm bằng bộ tách từ thật của từng họ mô hình, chạy offline:
- `o200k` (GPT-4o/5);
- `qwen3`;
- `llama3`;
- `gemma3`: cùng bảng từ vựng với Gemini 2.0 trở đi;
- `cl100k`: tạm dùng cho Claude, vì Anthropic không công bố bộ tách từ; số thật đo bằng API `count_tokens` miễn phí, script `dem_token_claude.py`.

### 6.1 Một lần gọi LLM (trung bình/câu)

| Thành phần | o200k (GPT) | qwen3 | gemma3 (Gemini) | cl100k (tạm cho Claude) |
|---|---|---|---|---|
| System prompt B1/P | 228 | 225 | 230 | 361 |
| System prompt B0 (kèm danh sách 12 văn bản) | 777 | 853 | 849 | 1.155 |
| **Đầu vào B0** | 825 | 905 | 901 | 1.224 |
| **Đầu vào B1** (5 passage) | 924 | 968 | 970 | 1.476 |
| **Đầu vào P** (5 + ≤ 3 passage + ngày) | **1.031** | **1.086** | **1.091** | **1.638** |
| Đầu vào P – P95 / max | 1.421 / 1.442 | 1.464 / 1.545 | 1.454 / 1.527 | 2.271 / 2.457 |
| Đầu ra (theo đáp án mẫu) | 55 | 62 | 63 | 84 |

- Một passage trung bình khoảng 102–113 token (cl100k: 177), P95 khoảng 178–194.
- P đưa trung bình 5,65 passage/câu, trong đó 0,65 passage từ đồ thị.
- Mỗi mã trích dẫn tốn 11–18 token.
- Prompt dài nhất 2,5 nghìn token, rất xa cửa sổ ngữ cảnh của mọi mô hình đang xét, nên không cần cắt ngữ cảnh.
- System prompt của B1/P chỉ 225–361 token, dưới ngưỡng tối thiểu để hưởng prompt caching (khoảng 1.024 token trở lên, tuỳ nhà cung cấp).
- Đầu ra thật của LLM có thể dài hơn đáp án mẫu (tối đa 6 câu), nên bảng chi phí tính thêm kịch bản 300 token.

**Công thức:** chi phí/câu = (1 + tỷ lệ sinh lại) × (token vào × giá vào + token ra × giá ra) / 10⁶. Với P, giả định tỷ lệ sinh lại 20% (đo thật khi chạy). Trần xấu nhất (sinh lại 100%, đầu ra 600 token) bằng khoảng 2–3 lần.

### 6.2 Chi phí một lượt đánh giá (250 câu test × 4 cấu hình gọi LLM, một mô hình)

| Mô hình | Giá vào / ra (USD/triệu token) | Một lượt, đầu ra như đáp án mẫu | Một lượt, đầu ra 300 token |
|---|---|---|---|
| Claude Sonnet 5 | 2 / 10 | 4,16 USD | 6,54 USD |
| Claude Haiku 4.5 | 1 / 5 | 2,08 USD | 3,27 USD |
| Gemini 3 Flash | 0,50 / 3 | 0,76 USD | 1,54 USD |
| **Gemini 2.5 Flash** | 0,30 / 2,50 | **0,50 USD** | **1,15 USD** |
| GPT-5 mini | 0,25 / 2 | 0,38 USD | 0,92 USD |
| **Qwen3-8B tự chạy** | 0 | thời gian GPU Colab | — |

- Tổng token đầu vào cho một lượt là khoảng 1,0–1,1 triệu (Qwen/GPT/Gemini) hoặc 1,6 triệu (cl100k).
- **Chi phí không phải yếu tố quyết định.** Chạy lặp 3 lần × 2 mô hình API đắt nhất trong bảng vẫn dưới khoảng 40 USD.

### 6.3 Token phía PhoBERT (truy hồi, Ch.15)

PhoBERT giới hạn 256 token, đã gồm `<s>` và `</s>`. Ước lượng trên 4.056 passage đã tách từ:
- trung bình 65 token (đếm theo từ) đến 94 token (đếm theo âm tiết);
- P95 từ 114 đến 167;
- chỉ **0,1–2,2% passage dài hơn 256 token**; theo ước lượng cao là 88 passage, trong đó 69 thuộc NĐ 327.

Hệ quả cho phần của Minh: giữ `max_len = 256` là đủ; với số ít passage dài, cắt đuôi hoặc chia cửa sổ 256 token chồng 64 token. Số thật đo bằng `colab_dense.py --chi-dem-token`.

---

## 7. Chứng minh hệ thống không bị ảo giác

### 7.1 Đặt đúng mệnh đề cần chứng minh

Không có phương pháp nào chứng minh được một LLM **không bao giờ** ảo giác. Luận văn nên chứng minh ba mệnh đề **kiểm chứng được**:

- **M1 – Đảm bảo theo thiết kế.** Mọi câu trả lời đến tay người dùng thuộc đúng một trong ba dạng:
  - câu trả lời của LLM **đã qua cả 7 kiểm tra E1–E7**;
  - **nguyên văn** passage kèm mã;
  - câu **từ chối**.

  Hai dạng sau trung thành với căn cứ theo định nghĩa. Vì vậy không câu trả lời nào còn mang lỗi mà bộ kiểm tra phát hiện được.
- **M2 – Bộ kiểm tra bắt được các loại ảo giác đã liệt kê.** Mỗi loại có tỷ lệ phát hiện đo được, kèm khoảng tin cậy, và không báo động nhầm trên câu trả lời sạch.
- **M3 – Tỷ lệ ảo giác còn lại trên LLM thật là nhỏ và có cận trên.** Đo bằng người chấm độc lập, so với B0 và B1.

### 7.2 Đã chạy: M1 và M2 (không cần LLM)

`thu_nghiem/thu_ao_giac.py` → `thu_nghiem/ket_qua/ao_giac.md`. Thí nghiệm tất định, chạy lại cho ra đúng cùng số.

**(A) Báo động nhầm trên 96 câu trả lời sạch.** Gồm 47 đáp án mẫu với ngữ cảnh chuẩn, và 49 câu trả lời trích nguyên văn với ngữ cảnh truy hồi thật.
- **0/96 bị chặn nhầm** (KTC 95% 0–4%).
- Có 3 cảnh báo, đều đúng bản chất: hai câu không có mã trong đáp án mẫu, và một câu tóm ý.

**(B) Cài lỗi có kiểm soát.** Mỗi câu trả lời sạch được cài **một** lỗi mà LLM hay mắc, rồi cho qua bộ kiểm tra.

| Loại lỗi cài | Số ca | Bị chặn | KTC 95% | Chặn nếu chỉ có E1–E4 (bộ ban đầu) |
|---|---|---|---|---|
| H1 Bịa mã không tồn tại | 96 | **100%** | 96–100% | 100% |
| H2 Trích mã có thật nhưng ngoài ngữ cảnh (thường là khoản/điểm kế bên) | 96 | **100%** | 96–100% | 100% |
| H3 Sai con số | 39 | **100%** | 91–100% | 100% |
| H9 Trích văn bản hết hiệu lực (giả lập trạng thái) | 96 | **100%** | 96–100% | 100% |
| H5 Đảo phủ định | 74 | **86%** | 77–92% | 0% |
| H7 Bịa nội dung nhưng gắn mã thật | 96 | **90%** | 82–94% | 6% |
| H8 Đổi chủ thể / cơ quan | 60 | **53%** | 41–65% | 0% |
| H4 Bỏ mã ở một câu | 95 | cảnh báo 98% (W1) | — | 0% |
| H6 Lược ngoại lệ "trừ…" | 9 | cảnh báo 56% (W3) | — | 0% |

Ba kiểm tra bổ sung E5, E6, E7 nâng tỷ lệ chặn của ba loại ảo giác "ngữ nghĩa nông" (H5, H7, H8) từ 0–6% lên 53–90%, và **không** tăng báo động nhầm ở (A).

**(C) Toàn đường ống với LLM giả lập cố tình sai.**
- LLM giả lập luôn sai ở lần đầu (xoay vòng 6 loại lỗi) và sai 50% ở lần sinh lại.
- Kết quả trên 49 câu:
  - 36 câu `tra_loi` (qua kiểm tra ở lần đầu hoặc sau khi sinh lại);
  - 13 câu `du_phong`;
  - **0 câu** còn lỗi mà bộ kiểm tra phát hiện được, đúng như M1.
- **5/49 câu (10%) vẫn mang lỗi đã cài** (3 H8, 2 H7). Đây là phần lỗi ngữ nghĩa mà kiểm tra theo luật không thấy. Con số này phụ thuộc tỷ lệ lỗi của LLM giả lập, nên chỉ chứng minh cơ chế, không phải ước lượng cho LLM thật.

**Giới hạn của kiểm tra tự động** (phải ghi trong luận văn):
- Đổi giữa hai chủ thể **cùng có mặt** trong căn cứ thì không bắt được, ví dụ định nghĩa nêu cả bên kiểm soát lẫn bên xử lý.
- Đổi chủ thể chung ("cá nhân" ↔ "tổ chức") không bắt được.
- Lược điều kiện chỉ được cảnh báo.
- Diễn đạt sai nghĩa nhưng giữ nguyên từ ngữ không bắt được.
- Đây là lý do cần M3.

### 7.3 Cần chạy: M3 trên LLM thật

1. **Đo tự động trên test (khoảng 250 câu)**, cho B0, B1, P − đồ thị, P (nháp đầu), P trên cả 2 LLM. Chỉ số chính:
   - tỷ lệ câu trả lời có lỗi kiểm chứng (E1–E7);
   - tỷ lệ mã bịa trên tổng số mã;
   - tỷ lệ con số đúng.

   Giả thuyết:
   - B0 bịa mã và sai số nhiều nhất, vì các văn bản 2025–2026 có thể nằm sau mốc dữ liệu huấn luyện của LLM;
   - P (nháp đầu) ít lỗi hơn B1 nhờ ngữ cảnh tốt hơn;
   - P cuối cùng có 0 lỗi kiểm chứng theo M1.

   Kiểm định McNemar dạng chính xác (nhị thức trên các cặp bất đồng). Đo cả **cái giá** của M1: tỷ lệ dự phòng và từ chối nhầm.
2. **Người chấm** (Ch.21, `src/human_eval.py`):
   - Lấy khoảng 100 câu, phân tầng theo loại câu, lấy câu trả lời của B1 và P trên cùng LLM.
   - Phiếu ẩn tên hệ thống, trộn thứ tự.
   - Hai người chấm độc lập (Phúc, Bắc) và nên có một người ngoài (sinh viên luật).
   - Rubric 0/1/2: `dung_noi_dung`, `giu_dieu_kien`, `trich_dan_ho_tro`, `tra_loi_dung_trong_tam`.
   - Câu trả lời **có ảo giác** khi `trich_dan_ho_tro = 0` hoặc `dung_noi_dung = 0`.
   - Báo cáo kappa có trọng số; chấm lại nếu kappa < 0,6.
3. **Báo cáo cận trên.** Nếu `k` trong `n` câu trả lời P bị chấm là có ảo giác, báo tỷ lệ `k/n` kèm cận trên Clopper–Pearson một phía 95%:

   | n | k = 0 | k = 1 | k = 2 | k = 3 | k = 5 |
   |---|---|---|---|---|---|
   | 50 | 5,8% | 9,1% | 12,1% | 14,8% | 19,9% |
   | 100 | **3,0%** | 4,7% | 6,2% | 7,6% | 10,2% |
   | 150 | 2,0% | 3,1% | 4,1% | 5,1% | 6,9% |

   Ví dụ câu viết trong luận văn: *"Trên 100 câu trả lời do người chấm, P có 0 câu ảo giác, nên tỷ lệ ảo giác ≤ 3,0% với độ tin cậy 95%; B1 có x câu (y%); McNemar p = …"*
4. **Câu bẫy (RQ4 và R5).** Gồm câu ngoài phạm vi (khoảng 5% test) và câu hỏi nhắc văn bản cũ (Luật ANM 2018, NĐ 13/2023). Các văn bản cũ chỉ có metadata, không có toàn văn: nhóm quyết định không đưa toàn văn vì đã hết hiệu lực. Đo ba tỷ lệ:
   - từ chối đúng câu ngoài phạm vi;
   - nêu đúng văn bản đã hết hiệu lực và văn bản thay thế (hệ thống tự thêm câu lưu ý; bộ thử đã có 2 câu: T009, T027);
   - câu trả lời dựa vào quy định đang có hiệu lực tại ngày áp dụng.

---

## 8. Việc nhóm cần chạy

| Việc | Ai | Lệnh / file | Ghi chú |
|---|---|---|---|
| Đo token Claude thật | Bắc | `python thu_nghiem/dem_token_claude.py` | API `count_tokens` miễn phí; thay cột cl100k |
| Baseline vector + token PhoBERT | Minh | notebook `thu_nghiem/colab_thu_nghiem.ipynb`, phần 1 | GPU T4 đủ |
| Chạy thử 20 câu dev, chốt LLM và prompt (19.1) | Minh, Bắc | notebook phần 2–3, `--qa data/qa/qa_dev.jsonl` | Ghi biên bản, chuỗi phiên bản |
| Hiệu chỉnh ngưỡng E6 trên dev | Bắc | `NGUONG_E6` trong `citation_check.py` | Mục tiêu: dự phòng ≤ 15% câu đúng |
| Dựng bộ test chính thức (khoảng 250 câu, câu do LLM gợi ý ≤ 30%) | Phúc (chính), cả nhóm | `validate_qa.py` | **Không** dùng bộ thử 49 câu |
| Chạy test một lần, mọi cấu hình × 2 LLM (21.2) | Minh | `chay_llm.py`, `danh_gia_llm.py` | Commit kế hoạch trước khi chạy |
| Chấm người, kappa (21.3) | Phúc, Bắc + 1 người ngoài | `src/human_eval.py make/score` | §7.3 bước 2–3 |

Khoá API chỉ đặt trong biến môi trường hoặc Colab Secrets. Không ghi khoá vào mã nguồn, notebook hay tin nhắn.

---

## 9. Giới hạn của bản làm thử

1. Bộ câu hỏi thử 49 câu chưa duyệt; 29 câu do LLM gợi ý. KTC rất rộng.
2. Chưa gọi LLM thật. Mọi số liệu về chất lượng câu trả lời mới chỉ là của bộ trích nguyên văn hoặc của LLM giả lập.
3. Tầng 1 chỉ dùng BM25. Hệ đề xuất đầy đủ cần bi-encoder fine-tune; GraphRAG phụ thuộc chất lượng hạt giống.
4. Số token Claude và PhoBERT là ước lượng (đã có script đo thật). Giá Gemini/OpenAI lấy từ trang bên thứ ba.
5. Corpus không có toàn văn văn bản hết hiệu lực: lớp lịch sử chỉ có metadata, theo quyết định của nhóm. Bộ lọc theo ngày đã được kiểm với trường hợp **chưa có hiệu lực** (test); trường hợp đơn vị **hết hiệu lực** mới kiểm bằng giả lập. Vì vậy RQ4 đo ở mức văn bản: nêu đúng văn bản cũ đã hết hiệu lực và văn bản thay thế.
6. Bộ kiểm tra theo luật không bắt được ảo giác ngữ nghĩa sâu (§7.2). Có thể bổ sung kiểm tra suy diễn (NLI tiếng Việt hoặc LLM làm giám khảo) như việc mở rộng.

---

## Phụ lục A. Những gì đã thay đổi trong mã nguồn (so với tài liệu hướng dẫn)

| File | Thay đổi |
|---|---|
| `src/citation_check.py` | Thêm E5, E6, E7, W3. Đối chiếu với "căn cứ đầy đủ" (`unit_texts`: tên Điều + câu dẫn cha + nội dung + cấp con). Quy đổi số tiền. E2 chấp nhận trích cấp cha. W1 bỏ ngoại lệ "Theo các quy định…" (lỗ hổng: LLM có thể mở đầu câu bằng cụm này để né W1), chỉ miễn câu ≤ 4 từ. `context_ids=None` cho B0 |
| `src/answer_gen.py` | Thêm prompt B0 (`build_prompt_closed`). `generate_llm` gọi qua `llm_backends`. Bộ trích nguyên văn gắn mã cho **từng câu** của passage |
| `src/llm_backends.py` *(mới)* | Một giao diện cho Anthropic, Gemini, OpenAI, vLLM, Ollama. Đọc khoá từ biến môi trường. Ghi số token do nhà cung cấp báo và tham số đã dùng. Tự lùi về temperature mặc định khi mô hình không cho đặt. Tắt thinking của Qwen3 và Gemini 2.5. Cổng vLLM, OpenAI, Anthropic đã kiểm với máy chủ giả cục bộ; cổng Gemini mới kiểm kiểu tham số |
| `src/pipeline.py` | Đầu ra theo §3 (`trang_thai`, `citations` có vị trí/văn bản/hiệu lực, `first`, `usage`). Tham số `model` (mặc định `gemini:gemini-2.5-flash`), `as_of`. **Lọc hiệu lực theo ngày áp dụng** (trước đây chỉ theo trạng thái cố định) cho cả truy hồi và E3; không còn passage hiệu lực thì từ chối, không gọi LLM. Tách `retrieve()` |
| `src/query_preprocess.py` | Nhận loại câu hỏi "mấy tháng / tối thiểu / tối đa" |
| `src/human_eval.py` | Chép từ repo tham chiếu (phiếu chấm, kappa) |
| `thu_nghiem/*` *(mới)* | `tinh_token.py` + `token/dem_token.mjs`, `dem_token_claude.py`, `chay_llm.py`, `danh_gia_llm.py`, `thu_ao_giac.py`, `colab_dense.py`, `colab_thu_nghiem.ipynb` |
| `tests/` | Thêm `test_kiem_tra_ao_giac.py` (6), `test_chay_llm.py` (4, LLM giả + lọc hiệu lực theo ngày), `test_llm_backends.py` (3, máy chủ giả). Hai dòng của `test_part5.py` được nới vì E6 mới. Tổng: **65 pass, 1 bỏ qua** |

## Phụ lục B. Chạy lại toàn bộ phần làm thử

```bash
pip install -r requirements.txt && pip install anthropic openai google-genai
(cd thu_nghiem/token && npm install)               # bộ tách từ cho tinh_token.py (Node 18+)
python thu_nghiem/chay_truy_hoi.py                 # baseline truy hồi + GraphRAG   -> ket_qua/truy_hoi.md
python thu_nghiem/tinh_token.py                    # token + chi phí                -> ket_qua/token.md
python thu_nghiem/chay_llm.py --models extractive  # đầu–cuối không LLM
python thu_nghiem/danh_gia_llm.py --out thu_nghiem/ket_qua/llm_extractive.md
python thu_nghiem/thu_ao_giac.py                   # chống ảo giác                  -> ket_qua/ao_giac.md
python thu_nghiem/vi_du_dau_ra.py                  # ví dụ đầu ra §3.2              -> ket_qua/vi_du_dau_ra.json
python -m pytest -q tests/                         # 65 pass, 1 bỏ qua
```

## Nguồn tham khảo cho giá và mô hình (truy cập 03/10/2026)

- Giá Claude (chính thức): https://platform.claude.com/docs/en/about-claude/pricing
- Claude `count_tokens`: https://platform.claude.com/docs/en/build-with-claude/token-counting
- Thay đổi tham số lấy mẫu của Claude từ Opus 4.7 (tổng hợp, có dẫn ghi chú phát hành chính thức): https://kingy.ai/ai-launch-tracker/anthropic-deprecates-non-default-sampling-controls-on-newer-claude-models/
- Giá Gemini (bên thứ ba, cập nhật 01/10/2026; đối chiếu https://ai.google.dev/gemini-api/docs/pricing): https://benchlm.ai/google/api-pricing
- Giá OpenAI (bên thứ ba, cập nhật 21/8/2026; đối chiếu https://openai.com/api/pricing): https://morphllm.com/openai-api-pricing
- Qwen3-8B và các mô hình mở cho tiếng Việt (tổng hợp): https://www.siliconflow.com/articles/best-open-source-llm-for-vietnamese
- Gemma 3 dùng chung bộ tách từ với Gemini 2.0: Gemma Team, *Gemma 3 Technical Report*, arXiv:2503.19786
