# R1 – Phiếu đọc tay

> Phiếu mô tả đồ thị **trước** Thay đổi 3. Mọi số dòng "trước sửa" trỏ vào `reports/R1_refs_truoc_thay_doi_3.csv` (bản lưu cố định); số dòng "sau sửa" trỏ vào `data/graph/refs.csv` hiện tại.

Mỗi mục là một câu nguồn. Đọc **Câu gốc**, so với **Bộ trích sinh ra** và **Claude đề xuất**,
rồi ghi kết quả vào 2 file CSV (file này chỉ để đọc, sinh bằng `python scripts/r1_phieu_doc_tay.py`):

- CSV 1 `reports/R1_khong_ton_tai_con_lai.csv`: cột `trang_thai_duyet` → `Phúc đã duyệt` hoặc `Phúc đã sửa` (sửa cả `ly_do_doc_tay`).
- CSV 2 `reports/R1_loi_an_trong_refs.csv`: cột `xac_nhan_doc_tay` → `dung` / `sai - <lý do>` / `mo_ho - <chọn gì>`.
- Cột `sau_sua_luat_trich` cho biết kết quả sau Thay đổi 3.

- **Phần 1**: 19 cạnh sai trong `refs.csv` – so nội dung đích sai với đích đúng (dùng để điền CSV 2).
- **Phần 2**: từng câu nguồn – câu gốc, bộ trích sinh gì, Claude đề xuất gì (dùng để điền CSV 1).

# Phần 1 – 19 cạnh sai trong `refs.csv`

Mỗi cạnh: kiểm (1) dòng refs có đúng cạnh này, (2) đọc cụm gốc, (3) đích nào khớp nghĩa câu nguồn.
Đích đúng phải khớp nghĩa; với điều 'quy định chi tiết' thì đích đúng thường là câu 'Chính phủ quy định …' của luật.

### Cạnh 1 · nhóm `ten_vb_cuoi_danh_sach` · trước sửa: `R1_refs_truoc_thay_doi_3.csv` dòng 826

- **Nguồn** `ND356_2025.D1` — cụm gốc: *khoản 3 Điều 2* (`R_REF_CUNG_VB`)
- ❌ **Đích sai** `ND356_2025.D2.K3`: Cơ quan, tổ chức, cá nhân nước ngoài trực tiếp tham gia hoặc có liên quan đến hoạt động xử lý dữ liệu cá nhân của công dân Việt Nam và người gốc Việt Nam chưa xác định được quốc tịch đang sinh sống tại Việt Nam đã được cấp giấy chứng nhận căn cước.
- ✅ **Đích đúng** `L91_2025.D2.K3`: Dữ liệu cá nhân nhạy cảm là dữ liệu cá nhân gắn liền với quyền riêng tư của cá nhân, khi bị xâm phạm sẽ gây ảnh hưởng trực tiếp đến quyền, lợi ích hợp pháp của cơ quan, tổ chức, cá nhân, thuộc danh mục do Chính phủ ban hành.
- **Sau sửa** (`data/graph/refs.csv`): đích đúng ở dòng 882; cạnh sai đã hết

### Cạnh 2 · nhóm `ten_vb_cuoi_danh_sach` · trước sửa: `R1_refs_truoc_thay_doi_3.csv` dòng 827

- **Nguồn** `ND356_2025.D1` — cụm gốc: *khoản 3 Điều 6* (`R_REF_CUNG_VB`)
- ❌ **Đích sai** `ND356_2025.D6.K3`: Bên kiểm soát dữ liệu cá nhân, bên kiểm soát và xử lý dữ liệu cá nhân không được thiết lập phương thức mặc định đồng ý hoặc tạo ra các chỉ dẫn không rõ ràng, gây hiểu lầm giữa đồng ý và không đồng ý cho chủ thể dữ liệu. Các thiết lập mặc định sẵn có phải đảm b…
- ✅ **Đích đúng** `L91_2025.D6.K3`: Chính phủ quy định trách nhiệm thực hiện hợp tác quốc tế về bảo vệ dữ liệu cá nhân.
- **Sau sửa** (`data/graph/refs.csv`): đích đúng ở dòng 885; cạnh sai đã hết

### Cạnh 3 · nhóm `ten_vb_cuoi_danh_sach` · trước sửa: `R1_refs_truoc_thay_doi_3.csv` dòng 828

- **Nguồn** `ND356_2025.D1` — cụm gốc: *khoản 3 Điều 17* (`R_REF_CUNG_VB`)
- ❌ **Đích sai** `ND356_2025.D17.K3`: Các trường hợp khác ngoài các trường hợp theo quy định tại điểm a, b, c khoản 6 Điều 20 Luật Bảo vệ dữ liệu cá nhân không phải thực hiện quy định về đánh giá tác động chuyển dữ liệu cá nhân xuyên biên giới bao gồm: *(gồm điểm a, b, c, d, đ)*
- ✅ **Đích đúng** `L91_2025.D17.K3`: Chính phủ quy định chi tiết Điều này.
- **Sau sửa** (`data/graph/refs.csv`): đích đúng ở dòng 887; cạnh sai đã hết

### Cạnh 4 · nhóm `ten_vb_cuoi_danh_sach` · trước sửa: `R1_refs_truoc_thay_doi_3.csv` dòng 829

- **Nguồn** `ND356_2025.D1` — cụm gốc: *khoản 7 Điều 21* (`R_REF_CUNG_VB`)
- ❌ **Đích sai** `ND356_2025.D21.K7`: Dịch vụ mã hóa dữ liệu cá nhân trong quá trình truyền tải và lưu trữ.
- ✅ **Đích đúng** `L91_2025.D21.K7`: Chính phủ quy định thành phần hồ sơ, điều kiện, trình tự, thủ tục đánh giá tác động xử lý dữ liệu cá nhân.
- **Sau sửa** (`data/graph/refs.csv`): đích đúng ở dòng 889; cạnh sai đã hết

### Cạnh 5 · nhóm `ten_vb_cuoi_danh_sach` · trước sửa: `R1_refs_truoc_thay_doi_3.csv` dòng 830

- **Nguồn** `ND356_2025.D1` — cụm gốc: *khoản 4 Điều 22* (`R_REF_CUNG_VB`)
- ❌ **Đích sai** `ND356_2025.D22.K4`: Có kết quả đạt yêu cầu đối với hồ sơ đánh giá tác động xử lý dữ liệu cá nhân và hồ sơ đánh giá tác động chuyển dữ liệu cá nhân xuyên biên giới trong trường hợp có chuyển dữ liệu cá nhân xuyên biên giới.
- ✅ **Đích đúng** `L91_2025.D22.K4`: Chính phủ quy định chi tiết Điều này.
- **Sau sửa** (`data/graph/refs.csv`): đích đúng ở dòng 890; cạnh sai đã hết

### Cạnh 6 · nhóm `ten_vb_cuoi_danh_sach` · trước sửa: `R1_refs_truoc_thay_doi_3.csv` dòng 831

