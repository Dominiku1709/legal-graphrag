# Luật trích dẫn chiếu (`rule_id`)

Cột `rule_id` trong `data/graph/refs.csv` và `data/graph/unresolved.csv` cho biết luật nào trong `src/extract_refs.py` đã sinh ra dòng đó. Mỗi dòng có đúng một `rule_id`. `refs.csv` đã gộp các dòng trùng `(nguon, dich, loai)`, và dòng giữ lại mang `rule_id` của lần sinh đầu tiên.

## Dẫn chiếu tới Điều / Khoản / Điểm (mẫu `REF`)

Mỗi cụm `[điểm …] [khoản …] Điều N|này [phạm vi]` được gán đúng một luật, xét theo thứ tự trong bảng dưới.

| `rule_id` | Khi nào | Văn bản đích |
|---|---|---|
| `R_SCOPE_INHERIT` | Cụm **không ghi tên văn bản**, không phải "Điều này", và câu dẫn (`lead`) của chính đơn vị hoặc của cấp cha gần nhất có cụm "của Luật/Bộ luật/Nghị định/Thông tư … số X" (điều sửa đổi luật khác, ví dụ `L116_2025.D43`) | Văn bản X nếu có trong corpus; nếu không thì `NGOAI:X` (unresolved, `van ban ngoai corpus`) |
| `R_SCOPE_INHERIT_TEN` | Như trên, nhưng câu dẫn gọi luật **bằng tên, không có số hiệu**, và cụm "của Luật …" đứng sau "quy định chi tiết" hoặc "hướng dẫn" (ví dụ `ND343_2026.D1.K1`: "quy định chi tiết một số điều của Luật An ninh mạng, gồm:"). Câu dẫn chỉ *nhắc* tới luật ("đối tượng quy định tại Điều 34 của Luật An ninh mạng …") không tạo phạm vi | Văn bản trong corpus khớp tên, khác văn bản nguồn; không khớp thì không kế thừa |
| `R_REF_DIEU_NAY` | Cụm "… Điều này", không ghi tên văn bản | Điều chứa đơn vị nguồn |
| `R_REF_CUNG_VB` | Cụm "… Điều N", không ghi tên văn bản và không có phạm vi kế thừa | Văn bản chứa đơn vị nguồn |
| `R_REF_VB_NAY` | Cụm tự ghi "… Luật này / Nghị định này" | Văn bản chứa đơn vị nguồn |
| `R_REF_SO_HIEU` | Cụm tự ghi "… Luật/Nghị định số X" | Văn bản có số hiệu X; ngoài corpus thì `NGOAI:X` |
| `R_REF_TEN_VB` | Cụm tự ghi tên văn bản, không có số hiệu ("… Luật Bảo vệ dữ liệu cá nhân") | Văn bản trùng tên (chỉ lớp `chinh`, năm phải khớp nếu có ghi năm); không xác định được thì `NGOAI:<cụm>` |
| `R_REF_PHAM_VI_LAN` | Cụm không ghi tên văn bản nhưng đứng ngay trước một cụm có ghi tên, chỉ cách nhau bằng dấu phẩy, dấu ";", "và" hoặc "hoặc" ("khoản 5 Điều 9, khoản 6 Điều 10 và Điều 12 của Luật An ninh mạng"; "khoản 5 Điều 4; khoản 3 Điều 6; …; khoản 4 Điều 38 Luật Bảo vệ dữ liệu cá nhân", `ND356_2025.D1`). Khoảng cách có thêm chữ khác ("… Điều 3; trường hợp khác áp dụng Điều 5 Luật …") thì không lan | Văn bản của cụm đứng sau |

Một cụm tự ghi tên văn bản (`R_REF_VB_NAY`, `R_REF_SO_HIEU`, `R_REF_TEN_VB`, `R_REF_PHAM_VI_LAN`) luôn được ưu tiên hơn `R_SCOPE_INHERIT` và `R_SCOPE_INHERIT_TEN`.

Cách đọc một cụm (áp dụng cho mọi `rule_id` ở trên):

- Chữ hoa đầu câu được nhận như chữ thường: "Điểm a, b … khoản 1 Điều 5", "Khoản 4 Điều 22".
- Phạm vi có thể đứng sau "và biện pháp thi hành": "… khoản 3 Điều 29 và biện pháp thi hành Luật An ninh mạng" thuộc Luật An ninh mạng.
- Các mục "[điểm …] khoản N" đứng ngay trước cụm, chỉ cách bằng dấu phẩy hoặc "và", thuộc cùng Điều và cùng văn bản với cụm: "điểm a khoản 1, điểm c khoản 2, khoản 3 Điều 28" → `D28.K1.Pa`, `D28.K2.Pc`, `D28.K3`. Các dòng này mang `rule_id` của cụm.
- "điểm P khoản A và khoản B": điểm P thuộc khoản A. Khoản B chỉ nhận điểm P khi có **đủ** các điểm đó (đọc phân phối, ví dụ `ND330_2026.D37.K9.Pb`: "điểm b và c khoản 4 và khoản 5"); thiếu thì lấy cả khoản B (ví dụ `ND330_2026.D43.K4.Pa`: "điểm a, c khoản 1 và khoản 2", khoản 2 chỉ có điểm a, b).

Loại cạnh là `QUY_DINH_CHI_TIET` khi mệnh đề chứa "quy định chi tiết" hoặc "hướng dẫn" và đích thuộc văn bản khác trong corpus; còn lại là `THAM_CHIEU`. Với một danh sách dùng chung phạm vi, mệnh đề tính từ mục đầu tiên của danh sách, nên cả danh sách sau "quy định chi tiết" đều là `QUY_DINH_CHI_TIET` dù các mục cách nhau bằng ";". Với phạm vi kế thừa, câu dẫn cung cấp phạm vi cũng được xét. Loại cạnh không làm đổi `rule_id`.

Dòng vào `unresolved.csv` khi đích là `NGOAI:…` (`van ban ngoai corpus`) hoặc khi đích không có trong `units.jsonl` (`khong ton tai trong corpus`).

## Các mẫu khác

| `rule_id` | Mẫu | Loại cạnh |
|---|---|---|
| `R_DIEM_KHOAN_NAY` | "điểm a, b khoản này" trong một Khoản/Điểm | `THAM_CHIEU` tới Điểm cùng Khoản |
| `R_VB_SO_HIEU` | "Luật/Nghị định/Thông tư/Nghị quyết số X" (dẫn chiếu tới cả văn bản) | `THAM_CHIEU_VB`; ngoài corpus thì `NGOAI:X` |
| `R_UY_QUYEN_GIAO` | "Chính phủ / Thủ tướng Chính phủ / Bộ trưởng Bộ … quy định chi tiết / quy định / ban hành / hướng dẫn" | `UY_QUYEN` tới `CQ:<cơ quan>` |
| `R_UY_QUYEN_DANH_MUC` | "danh mục do Chính phủ / Thủ tướng Chính phủ ban hành" | `UY_QUYEN` |
| `R_UY_QUYEN_THEO_QD` | "theo quy định của Chính phủ / Thủ tướng Chính phủ" | `UY_QUYEN` |

Các cạnh không do bộ trích sinh ra (`THUOC`, `KE_TIEP`, `BAN_HANH`, `HUONG_DAN`, `CAN_CU`, `DINH_NGHIA`) được `src/build_graph.py` dựng từ cấu trúc corpus và `documents.json`, nên không có `rule_id`.
