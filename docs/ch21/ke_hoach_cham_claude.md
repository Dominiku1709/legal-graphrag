# Bổ sung kế hoạch Ch.21 – Hỗ trợ đọc phiếu và phân tích phụ "Claude chấm"

Claude soạn 29–30/10/2026; nhóm và GVHD đã duyệt ngày 30/10/2026 (xem dòng DA DUYET cuối file). File riêng, KHÔNG sửa `docs/ch21/ke_hoach.md` (đã khoá, mã băm nằm trong meta NB10).
Phải duyệt và commit file này **trước khi** người chấm bắt đầu chấm.

## 1. Cột hỗ trợ đọc trong phiếu người chấm

- Phiếu `phieu_cham_Bac.xlsx`, `phieu_cham_Phuc.xlsx` (200 phiếu, cùng thứ tự, cùng mã phiếu như `phieu_cham.xlsx` do NB10 tạo) có thêm 3 cột màu xám, do máy tạo:
  1. `nguyen_van_can_cu (đọc kèm)`: nguyên văn từng căn cứ mà câu trả lời trích, lấy từ sheet `Can_cu` đã có, đặt cạnh câu trả lời;
  2. `con_so_trong_tra_loi`: con số có đơn vị và ngày tháng trong câu trả lời; số không tìm thấy trong nguyên văn được đánh dấu;
  3. `tu_phu_dinh_dieu_kien`: các từ "không", "không được", "cấm", "trừ", "chỉ"… có trong câu trả lời.
- Ba cột chỉ sắp xếp lại thông tin đã có trong phiếu; **không** thêm đáp án, căn cứ chuẩn hay điểm gợi ý. Tiêu chí, thang 0–2, cách chấm giữ nguyên mục 5 của kế hoạch.
- Ghi trong báo cáo: "Phiếu có cột hỗ trợ đọc do máy tạo (nguyên văn căn cứ, con số, từ phủ định); người chấm cho điểm độc lập."

## 2. Phân tích phụ: Claude chấm (LLM-as-a-judge)

- **Thứ tự bắt buộc:** Phúc và Bắc chấm xong cả 200 phiếu → gửi file → chạy `python scripts/bam_tep_rieng.py --ghi` và commit mã băm hai phiếu người → **sau đó** Claude mới chấm. Người chấm không xem điểm Claude trước khi nộp; điểm người đã nộp không sửa lại sau khi thấy điểm Claude.
- **Cách chấm:** Claude chấm 200 phiếu trên cùng bản phiếu ẩn tên hệ, cùng 4 tiêu chí và thang trong sheet `Huong_dan`, một lượt, không chấm lại.
- **Kết quả:** file tổng hợp riêng (riêng tư, không lên GitHub) có 3 cột điểm mỗi tiêu chí: Bắc, Phúc, Claude. Tính kappa có trọng số bậc hai: Bắc–Phúc (độ tin cậy chính), Claude–Bắc, Claude–Phúc, Claude–trung bình hai người.
- **Vai trò:** chỉ là phân tích phụ. Kết luận chấm người (P so với B1) **chỉ dùng điểm trung bình của hai người**. Điểm Claude không thay, không bù và không dùng để sửa điểm người.
- **Hạn chế phải ghi:** Claude không chấm mù hoàn toàn, vì đã thấy kết quả NB10, có quyền truy cập file khoá, và tham gia soạn hoặc duyệt một phần đáp án. LLM chấm có thể thiên về câu dài và văn phong giống LLM. Vì vậy số kappa Claude–người chỉ được đọc như "mức khớp", không phải bằng chứng thay thế người chấm.

## 3. Không đổi

Mẫu 100 câu, 200 phiếu P và B1, người chấm (Trần Hoàng Phúc, Nguyễn Lê Hoài Bắc), ngưỡng kappa 0,6 và quy tắc chấm lại 20 phiếu khi dưới ngưỡng: giữ nguyên như mục 5 của `docs/ch21/ke_hoach.md`.

