# R7 – Phân tích lỗi trích xuất cạnh (error taxonomy)

> **BẢN NHÁP do Claude soạn – chờ Phúc duyệt, sau đó Minh duyệt** (đề bài: `Huong_dan_viet_paper_KG_v3/07_R7_Phan_tich_loi_canh.docx`).
> Trạng thái phụ thuộc:
> - **R5 chưa có** (chờ sheet chấm của Minh): mục 4 (lỗi trong mẫu chấm) và mục 3.3 còn trống, sinh tự động khi có nhãn.
> - **R6 dùng bản v4** (`reports/phanhoi/R6_phan_tich_v4/`). Các file đọc tay (`decree_scope_manual.csv`, `goi_y_doc_tay.csv`, `phan_loai.csv`) do Claude bên Minh đọc; Minh chưa tự xác nhận. Khi R6 chốt, chạy lại mục 3.
>
> Đồ thị: `kg-v1.0` = commit `c19cf7d`. Mọi mã đơn vị dưới đây là mã thật trong `data/graph/`.

## 1. Lỗi phát hiện và sửa trước khi đóng băng

Đây là những lỗi tìm ra và sửa trong lúc phát triển (R1), trước khi đóng băng. Số "trước" lấy từ đồ thị trước R1 (`9cff513`) và bản trước Thay đổi 3 (`59187b8`, lưu ở `reports/R1_refs_truoc_thay_doi_3.csv`).

| Chỉ số | Trước R1 | Sau Thay đổi 2 | kg-v1.0 |
|---|---|---|---|
| Cạnh sai đã biết trong `refs.csv` | 38 | 19 | 0 |
| `QUY_DINH_CHI_TIET` (tới L91 / L116) | 18 (0 / 18) | 18 (0 / 18) | 62 (16 / 46) |
| Unresolved `khong ton tai trong corpus` | 41 | 24 | 2 |
| Unresolved `van ban ngoai corpus` | 76 (80 sau Thay đổi 1) | 115 | 115 |

### 1.1 Phạm vi văn bản ở điều sửa đổi luật khác – 19 cạnh sai
- **Hiện tượng:** `L116_2025.D43` sửa đổi 17 luật khác; câu dẫn mỗi khoản ghi rõ luật bị sửa ("… của Luật Bảo vệ quyền lợi người tiêu dùng số 19/2023/QH15 như sau:"). Bộ trích gán mọi dẫn chiếu không ghi tên văn bản bên dưới vào chính L116.
- **Ví dụ:** `L116_2025.D43.K2.Pa → L116_2025.D19.K1` ("khoản 1 và khoản 3 Điều 19"), đích đúng là Điều 19 của Luật 19/2023/QH15 (ngoài corpus).
- **Luật gây lỗi:** mặc định "không ghi tên văn bản thì thuộc văn bản nguồn" (nay là `R_REF_CUNG_VB`). Cả 19 cạnh đều là `THAM_CHIEU` (`reports/R1_d43_before.csv`).
- **Sửa:** luật mới `R_SCOPE_INHERIT` (kế thừa phạm vi từ câu dẫn cấp gần nhất có "của Luật … số X"). Kết quả: 19 cạnh ra khỏi đồ thị, dẫn chiếu chuyển thành `NGOAI:<số hiệu>`; "không tồn tại" 41 → 24.

### 1.2 Nhầm văn bản ở dẫn chiếu liên văn bản – 17 cạnh sai nằm im
Không kiểm tra tự động nào bắt được, vì đích sai vẫn là đơn vị có thật trong nghị định nguồn. Phát hiện khi đọc tay các dòng "không tồn tại" cùng câu. R6 cũng đã tìm độc lập đủ 17 cạnh này trước R1.

| Mẫu câu | Số cạnh | Ví dụ (sai → đúng) | `rule_id` gây lỗi |
|---|---|---|---|
| Tên văn bản đứng cuối danh sách cách bởi ";" | 9 | `ND356_2025.D1 → ND356_2025.D6.K3` → đúng `L91_2025.D6.K3` | `R_REF_CUNG_VB` |
| Câu dẫn cấp cha gọi luật bằng tên, không số hiệu | 7 | `ND343_2026.D1.K1.Pb → ND343_2026.D22` → đúng `L116_2025.D22.K4` (còn sai cấp vì "Khoản" viết hoa đầu câu) | `R_REF_CUNG_VB` |
| Hai cụm nối bằng "hoặc" | 1 | `ND333_2026.D3.K6 → ND333_2026.D7` → đúng `L116_2025.D7` | `R_REF_CUNG_VB` |

**Sửa:** `R_REF_PHAM_VI_LAN` lan tên văn bản qua ";" và "hoặc"; luật mới `R_SCOPE_INHERIT_TEN`; nhận "Điểm"/"Khoản" viết hoa; nhận phạm vi sau "và biện pháp thi hành".