- **Nguồn** `ND356_2025.D1` — cụm gốc: *khoản 5 Điều 23* (`R_REF_CUNG_VB`)
- ❌ **Đích sai** `ND356_2025.D23.K5`: Xây dựng quy định về trách nhiệm và quyền hạn của tổ chức trong xử lý dữ liệu cá nhân.
- ✅ **Đích đúng** `L91_2025.D23.K5`: Chính phủ quy định nội dung thông báo vi phạm quy định về bảo vệ dữ liệu cá nhân.
- **Sau sửa** (`data/graph/refs.csv`): đích đúng ở dòng 891; cạnh sai đã hết

### Cạnh 7 · nhóm `ten_vb_cuoi_danh_sach` · trước sửa: `R1_refs_truoc_thay_doi_3.csv` dòng 832

- **Nguồn** `ND356_2025.D1` — cụm gốc: *khoản 3 Điều 27* (`R_REF_CUNG_VB`)
- ❌ **Đích sai** `ND356_2025.D27.K3`: Tổ chức kinh doanh dịch vụ xử lý dữ liệu cá nhân có trách nhiệm nộp lại Giấy chứng nhận đã được cấp cho Cơ quan chuyên trách bảo vệ dữ liệu cá nhân trong thời hạn 05 ngày làm việc kể từ khi nhận được quyết định thu hồi.
- ✅ **Đích đúng** `L91_2025.D27.K3`: Chính phủ quy định chi tiết Điều này.
- **Sau sửa** (`data/graph/refs.csv`): đích đúng ở dòng 892; cạnh sai đã hết

### Cạnh 8 · nhóm `ten_vb_cuoi_danh_sach` · trước sửa: `R1_refs_truoc_thay_doi_3.csv` dòng 833

- **Nguồn** `ND356_2025.D1` — cụm gốc: *khoản 3 Điều 33* (`R_REF_CUNG_VB`)
- ❌ **Đích sai** `ND356_2025.D33.K3`: Hướng dẫn cơ quan, tổ chức, cá nhân về biện pháp, quy trình, tiêu chuẩn, quy chuẩn bảo vệ dữ liệu cá nhân theo quy định của pháp luật.
- ✅ **Đích đúng** `L91_2025.D33.K3`: Chính phủ quy định về điều kiện, nhiệm vụ của bộ phận, nhân sự bảo vệ dữ liệu cá nhân trong cơ quan, tổ chức; tổ chức, cá nhân cung cấp dịch vụ bảo vệ dữ liệu cá nhân; dịch vụ xử lý dữ liệu cá nhân.
- **Sau sửa** (`data/graph/refs.csv`): đích đúng ở dòng 895; cạnh sai đã hết

### Cạnh 9 · nhóm `ten_vb_cuoi_danh_sach` · trước sửa: `R1_refs_truoc_thay_doi_3.csv` dòng 834

- **Nguồn** `ND356_2025.D1` — cụm gốc: *Điều 35* (`R_REF_CUNG_VB`)
- ❌ **Đích sai** `ND356_2025.D35`: Trách nhiệm của Bộ Quốc phòng *(gồm điểm 1, 2, 3, 4)*
- ✅ **Đích đúng** `L91_2025.D35`: Kiểm tra hoạt động bảo vệ dữ liệu cá nhân Việc kiểm tra hoạt động bảo vệ dữ liệu cá nhân được thực hiện theo quy định của Luật này và theo quy định của Chính phủ.
- **Sau sửa** (`data/graph/refs.csv`): đích đúng ở dòng 896; cạnh sai đã hết

### Cạnh 10 · nhóm `cha_goi_luat_bang_ten` · trước sửa: `R1_refs_truoc_thay_doi_3.csv` dòng 792

- **Nguồn** `ND343_2026.D1.K1.Pa` — cụm gốc: *khoản 1 Điều 5* (`R_REF_CUNG_VB`)
- ❌ **Đích sai** `ND343_2026.D5.K1`: Lực lượng chuyên trách bảo vệ an ninh mạng thuộc Bộ Quốc phòng gồm Cục Bảo vệ an ninh Quân đội thuộc Tổng cục Chính trị Quân đội nhân dân Việt Nam và Bộ Tư lệnh Tác chiến không gian mạng.
- ✅ **Đích đúng** `L116_2025.D5.K1.Pa … .Pm (12 điểm)`: Thẩm định an ninh mạng;
- **Sau sửa** (`data/graph/refs.csv`): đích đúng ở dòng 831, 832, 833, 834, 835, 836, 837, 838, 839, 840, 841, 842; cạnh sai đã hết
- Ghi chú: Câu gốc 'Điểm a, b, …, m khoản 1 Điều 5' → đích là 12 điểm của khoản 1 Điều 5 Luật 116

### Cạnh 11 · nhóm `cha_goi_luat_bang_ten` · trước sửa: `R1_refs_truoc_thay_doi_3.csv` dòng 793

- **Nguồn** `ND343_2026.D1.K1.Pa` — cụm gốc: *khoản 2 Điều 8* (`R_REF_CUNG_VB`)
- ❌ **Đích sai** `ND343_2026.D8.K2`: Hệ thống thông tin quân sự thuộc Danh mục hệ thống thông tin quan trọng về an ninh quốc gia phải đáp ứng các tiêu chí, điều kiện bảo đảm an ninh mạng theo quy định của pháp luật và được áp dụng các biện pháp bảo vệ an ninh mạng phù hợp với tính chất, yêu cầu q…
- ✅ **Đích đúng** `L116_2025.D8.K2`: Chính phủ quy định chi tiết tiêu chí xác định cấp độ hệ thống thông tin; quy định thẩm quyền, trình tự, thủ tục xác định cấp độ hệ thống thông tin và biện pháp, trách nhiệm, nghĩa vụ bảo đảm an ninh mạng theo từng cấp độ của hệ thống thông tin.
- **Sau sửa** (`data/graph/refs.csv`): đích đúng ở dòng 843; cạnh sai đã hết

### Cạnh 12 · nhóm `cha_goi_luat_bang_ten` · trước sửa: `R1_refs_truoc_thay_doi_3.csv` dòng 794

- **Nguồn** `ND343_2026.D1.K1.Pa` — cụm gốc: *khoản 4 Điều 25* (`R_REF_CUNG_VB`)
- ❌ **Đích sai** `ND343_2026.D25.K4`: Cung cấp thông tin, tài liệu, dữ liệu điện tử liên quan đến nội dung vi phạm bảo đảm toàn vẹn, đầy đủ, chính xác theo yêu cầu của lực lượng chuyên trách bảo vệ an ninh mạng thuộc Bộ Quốc phòng trong thời hạn không quá 24 giờ, trường hợp khẩn cấp không quá 06 g…
- ✅ **Đích đúng** `L116_2025.D25.K4`: Chính phủ quy định chi tiết khoản 2 và khoản 3 Điều này.
- **Sau sửa** (`data/graph/refs.csv`): đích đúng ở dòng 848; cạnh sai đã hết