## 4. Phương án B (thay mục 2 nếu GVHD đồng ý): "AI chấm, người duyệt"

Thêm 30/10/2026 theo đề nghị của nhóm. **Chỉ áp dụng khi GVHD đồng ý bằng văn bản hoặc tin nhắn lưu lại được.** Nếu không, giữ cách chấm ở mục 1–2.

- **Claude đề xuất điểm:** Claude chấm 200 phiếu theo 4 tiêu chí, thang 0–2 trong sheet `Huong_dan`; mỗi phiếu có một dòng lý do dẫn điều khoản. Claude đối chiếu nguyên văn trong `data/corpus/units.jsonl`, không mở khoá A/B, không dùng đáp án chuẩn. 200 phiếu gom thành 126 cặp (câu hỏi, câu trả lời) khác nhau; các phiếu có câu trả lời giống hệt nhau nhận cùng điểm. Chấm một lượt, đã xong 30/10/2026.
- **Người duyệt:** Bắc và Phúc mỗi người duyệt **toàn bộ** 200 phiếu, độc lập, trên `docs/ch21/phieu_cham_duyet_<tên>.xlsx`. Mỗi phiếu ghi C (đồng ý cả 4 điểm) hoặc K (ghi đủ 4 điểm của mình và lý do). Không xem phiếu của người kia trước khi nộp.
- **Điểm dùng cho kết luận P so với B1:** trung bình điểm cuối của hai người duyệt. Chênh P − B1 theo cặp câu hỏi, khoảng tin cậy bootstrap 2000 lần, seed 42 (giữ như kế hoạch gốc).
- **Phải báo cáo:**
  1. tỷ lệ phiếu và tỷ lệ điểm bị người duyệt sửa;
  2. kappa có trọng số bậc hai Claude–Bắc, Claude–Phúc, Bắc–Phúc, từng tiêu chí;
  3. ngưỡng 0,6 áp cho kappa Bắc–Phúc.
- **Cách viết trong quyển:** "Điểm do mô hình ngôn ngữ (Claude) đề xuất kèm lý do; hai thành viên nhóm duyệt độc lập toàn bộ 200 phiếu và sửa khi không đồng ý." **Không** viết là "hai người chấm độc lập".
- **Hạn chế phải ghi:**
  - Người duyệt thấy điểm Claude trước nên dễ bị neo theo (anchoring) → kappa Bắc–Phúc có thể cao hơn so với chấm mù.
  - Claude không mù hoàn toàn (đã thấy kết quả NB10, tham gia soạn hệ thống) và có thể thiên về văn phong LLM.
  - Claude chấm mức phạt theo khoản 1 Điều 7 NĐ 330 (an ninh mạng: mức ghi cho cá nhân, tổ chức gấp đôi; dữ liệu cá nhân: mức ghi cho tổ chức). Người duyệt có thể hiểu khác; khác biệt này phải được ghi lại trong `ly_do_sua`.
- **Công cụ:** `tinh_ket_qua_duyet.py` đọc hai phiếu duyệt và khoá, xuất `docs/ch21/phieu_cham_ket_qua_duyet.json` (bị .gitignore chặn). Chạy sau khi đã băm hai phiếu (`python scripts/bam_tep_rieng.py --ghi`).
- **Riêng tư:** phiếu duyệt (`docs/ch21/phieu_cham_duyet_*.xlsx`), điểm Claude (`docs/ch21/phieu_cham_claude_de_xuat.jsonl`) và kết quả (`docs/ch21/phieu_cham_ket_qua_duyet.json`) là tệp riêng – tên bắt đầu bằng `phieu_cham` nên đã bị .gitignore chặn và nằm trong danh sách băm, không lên GitHub; chỉ commit mã băm.

DA DUYET: GVHD Lê Nhật Tùng đồng ý qua tin nhắn ngày 30/10/2026