### 1.3 Dạng liệt kê – 2 cạnh sai và nhiều dẫn chiếu bị sót
- **Nhân chéo "điểm P khoản A và khoản B"** (2 cạnh sai, `R_REF_DIEU_NAY`): `ND330_2026.D35.K6 → ND330_2026.D35.K4.Pc` và `ND330_2026.D43.K4.Pa → ND330_2026.D43.K2.Pa`. Khoản B không có đủ các điểm được nêu, nên đích đúng là cả khoản B (`D35.K4`, `D43.K2`). Cùng lỗi này sinh 9 dòng "không tồn tại" (ví dụ `ND330_2026.D58.K3.Pa`, trong khi khoản 3 không có điểm).
- **Mục "[điểm …] khoản N," đứng trước một cụm có "Điều" bị bỏ sót**: "khoản 2, khoản 3 Điều 2" chỉ sinh khoản 3; "điểm a khoản 1, điểm c khoản 2, khoản 3 Điều 28" chỉ sinh khoản 3. Sau khi sửa có thêm 39 cạnh `THAM_CHIEU` (32 ở NĐ 330), phần lớn từ các mục liệt kê đứng trước. Độ đúng của các cạnh này do R3 đo, không khẳng định ở đây (31 dòng ngoài phiếu đọc tay đã được kiểm 2 lượt khi duyệt R1: 30 đúng, 1 thô).

### 1.4 `QUY_DINH_CHI_TIET` bỏ sót do Điều 1 nêu phạm vi theo cách khác
- Trước R1: 18 cạnh, **0 cạnh tới Luật 91**, dù NĐ 356 Điều 1 quy định chi tiết 16 điểm của Luật 91. Bản đọc tay Điều 1 của R6 có 62 cặp → bộ trích chỉ bắt 18/62 (29,0%).
- Nguyên nhân: các lỗi ở 1.2 (đích bị gán về chính nghị định) và cách xác định mệnh đề "quy định chi tiết" bị cắt ở dấu ";". Mục cuối `ND356_2025.D1 → L91_2025.D38.K4` tuy trỏ đúng văn bản nhưng vẫn mang loại `THAM_CHIEU`.
- Sau sửa: 62/62 cặp. **Đây không phải recall độc lập**: luật trích được sửa trên chính các Điều 1 mà R6 dùng làm chuẩn. W5 phải nói rõ; số 18/62 dùng cho W7.

### 1.5 Một lỗi do chính bản sửa gây ra, đã bắt được
Bản sửa đầu tiên của `R_SCOPE_INHERIT_TEN` làm sai `ND333_2026.D25.K1.Pc → Điều 24`. Câu dẫn cấp cha chỉ *nhắc* "Điều 34 của Luật An ninh mạng", không khai báo phạm vi. So sánh trước/sau từng dòng (`scripts/r1_so_sanh_thay_doi_3.py`) phát hiện ra lỗi này. Luật được thu hẹp về câu dẫn có "quy định chi tiết / hướng dẫn", kèm test.

## 2. Lỗi đã biết còn trong kg-v1.0 (ghi trước khi có nhãn R3)

| Loại (theo đề R7) | Mã thật | `rule_id` | Ghi chú |
|---|---|---|---|
| UY_QUYEN – tên cơ quan dính đuôi câu | `ND329_2026.D11.K4.Pa → CQ:Bộ trưởng Bộ Công an quyết định hoặc ủy quyền việc`; tương tự `.Pb` (Bộ Quốc phòng) | `R_UY_QUYEN_GIAO` | Mẫu bắt tên cơ quan kéo dài tới động từ "ban hành". 44 cạnh `UY_QUYEN` có 4 tên cơ quan; R6 gộp về 3 tên chuẩn (`agency_names.csv`) |
| Dạng liệt kê – đích thô | `ND330_2026.D16.K4.Pc → ND330_2026.D16.K1` | `R_REF_DIEU_NAY` | Dấu phẩy thừa trong "điểm a, b, c, d, đ, e, khoản 1" → lấy cả khoản (có điểm a–g) |
| Dạng liệt kê – đích thô song song | `ND330_2026.D64.K1.Pe → L91_2025.D9` (bên cạnh cạnh đúng `→ L91_2025.D9.K2`) | `R_REF_TEN_VB` | Dấu phẩy trong "khoản 2, Điều 9 Luật …"; có từ trước R1; nằm trong mẫu R3 (`P022`) |
| Dạng liệt kê – mơ hồ | `ND330_2026.D37.K9.Pb → D37.K4.Pb, K4.Pc, K5.Pb, K5.Pc` | `R_REF_DIEU_NAY` | Người duyệt nghiêng về "cả khoản 5"; giữ nguyên |
| Phạm vi văn bản (câu sửa đổi, tên luật sau mệnh đề khác) | `L116_2025.D43.K14 → L116_2025.D29.K8` (unresolved "không tồn tại"); đúng là `NGOAI:69/2025/QH15` | `R_REF_CUNG_VB` | Ngoài corpus, không mất cạnh |
| Lỗi của văn bản gốc | `ND330_2026.D11.K4 → D11.K1.Pdd` (khoản 1 không có điểm đ); `ND330_2026.D42.K3` tự dẫn chiếu; `ND356_2025.D27.K1.Pa → D26.K1` (điều kiện thật nằm ở Điều 22) | `R_REF_DIEU_NAY`, `R_REF_VB_NAY` | Bộ trích làm đúng theo chữ |
| QUY_DINH_CHI_TIET – phạm vi chỉ thấy qua nội dung | `L91_2025.D8.K7`, `L116_2025.D27.K5`, `L116_2025.D31.K2` | – | Điều 1 không nêu; R6 xác định qua nội dung (NĐ 330 Đ6, TT 47, NĐ 329). Giới hạn của phương pháp, không phải lỗi luật |