### Cạnh 13 · nhóm `cha_goi_luat_bang_ten` · trước sửa: `R1_refs_truoc_thay_doi_3.csv` dòng 795

- **Nguồn** `ND343_2026.D1.K1.Pa` — cụm gốc: *khoản 3 Điều 26* (`R_REF_CUNG_VB`)
- ❌ **Đích sai** `ND343_2026.D26.K3`: Không xóa dấu vết, tiêu hủy dữ liệu hoặc cản trở hoạt động xác minh, điều tra.
- ✅ **Đích đúng** `L116_2025.D26.K3`: Chính phủ quy định chi tiết khoản 2 Điều này; quy định trách nhiệm bảo đảm an ninh dữ liệu.
- **Sau sửa** (`data/graph/refs.csv`): đích đúng ở dòng 849; cạnh sai đã hết

### Cạnh 14 · nhóm `cha_goi_luat_bang_ten` · trước sửa: `R1_refs_truoc_thay_doi_3.csv` dòng 796

- **Nguồn** `ND343_2026.D1.K1.Pa` — cụm gốc: *khoản 3 Điều 29* (`R_REF_CUNG_VB`)
- ❌ **Đích sai** `ND343_2026.D29.K3`: Thông tin giám sát phải được lực lượng chuyên trách bảo vệ an ninh mạng tiếp nhận, phân tích, xử lý và cảnh báo đến các tổ chức, cá nhân liên quan.
- ✅ **Đích đúng** `L116_2025.D29.K3`: Chính phủ quy định việc cấp, tạm đình chỉ, thu hồi giấy phép kinh doanh sản phẩm, dịch vụ an ninh mạng; quy định việc nhập khẩu, xuất khẩu sản phẩm an ninh mạng; quy định việc kinh doanh sản phẩm, dịch vụ an ninh mạng.
- **Sau sửa** (`data/graph/refs.csv`): đích đúng ở dòng 851; cạnh sai đã hết

### Cạnh 15 · nhóm `cha_goi_luat_bang_ten` · trước sửa: `R1_refs_truoc_thay_doi_3.csv` dòng 797

- **Nguồn** `ND343_2026.D1.K1.Pa` — cụm gốc: *khoản 2 Điều 30* (`R_REF_CUNG_VB`)
- ❌ **Đích sai** `ND343_2026.D30.K2`: Lực lượng chuyên trách bảo vệ an ninh mạng có trách nhiệm tiếp nhận, phân tích, xử lý xung đột thông tin trên không gian mạng giữa các tổ chức, cá nhân trong nước và nước ngoài được quy định tại khoản 1 Điều 41 và khoản 1 Điều 42 Nghị định này.
- ✅ **Đích đúng** `L116_2025.D30.K2`: Chính phủ quy định chi tiết khoản 1 Điều này; quy định việc phối hợp giữa các lực lượng bảo vệ an ninh mạng.
- **Sau sửa** (`data/graph/refs.csv`): đích đúng ở dòng 852; cạnh sai đã hết

### Cạnh 16 · nhóm `cha_goi_luat_bang_ten` · trước sửa: `R1_refs_truoc_thay_doi_3.csv` dòng 798

- **Nguồn** `ND343_2026.D1.K1.Pb` — cụm gốc: *Điều 22* (`R_REF_CUNG_VB`)
- ❌ **Đích sai** `ND343_2026.D22`: Nội dung bảo đảm an ninh dữ liệu thuộc phạm vi quản lý của Bộ Quốc phòng Bộ Quốc phòng chủ trì, tổ chức bảo đảm an ninh dữ liệu đối với hệ thống thông tin quân sự, các dữ liệu có ảnh hưởng đến nhiệm vụ quân sự, quốc phòng theo pháp luật về an ninh mạng, dữ liệ… *(gồm điểm 1, 2, 3, 4, 5, 6, 7)*
- ✅ **Đích đúng** `L116_2025.D22.K4`: Chính phủ quy định chi tiết Điều này.
- **Sau sửa** (`data/graph/refs.csv`): đích đúng ở dòng 854; cạnh sai đã hết
- Ghi chú: con sai cap: 'Khoản 4' viet hoa khong bat duoc

### Cạnh 17 · nhóm `ten_vb_cuoi_danh_sach` · trước sửa: `R1_refs_truoc_thay_doi_3.csv` dòng 727

- **Nguồn** `ND333_2026.D3.K6` — cụm gốc: *Điều 7* (`R_REF_CUNG_VB`)
- ❌ **Đích sai** `ND333_2026.D7`: Trình tự, thủ tục giám sát an ninh mạng *(gồm điểm 1, 2, 3, 4, 5, 6, 7, 8, 9)*
- ✅ **Đích đúng** `L116_2025.D7`: Các hành vi bị nghiêm cấm về an ninh mạng *(gồm điểm 1, 2, 3, 4, 5, 6, 7, 8)*
- **Sau sửa** (`data/graph/refs.csv`): đích đúng ở dòng 759; cạnh sai đã hết
- Ghi chú: 'Điều 7 hoặc Điều 13 của Luật An ninh mạng': Điều 13 đã đúng (L116_2025.D13), Điều 7 bị gán vào ND333

### Cạnh 18 · nhóm `nhan_cheo` · trước sửa: `R1_refs_truoc_thay_doi_3.csv` dòng 402

- **Nguồn** `ND330_2026.D35.K6` — cụm gốc: *điểm c, d, đ và e khoản 2 và khoản 4 Điều này* (`R_REF_DIEU_NAY`)
- ❌ **Đích sai** `ND330_2026.D35.K4.Pc`: Cung cấp thông tin không chính xác hoặc giả mạo thông tin để được cấp Giấy phép kinh doanh sản phẩm, dịch vụ an ninh mạng.
- ✅ **Đích đúng** `ND330_2026.D35.K4`: Phạt tiền từ 75.000.000 đồng đến 100.000.000 đồng đối với một trong các hành vi sau: *(gồm điểm a, b, c)*
- **Sau sửa** (`data/graph/refs.csv`): đích đúng ở dòng 410; cạnh sai đã hết
- Ghi chú: Khoản 4 chỉ có điểm a–c; nộp lại lợi bất hợp pháp áp cho kinh doanh không phép (4.a) → lấy cả khoản 4

### Cạnh 19 · nhóm `nhan_cheo` · trước sửa: `R1_refs_truoc_thay_doi_3.csv` dòng 443

- **Nguồn** `ND330_2026.D43.K4.Pa` — cụm gốc: *điểm a, c khoản 1 và khoản 2 Điều này* (`R_REF_DIEU_NAY`)
- ❌ **Đích sai** `ND330_2026.D43.K2.Pa`: Cố ý tiếp tục thực hiện xử lý dữ liệu cá nhân sau khi chủ thể dữ liệu cá nhân đã có yêu cầu ngừng, hạn chế xử lý hoặc khi cơ quan nhà nước có thẩm quyền yêu cầu bằng văn bản;
- ✅ **Đích đúng** `ND330_2026.D43.K2`: Phạt tiền từ 50.000.000 đồng đến 70.000.000 đồng đối với một trong các hành vi sau: *(gồm điểm a, b)*
- **Sau sửa** (`data/graph/refs.csv`): đích đúng ở dòng 462; cạnh sai đã hết
- Ghi chú: Khoản 2 chỉ có điểm a, b; cùng Điều, khoản 3 viết 'điểm a, c khoản 1, khoản 2' → lấy cả khoản 2

# Phần 2 – Từng câu nguồn

## 1. `L116_2025.D43.K14`

**Câu gốc**

> **[L116_2025.D43.K14]**  Bãi bỏ cụm từ "an toàn thông tin," tại khoản 8 Điều 29; cụm từ "an toàn thông tin và" tại khoản 2 và khoản 7 Điều 29 của Luật Hóa chất số 69/2025/QH15.

**Bộ trích sinh ra**

| Ở đâu | Đích | Cụm gốc |
|---|---|---|
| unresolved (khong ton tai trong corpus) | `L116_2025.D29.K8` | khoản 8 Điều 29 |
| unresolved (van ban ngoai corpus) | `NGOAI:69/2025/QH15` | khoản 2 và khoản 7 Điều 29 của Luật Hóa chất số 69/2025/QH15 |

**Claude đề xuất**

- [CSV 1] `L116_2025.D29.K8`: Lỗi bộ trích – phạm vi chỉ đọc lead, cụm 'của Luật Hóa chất số 69/2025/QH15' nằm cuối text sau ';'. Đích đúng: NGOAI:69/2025/QH15 (khoản 8 Điều 29). Ngoài corpus – không mất cạnh, chỉ sai lý do unresolved

## 2. `ND330_2026.D11.K4`

**Câu gốc**

> **[ND330_2026.D11.K4]**  Các nội dung xử phạt quy định tại điểm d, đ khoản 1 và khoản 2 Điều này không áp dụng đối với trường hợp cá nhân chia sẻ kinh nghiệm, trải nghiệm cá nhân về quá trình khám bệnh, chữa bệnh không vì mục đích quảng cáo, tư vấn chuyên môn, hướng dẫn thay thế điều trị hoặc thu lợi từ việc cung cấp sản phẩm, dịch vụ, phương pháp khám bệnh, chữa bệnh.

**Điểm hiện có trong từng khoản của D11** (để biết điểm nào không tồn tại): K1: a, b, c, d; K2: a, b, c, d, đ; K3: (không có điểm); K4: (không có điểm); K5: a, b; K6: a, b, c, d

**Bộ trích sinh ra**

| Ở đâu | Đích | Cụm gốc |
|---|---|---|
| refs | `ND330_2026.D11.K1.Pd` | điểm d, đ khoản 1 và khoản 2 Điều này |
| refs | `ND330_2026.D11.K2.Pd` | điểm d, đ khoản 1 và khoản 2 Điều này |
| refs | `ND330_2026.D11.K2.Pdd` | điểm d, đ khoản 1 và khoản 2 Điều này |
| unresolved (khong ton tai trong corpus) | `ND330_2026.D11.K1.Pdd` | điểm d, đ khoản 1 và khoản 2 Điều này |

**Claude đề xuất**

- [CSV 1] `ND330_2026.D11.K1.Pdd`: Lỗi soạn thảo của văn bản gốc, không phải lỗi bộ trích: bản TVPL xác nhận khoản 1 Điều 11 chỉ có điểm a–d, nên 'điểm đ khoản 1' thật sự không tồn tại. Đọc phân phối 'điểm d, đ của khoản 1 và khoản 2' là đúng ý: khoản 4 miễn trừ chia sẻ kinh nghiệm khám chữa bệnh, khớp điểm d, đ khoản 2 (y tế); điểm a–c khoản 2 không liên quan y tế. Đích: không có. Giữ ở unresolved
- [CSV 2] `ND330_2026.D11.K2.Pd` → `ND330_2026.D11.K2.Pd` — Cạnh hiện tại ĐÚNG (đọc phân phối): miễn trừ y tế khớp điểm d, đ khoản 2; điểm a–c khoản 2 không liên quan y tế nên không lấy cả khoản 2
- [CSV 2] `ND330_2026.D11.K2.Pdd` → `ND330_2026.D11.K2.Pdd` — Cạnh hiện tại ĐÚNG (đọc phân phối): miễn trừ y tế khớp điểm d, đ khoản 2; điểm a–c khoản 2 không liên quan y tế nên không lấy cả khoản 2

## 3. `ND330_2026.D35.K6`

**Câu gốc**

> **[ND330_2026.D35.K6]**  Biện pháp khắc phục hậu quả: Buộc nộp lại số lợi bất hợp pháp có được do thực hiện hành vi vi phạm quy định tại các điểm c, d, đ và e khoản 2 và khoản 4 Điều này.

**Điểm hiện có trong từng khoản của D35** (để biết điểm nào không tồn tại): K1: a, b, c; K2: a, b, c, d, đ, e; K3: a, b; K4: a, b, c; K5: (không có điểm); K6: (không có điểm)

**Bộ trích sinh ra**

| Ở đâu | Đích | Cụm gốc |
|---|---|---|
| refs | `ND330_2026.D35.K2.Pc` | điểm c, d, đ và e khoản 2 và khoản 4 Điều này |
| refs | `ND330_2026.D35.K2.Pd` | điểm c, d, đ và e khoản 2 và khoản 4 Điều này |
| refs | `ND330_2026.D35.K2.Pdd` | điểm c, d, đ và e khoản 2 và khoản 4 Điều này |
| refs | `ND330_2026.D35.K2.Pe` | điểm c, d, đ và e khoản 2 và khoản 4 Điều này |
| refs | `ND330_2026.D35.K4.Pc` | điểm c, d, đ và e khoản 2 và khoản 4 Điều này |
| unresolved (khong ton tai trong corpus) | `ND330_2026.D35.K4.Pd` | điểm c, d, đ và e khoản 2 và khoản 4 Điều này |
| unresolved (khong ton tai trong corpus) | `ND330_2026.D35.K4.Pdd` | điểm c, d, đ và e khoản 2 và khoản 4 Điều này |
| unresolved (khong ton tai trong corpus) | `ND330_2026.D35.K4.Pe` | điểm c, d, đ và e khoản 2 và khoản 4 Điều này |

**Claude đề xuất**