## 3. Ảnh hưởng tới R6

### 3.1 Lỗi sửa trước đóng băng đổi hẳn kết luận độ phủ uỷ quyền
Chạy chính script R6 của Minh (bản v4, không sửa) trên ba phiên bản đồ thị bằng `python scripts/r7_anh_huong_r6.py`; số liệu ở `reports/R7_anh_huong_r6.json`. Trạng thái **tự động** của 35 điểm uỷ quyền trong hai luật:

| Trạng thái tự động | Trước R1 | Sau Thay đổi 2 | kg-v1.0 | Đọc tay (R6) |
|---|---|---|---|---|
| Đã có văn bản quy định chi tiết (`DA_QDCT`) | 10 | 10 | 31 | 32 |
| Một phần (`MOT_PHAN`) | 1 | 1 | 0 | 2 |
| Chỉ có dẫn chiếu (`CO_DAN_CHIEU`) | 7 | 7 | 0 | 0 |
| Chưa liên kết (`CHUA_LIEN_KET`) | 17 | 17 | 4 | 1 |
| Riêng Luật 91: `DA_QDCT` | **0/18** | 0/18 | **17/18** | 18/18 |

- 21 điểm đổi trạng thái tự động, đều thành `DA_QDCT` (17 điểm thuộc Luật 91), ví dụ `L91_2025.D6.K3`, `L91_2025.D20.K7`, `L116_2025.D22.K4`.
- Nếu không sửa, R6 sẽ kết luận "Luật 91 chưa được hướng dẫn trong corpus". Đây đúng là lỗi mà đề R6 cảnh báo.
- Thay đổi 2 (Điều 43) không đổi kết quả R6.
- Trên toàn bảng 44 điểm uỷ quyền, số điểm có trạng thái tự động khớp đọc tay tăng từ 20 lên 41. 3 điểm còn lệch là 3 điểm "chỉ thấy qua nội dung" ở mục 2.

### 3.2 Lỗi đã biết còn lại (mục 2) không đổi kết quả R6
- Tên cơ quan dính đuôi câu: R6 đã chuẩn hoá trước khi thống kê.
- `ND330_2026.D64.K1.Pe → L91_2025.D9`: là dẫn chiếu liên văn bản tới cấp cha của điểm uỷ quyền `L91_2025.D9.K5`, nhưng điểm này đã `DA_QDCT` nên không đổi.
- `D16.K4.Pc`, `D37.K9.Pb`: dẫn chiếu trong NĐ 330, không chạm điểm uỷ quyền.

### 3.3 Từ nhãn R5
Sinh tự động trong mục 4 (dòng "Ảnh hưởng tới R6"). Mỗi cạnh `UY_QUYEN` / `QUY_DINH_CHI_TIET` bị chấm sai được liệt kê cùng điểm uỷ quyền bị ảnh hưởng.

## 4. Lỗi trong mẫu chấm (từ R5)

Quy trình:
1. `python scripts/r5_tinh.py chot`
2. `python scripts/r7_phan_tich_loi.py goi_y`
3. Phúc điền `loai_loi_chot` trong `data/danh_gia/r7_phan_loai.csv`
4. `python scripts/r7_phan_tich_loi.py bang`

<!-- R7_BANG_TU_DONG -->
*(Chưa có nhãn R5.)*
<!-- /R7_BANG_TU_DONG -->

## 5. Ghi chú cho paper (W5, W7)
- Ví dụ mạnh nhất cho W7 là mục 1: lỗi phạm vi văn bản (38 cạnh sai) phát hiện và sửa trước khi đóng băng, kèm số trước / sau và ảnh hưởng tới R6 (Luật 91: 0 → 17/18).
- Recall của `QUY_DINH_CHI_TIET` sau sửa không độc lập (mục 1.4).
- Precision và recall của W5 đo trên `kg-v1.0`, tức đã sau các sửa ở mục 1. Không trộn số "trước sửa" vào kết quả chính.