- [CSV 1] `ND330_2026.D35.K4.Pd`: Lỗi bộ trích – nhân chéo điểm × khoản: 'điểm c, d, đ và e khoản 2 và khoản 4'. Khoản 4 chỉ có điểm a–c → nghĩa đúng: điểm c–e khoản 2 + toàn bộ khoản 4. Đích đúng: ND330_2026.D35.K4 (trong corpus, mất cạnh). Cùng câu có cạnh sai trong refs: D35.K4.Pc
- [CSV 1] `ND330_2026.D35.K4.Pdd`: Lỗi bộ trích – nhân chéo điểm × khoản: 'điểm c, d, đ và e khoản 2 và khoản 4'. Khoản 4 chỉ có điểm a–c → nghĩa đúng: điểm c–e khoản 2 + toàn bộ khoản 4. Đích đúng: ND330_2026.D35.K4 (trong corpus, mất cạnh). Cùng câu có cạnh sai trong refs: D35.K4.Pc
- [CSV 1] `ND330_2026.D35.K4.Pe`: Lỗi bộ trích – nhân chéo điểm × khoản: 'điểm c, d, đ và e khoản 2 và khoản 4'. Khoản 4 chỉ có điểm a–c → nghĩa đúng: điểm c–e khoản 2 + toàn bộ khoản 4. Đích đúng: ND330_2026.D35.K4 (trong corpus, mất cạnh). Cùng câu có cạnh sai trong refs: D35.K4.Pc
- [CSV 2] `ND330_2026.D35.K4.Pc` → `ND330_2026.D35.K4` — Khoản 4 chỉ có điểm a–c; nộp lại lợi bất hợp pháp áp cho kinh doanh không phép (4.a) → lấy cả khoản 4

## 4. `ND330_2026.D43.K4.Pa`

**Câu gốc**

> *[ND330_2026.D43.K4]* Biện pháp khắc phục hậu quả:
> **[ND330_2026.D43.K4.Pa]**  Buộc hủy, xóa tới mức không thể khôi phục dữ liệu cá nhân thu thập, xử lý khi không có sự đồng ý hợp lệ đối với hành vi vi phạm tại điểm a, c khoản 1 và khoản 2 Điều này;

**Điểm hiện có trong từng khoản của D43** (để biết điểm nào không tồn tại): K1: a, b, c, d, đ, e, g, h; K2: a, b; K3: (không có điểm); K4: a, b

**Bộ trích sinh ra**

| Ở đâu | Đích | Cụm gốc |
|---|---|---|
| refs | `ND330_2026.D43.K1.Pa` | điểm a, c khoản 1 và khoản 2 Điều này |
| refs | `ND330_2026.D43.K1.Pc` | điểm a, c khoản 1 và khoản 2 Điều này |
| refs | `ND330_2026.D43.K2.Pa` | điểm a, c khoản 1 và khoản 2 Điều này |
| unresolved (khong ton tai trong corpus) | `ND330_2026.D43.K2.Pc` | điểm a, c khoản 1 và khoản 2 Điều này |

**Claude đề xuất**

- [CSV 1] `ND330_2026.D43.K2.Pc`: Lỗi bộ trích – nhân chéo điểm × khoản: 'điểm a, c khoản 1 và khoản 2'. Khoản 2 chỉ có điểm a, b → nghĩa đúng: điểm a, c khoản 1 + toàn bộ khoản 2. Đích đúng: ND330_2026.D43.K2 (trong corpus, mất cạnh). Cùng câu có cạnh sai trong refs: D43.K2.Pa
- [CSV 2] `ND330_2026.D43.K2.Pa` → `ND330_2026.D43.K2` — Khoản 2 chỉ có điểm a, b; cùng Điều, khoản 3 viết 'điểm a, c khoản 1, khoản 2' → lấy cả khoản 2

## 5. `ND330_2026.D58.K4.Pb`

**Câu gốc**

> *[ND330_2026.D58.K4]* Hình thức xử phạt bổ sung:
> **[ND330_2026.D58.K4.Pb]**  Đình chỉ có thời hạn hoạt động cung cấp dịch vụ bảo vệ dữ liệu cá nhân từ 06 tháng đến 12 tháng đối với hành vi vi phạm quy định tại điểm a, b khoản 2 và khoản 3 Điều này.

**Điểm hiện có trong từng khoản của D58** (để biết điểm nào không tồn tại): K1: a, b, c; K2: a, b, c, d; K3: (không có điểm); K4: a, b; K5: a, b, c

**Bộ trích sinh ra**

| Ở đâu | Đích | Cụm gốc |
|---|---|---|
| refs | `ND330_2026.D58.K2.Pa` | điểm a, b khoản 2 và khoản 3 Điều này |
| refs | `ND330_2026.D58.K2.Pb` | điểm a, b khoản 2 và khoản 3 Điều này |
| unresolved (khong ton tai trong corpus) | `ND330_2026.D58.K3.Pa` | điểm a, b khoản 2 và khoản 3 Điều này |
| unresolved (khong ton tai trong corpus) | `ND330_2026.D58.K3.Pb` | điểm a, b khoản 2 và khoản 3 Điều này |

**Claude đề xuất**

- [CSV 1] `ND330_2026.D58.K3.Pa`: Lỗi bộ trích – nhân chéo điểm × khoản: 'điểm a, b khoản 2 và khoản 3'. Khoản 3 không có điểm → nghĩa đúng: điểm a, b khoản 2 + toàn bộ khoản 3. Đích đúng: ND330_2026.D58.K3 (trong corpus, mất cạnh)
- [CSV 1] `ND330_2026.D58.K3.Pb`: Lỗi bộ trích – nhân chéo điểm × khoản: 'điểm a, b khoản 2 và khoản 3'. Khoản 3 không có điểm → nghĩa đúng: điểm a, b khoản 2 + toàn bộ khoản 3. Đích đúng: ND330_2026.D58.K3 (trong corpus, mất cạnh)

## 6. `ND330_2026.D58.K5.Pa`

**Câu gốc**

> *[ND330_2026.D58.K5]* Biện pháp khắc phục hậu quả:
> **[ND330_2026.D58.K5.Pa]**  Buộc hủy, xóa tới mức không thể khôi phục toàn bộ dữ liệu cá nhân đã thu thập, xử lý trái phép trong quá trình cung cấp dịch vụ đối với hành vi vi phạm quy định tại điểm c khoản 1 và khoản 3 Điều này;

**Điểm hiện có trong từng khoản của D58** (để biết điểm nào không tồn tại): K1: a, b, c; K2: a, b, c, d; K3: (không có điểm); K4: a, b; K5: a, b, c

**Bộ trích sinh ra**

| Ở đâu | Đích | Cụm gốc |
|---|---|---|
| refs | `ND330_2026.D58.K1.Pc` | điểm c khoản 1 và khoản 3 Điều này |
| unresolved (khong ton tai trong corpus) | `ND330_2026.D58.K3.Pc` | điểm c khoản 1 và khoản 3 Điều này |

**Claude đề xuất**

- [CSV 1] `ND330_2026.D58.K3.Pc`: Lỗi bộ trích – nhân chéo điểm × khoản: 'điểm c khoản 1 và khoản 3'. Khoản 3 không có điểm → nghĩa đúng: điểm c khoản 1 + toàn bộ khoản 3. Đích đúng: ND330_2026.D58.K3 (trong corpus, mất cạnh)

## 7. `ND330_2026.D61.K4.Pa`

**Câu gốc**

> *[ND330_2026.D61.K4]* Biện pháp khắc phục hậu quả:
> **[ND330_2026.D61.K4.Pa]**  Buộc hủy, xóa tới mức không thể khôi phục dữ liệu cá nhân đã thu thập, xử lý trái quy định đối với hành vi vi phạm quy định tại điểm c, d khoản 1, điểm c, d khoản 2 và khoản 3 Điều này;

**Điểm hiện có trong từng khoản của D61** (để biết điểm nào không tồn tại): K1: a, b, c, d; K2: a, b, c, d; K3: (không có điểm); K4: a, b

**Bộ trích sinh ra**

| Ở đâu | Đích | Cụm gốc |
|---|---|---|
| refs | `ND330_2026.D61.K2.Pc` | điểm c, d khoản 2 và khoản 3 Điều này |
| refs | `ND330_2026.D61.K2.Pd` | điểm c, d khoản 2 và khoản 3 Điều này |
| unresolved (khong ton tai trong corpus) | `ND330_2026.D61.K3.Pc` | điểm c, d khoản 2 và khoản 3 Điều này |
| unresolved (khong ton tai trong corpus) | `ND330_2026.D61.K3.Pd` | điểm c, d khoản 2 và khoản 3 Điều này |

**Claude đề xuất**

- [CSV 1] `ND330_2026.D61.K3.Pc`: Lỗi bộ trích – nhân chéo điểm × khoản: '..., điểm c, d khoản 2 và khoản 3'. Khoản 3 không có điểm → nghĩa đúng: toàn bộ khoản 3. Đích đúng: ND330_2026.D61.K3 (trong corpus, mất cạnh). Bộ trích cũng bỏ sót 'điểm c, d khoản 1' đứng trước
- [CSV 1] `ND330_2026.D61.K3.Pd`: Lỗi bộ trích – nhân chéo điểm × khoản: '..., điểm c, d khoản 2 và khoản 3'. Khoản 3 không có điểm → nghĩa đúng: toàn bộ khoản 3. Đích đúng: ND330_2026.D61.K3 (trong corpus, mất cạnh). Bộ trích cũng bỏ sót 'điểm c, d khoản 1' đứng trước

## 8. `ND341_2026.D1`

**Câu gốc**

> **[ND341_2026.D1]**  Nghị định này quy định chi tiết điểm a khoản 1, điểm c khoản 2, khoản 3 Điều 28, khoản 3 Điều 29 và biện pháp thi hành Luật An ninh mạng về sản phẩm mật mã dân sự, dịch vụ mật mã dân sự; điều kiện kinh doanh sản phẩm, dịch vụ mật mã dân sự, xuất khẩu, nhập khẩu sản phẩm mật mã dân sự; thẩm quyền, hồ sơ, thủ tục cấp, sửa đổi, bổ sung, tạm đình chỉ, thu hồi Giấy phép kinh doanh sản phẩm, dịch vụ mật mã dân sự, Giấy phép xuất khẩu, nhập khẩu sản phẩm mật mã dân sự và trách nhiệm của cơ quan, tổ chức, cá nhân có liên quan đến hoạt động mật mã dân sự.

**Bộ trích sinh ra**

| Ở đâu | Đích | Cụm gốc |
|---|---|---|
| unresolved (khong ton tai trong corpus) | `ND341_2026.D28.K3` | khoản 3 Điều 28 |
| unresolved (khong ton tai trong corpus) | `ND341_2026.D29.K3` | khoản 3 Điều 29 |

**Claude đề xuất**

- [CSV 1] `ND341_2026.D28.K3`: Lỗi bộ trích – tên VB đứng cuối danh sách, không áp cho cả danh sách: '... khoản 3 Điều 28, khoản 3 Điều 29 và biện pháp thi hành Luật An ninh mạng' (NĐ 2026 → Luật 116/2025). Đích đúng: L116_2025.D28.K3 (trong corpus, mất cạnh QUY_DINH_CHI_TIET). Cùng câu bỏ sót 'điểm a khoản 1, điểm c khoản 2 Điều 28'
- [CSV 1] `ND341_2026.D29.K3`: Lỗi bộ trích – tên VB đứng cuối danh sách, không áp cho cả danh sách: '... khoản 3 Điều 28, khoản 3 Điều 29 và biện pháp thi hành Luật An ninh mạng' (NĐ 2026 → Luật 116/2025). Đích đúng: L116_2025.D29.K3 (trong corpus, mất cạnh QUY_DINH_CHI_TIET). Cùng câu bỏ sót 'điểm a khoản 1, điểm c khoản 2 Điều 28'

## 9. `ND343_2026.D1.K1.Pa`

**Câu gốc**

> *[ND343_2026.D1.K1]* Nghị định này quy định chi tiết một số điều của Luật An ninh mạng, gồm:
> **[ND343_2026.D1.K1.Pa]**  Điểm a, b, c, d, đ, e, g, h, i, k, l, m khoản 1 Điều 5, khoản 2 Điều 8, khoản 5 Điều 9, khoản 6 Điều 10, khoản 5 Điều 12, khoản 5 Điều 14, khoản 4 Điều 25, khoản 3 Điều 26, khoản 3 Điều 28, khoản 3 Điều 29, khoản 2 Điều 30, khoản 5 Điều 34 thuộc phạm vi quản lý của Bộ Quốc phòng;

**Bộ trích sinh ra**

| Ở đâu | Đích | Cụm gốc |
|---|---|---|
| refs | `ND343_2026.D5.K1` | khoản 1 Điều 5 |
| refs | `ND343_2026.D8.K2` | khoản 2 Điều 8 |
| refs | `ND343_2026.D25.K4` | khoản 4 Điều 25 |
| refs | `ND343_2026.D26.K3` | khoản 3 Điều 26 |
| refs | `ND343_2026.D29.K3` | khoản 3 Điều 29 |
| refs | `ND343_2026.D30.K2` | khoản 2 Điều 30 |
| unresolved (khong ton tai trong corpus) | `ND343_2026.D9.K5` | khoản 5 Điều 9 |
| unresolved (khong ton tai trong corpus) | `ND343_2026.D10.K6` | khoản 6 Điều 10 |
| unresolved (khong ton tai trong corpus) | `ND343_2026.D12.K5` | khoản 5 Điều 12 |
| unresolved (khong ton tai trong corpus) | `ND343_2026.D14.K5` | khoản 5 Điều 14 |
| unresolved (khong ton tai trong corpus) | `ND343_2026.D28.K3` | khoản 3 Điều 28 |
| unresolved (khong ton tai trong corpus) | `ND343_2026.D34.K5` | khoản 5 Điều 34 |

**Claude đề xuất**

- [CSV 1] `ND343_2026.D9.K5`: Lỗi bộ trích – câu dẫn cha gọi luật bằng tên, không số hiệu: cha ghi 'quy định chi tiết một số điều của Luật An ninh mạng, gồm:' (NĐ 2026 → Luật 116/2025). Đích đúng: L116_2025.D9.K5 (trong corpus, mất cạnh QUY_DINH_CHI_TIET). Cùng câu có 6 cạnh sai trong refs trỏ vào chính ND343
- [CSV 1] `ND343_2026.D10.K6`: Lỗi bộ trích – câu dẫn cha gọi luật bằng tên, không số hiệu: cha ghi 'quy định chi tiết một số điều của Luật An ninh mạng, gồm:' (NĐ 2026 → Luật 116/2025). Đích đúng: L116_2025.D10.K6 (trong corpus, mất cạnh QUY_DINH_CHI_TIET). Cùng câu có 6 cạnh sai trong refs trỏ vào chính ND343
- [CSV 1] `ND343_2026.D12.K5`: Lỗi bộ trích – câu dẫn cha gọi luật bằng tên, không số hiệu: cha ghi 'quy định chi tiết một số điều của Luật An ninh mạng, gồm:' (NĐ 2026 → Luật 116/2025). Đích đúng: L116_2025.D12.K5 (trong corpus, mất cạnh QUY_DINH_CHI_TIET). Cùng câu có 6 cạnh sai trong refs trỏ vào chính ND343
- [CSV 1] `ND343_2026.D14.K5`: Lỗi bộ trích – câu dẫn cha gọi luật bằng tên, không số hiệu: cha ghi 'quy định chi tiết một số điều của Luật An ninh mạng, gồm:' (NĐ 2026 → Luật 116/2025). Đích đúng: L116_2025.D14.K5 (trong corpus, mất cạnh QUY_DINH_CHI_TIET). Cùng câu có 6 cạnh sai trong refs trỏ vào chính ND343
- [CSV 1] `ND343_2026.D28.K3`: Lỗi bộ trích – câu dẫn cha gọi luật bằng tên, không số hiệu: cha ghi 'quy định chi tiết một số điều của Luật An ninh mạng, gồm:' (NĐ 2026 → Luật 116/2025). Đích đúng: L116_2025.D28.K3 (trong corpus, mất cạnh QUY_DINH_CHI_TIET). Cùng câu có 6 cạnh sai trong refs trỏ vào chính ND343
- [CSV 1] `ND343_2026.D34.K5`: Lỗi bộ trích – câu dẫn cha gọi luật bằng tên, không số hiệu: cha ghi 'quy định chi tiết một số điều của Luật An ninh mạng, gồm:' (NĐ 2026 → Luật 116/2025). Đích đúng: L116_2025.D34.K5 (trong corpus, mất cạnh QUY_DINH_CHI_TIET). Cùng câu có 6 cạnh sai trong refs trỏ vào chính ND343
- [CSV 2] `ND343_2026.D5.K1` → `L116_2025.D5.K1.Pa … .Pm (12 điểm)` — Câu gốc 'Điểm a, b, …, m khoản 1 Điều 5' → đích là 12 điểm của khoản 1 Điều 5 Luật 116
- [CSV 2] `ND343_2026.D8.K2` → `L116_2025.D8.K2`
- [CSV 2] `ND343_2026.D25.K4` → `L116_2025.D25.K4`
- [CSV 2] `ND343_2026.D26.K3` → `L116_2025.D26.K3`
- [CSV 2] `ND343_2026.D29.K3` → `L116_2025.D29.K3`
- [CSV 2] `ND343_2026.D30.K2` → `L116_2025.D30.K2`

## 10. `ND356_2025.D1`

**Câu gốc**

> **[ND356_2025.D1]**  Nghị định này quy định chi tiết khoản 2, khoản 3 Điều 2; khoản 5 Điều 4; khoản 3 Điều 6; khoản 5 Điều 9; khoản 3 Điều 17; khoản 7 Điều 20; khoản 7 Điều 21; khoản 4 Điều 22; khoản 5 Điều 23; khoản 3 Điều 27; khoản 6 Điều 30; điểm b khoản 4 Điều 31; khoản 3 Điều 33; Điều 35; khoản 4 Điều 38 Luật Bảo vệ dữ liệu cá nhân và quy định các biện pháp để tổ chức thi hành Luật về nghiên cứu, phát triển các giải pháp bảo vệ dữ liệu cá nhân, cơ quan chuyên trách bảo vệ dữ liệu cá nhân, Cổng thông tin quốc gia về bảo vệ dữ liệu cá nhân; trách nhiệm của các bộ, ngành, địa phương trong bảo vệ dữ liệu cá nhân; kinh phí bảo đảm hoạt động bảo vệ dữ liệu cá nhân.

**Bộ trích sinh ra**

| Ở đâu | Đích | Cụm gốc |
|---|---|---|
| refs | `ND356_2025.D2.K3` | khoản 3 Điều 2 |
| refs | `ND356_2025.D6.K3` | khoản 3 Điều 6 |
| refs | `ND356_2025.D17.K3` | khoản 3 Điều 17 |
| refs | `ND356_2025.D21.K7` | khoản 7 Điều 21 |
| refs | `ND356_2025.D22.K4` | khoản 4 Điều 22 |
| refs | `ND356_2025.D23.K5` | khoản 5 Điều 23 |
| refs | `ND356_2025.D27.K3` | khoản 3 Điều 27 |
| refs | `ND356_2025.D33.K3` | khoản 3 Điều 33 |
| refs | `ND356_2025.D35` | Điều 35 |
| refs | `L91_2025.D38.K4` | khoản 4 Điều 38 Luật Bảo vệ dữ liệu cá nhân và quy định các biện pháp  |
| unresolved (khong ton tai trong corpus) | `ND356_2025.D4.K5` | khoản 5 Điều 4 |
| unresolved (khong ton tai trong corpus) | `ND356_2025.D9.K5` | khoản 5 Điều 9 |
| unresolved (khong ton tai trong corpus) | `ND356_2025.D20.K7` | khoản 7 Điều 20 |
| unresolved (khong ton tai trong corpus) | `ND356_2025.D30.K6` | khoản 6 Điều 30 |
| unresolved (khong ton tai trong corpus) | `ND356_2025.D31.K4.Pb` | điểm b khoản 4 Điều 31 |

**Claude đề xuất**

- [CSV 1] `ND356_2025.D4.K5`: Lỗi bộ trích – tên VB đứng cuối danh sách, không áp cho cả danh sách: '... khoản 4 Điều 38 Luật Bảo vệ dữ liệu cá nhân'. Đích đúng: L91_2025.D4.K5 (trong corpus, mất cạnh QUY_DINH_CHI_TIET). Cùng câu có 9 cạnh sai trong refs trỏ vào chính ND356
- [CSV 1] `ND356_2025.D9.K5`: Lỗi bộ trích – tên VB đứng cuối danh sách, không áp cho cả danh sách: '... khoản 4 Điều 38 Luật Bảo vệ dữ liệu cá nhân'. Đích đúng: L91_2025.D9.K5 (trong corpus, mất cạnh QUY_DINH_CHI_TIET). Cùng câu có 9 cạnh sai trong refs trỏ vào chính ND356
- [CSV 1] `ND356_2025.D20.K7`: Lỗi bộ trích – tên VB đứng cuối danh sách, không áp cho cả danh sách: '... khoản 4 Điều 38 Luật Bảo vệ dữ liệu cá nhân'. Đích đúng: L91_2025.D20.K7 (trong corpus, mất cạnh QUY_DINH_CHI_TIET). Cùng câu có 9 cạnh sai trong refs trỏ vào chính ND356
- [CSV 1] `ND356_2025.D30.K6`: Lỗi bộ trích – tên VB đứng cuối danh sách, không áp cho cả danh sách: '... khoản 4 Điều 38 Luật Bảo vệ dữ liệu cá nhân'. Đích đúng: L91_2025.D30.K6 (trong corpus, mất cạnh QUY_DINH_CHI_TIET). Cùng câu có 9 cạnh sai trong refs trỏ vào chính ND356
- [CSV 1] `ND356_2025.D31.K4.Pb`: Lỗi bộ trích – tên VB đứng cuối danh sách, không áp cho cả danh sách: '... khoản 4 Điều 38 Luật Bảo vệ dữ liệu cá nhân'. Đích đúng: L91_2025.D31.K4.Pb (trong corpus, mất cạnh QUY_DINH_CHI_TIET). Cùng câu có 9 cạnh sai trong refs trỏ vào chính ND356
- [CSV 2] `ND356_2025.D2.K3` → `L91_2025.D2.K3`
- [CSV 2] `ND356_2025.D6.K3` → `L91_2025.D6.K3`
- [CSV 2] `ND356_2025.D17.K3` → `L91_2025.D17.K3`
- [CSV 2] `ND356_2025.D21.K7` → `L91_2025.D21.K7`
- [CSV 2] `ND356_2025.D22.K4` → `L91_2025.D22.K4`
- [CSV 2] `ND356_2025.D23.K5` → `L91_2025.D23.K5`
- [CSV 2] `ND356_2025.D27.K3` → `L91_2025.D27.K3`
- [CSV 2] `ND356_2025.D33.K3` → `L91_2025.D33.K3`
- [CSV 2] `ND356_2025.D35` → `L91_2025.D35`
- [CSV 2] `(bỏ sót)` → `L91_2025.D2.K2` — bo sot: 'khoản 2, khoản 3 Điều 2' chi sinh khoan 3

## 11. `ND343_2026.D1.K1.Pb`

**Câu gốc**

> *[ND343_2026.D1.K1]* Nghị định này quy định chi tiết một số điều của Luật An ninh mạng, gồm:
> **[ND343_2026.D1.K1.Pb]**  Khoản 4 Điều 22 về ngăn chặn xung đột thông tin trên không gian mạng.

**Bộ trích sinh ra**

| Ở đâu | Đích | Cụm gốc |
|---|---|---|
| refs | `ND343_2026.D22` | Điều 22 |

**Claude đề xuất**

- [CSV 2] `ND343_2026.D22` → `L116_2025.D22.K4` — con sai cap: 'Khoản 4' viet hoa khong bat duoc

## 12. `ND333_2026.D3.K6`

**Câu gốc**

> *[ND333_2026.D3]* Trong Nghị định này, các từ ngữ dưới đây được hiểu như sau:
> **[ND333_2026.D3.K6]**  Hành vi vi phạm pháp luật về an ninh thông tin mạng là hành vi vi phạm pháp luật về an ninh mạng phát sinh trong hoạt động bảo đảm an ninh thông tin mạng, được thực hiện thông qua không gian mạng, hệ thống thông tin, công nghệ thông tin, phương tiện điện tử hoặc thiết bị số, thuộc trường hợp quy định tại Điều 7 hoặc Điều 13 của Luật An ninh mạng.

**Bộ trích sinh ra**

| Ở đâu | Đích | Cụm gốc |
|---|---|---|
| refs | `ND333_2026.D7` | Điều 7 |
| refs | `L116_2025.D13` | Điều 13 của Luật An ninh mạng |

**Claude đề xuất**

- [CSV 2] `ND333_2026.D7` → `L116_2025.D7` — 'Điều 7 hoặc Điều 13 của Luật An ninh mạng': Điều 13 đã đúng (L116_2025.D13), Điều 7 bị gán vào ND333

## 13. `ND330_2026.D37.K9.Pb`

**Câu gốc**

> *[ND330_2026.D37.K9]* Biện pháp khắc phục hậu quả:
> **[ND330_2026.D37.K9.Pb]**  Buộc thu hồi đầu số, kho số viễn thông do thực hiện hành vi vi phạm tại các điểm b và c khoản 4 và khoản 5 Điều này;

**Điểm hiện có trong từng khoản của D37** (để biết điểm nào không tồn tại): K1: a, b, c, d, đ, e; K2: a, b, c; K3: a, b, c, d, đ, e, g, h, i, k, l, m, n, o, p, q, r, s; K4: a, b, c, d, đ, e; K5: a, b, c, d, đ, e, g, h; K6: a, b; K7: (không có điểm); K8: a, b; K9: a, b, c

**Bộ trích sinh ra**

| Ở đâu | Đích | Cụm gốc |
|---|---|---|
| refs | `ND330_2026.D37.K4.Pb` | điểm b và c khoản 4 và khoản 5 Điều này |
| refs | `ND330_2026.D37.K4.Pc` | điểm b và c khoản 4 và khoản 5 Điều này |
| refs | `ND330_2026.D37.K5.Pb` | điểm b và c khoản 4 và khoản 5 Điều này |
| refs | `ND330_2026.D37.K5.Pc` | điểm b và c khoản 4 và khoản 5 Điều này |

**Claude đề xuất**

- [CSV 2] `ND330_2026.D37.K5.Pb` → `ND330_2026.D37.K5.Pb` — Cạnh hiện tại ĐÚNG (đọc phân phối): thu hồi đầu số khớp điểm b, c khoản 5 (phát tán tin nhắn rác, tạo cuộc gọi nhỡ); điểm a, e, g, h khoản 5 không dùng đầu số. Cùng Điều, khoản 8 viết 'các khoản 5 và 6' khi muốn lấy cả khoản – khoản 9 không viết vậy
- [CSV 2] `ND330_2026.D37.K5.Pc` → `ND330_2026.D37.K5.Pc` — Cạnh hiện tại ĐÚNG (đọc phân phối): thu hồi đầu số khớp điểm b, c khoản 5 (phát tán tin nhắn rác, tạo cuộc gọi nhỡ); điểm a, e, g, h khoản 5 không dùng đầu số. Cùng Điều, khoản 8 viết 'các khoản 5 và 6' khi muốn lấy cả khoản – khoản 9 không viết vậy
