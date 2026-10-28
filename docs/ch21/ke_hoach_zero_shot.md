# Kế hoạch bổ sung Ch.21 – So sánh zero-shot với chatbot thương mại (Claude soạn nháp 28/10/2026)

Phụ lục của `docs/ch21/ke_hoach.md` (bản đã chốt ở tag `ch21-chot`, không sửa file đó). Thêm theo đề xuất của GVHD ngày 28/10/2026, sau khi đã chốt; không thay đổi hệ thống, bộ câu hỏi hay độ đo nào đã chốt.

Mục đích (theo đề xuất của GVHD): so hệ P của nhóm với các chatbot thương mại phổ biến được hỏi thẳng, không có tài liệu luật (zero-shot), trên cùng câu hỏi và cùng cách chấm. Đây là so sánh **phụ**, mang tính tham khảo: các chatbot được dùng qua giao diện web, không kiểm soát được phiên bản, nhiệt độ hay dữ liệu huấn luyện.

- **Câu hỏi:** 40 câu từ bộ bổ sung (mục 9), chọn bằng `ch21_chon_mau.chon(qa, 40, seed=2026)` – phân tầng theo loại câu, gồm 3 câu ngoài phạm vi; danh sách qid lưu ở `docs/ch21/mau_zero_shot.txt` **trước** khi hỏi bất kỳ mô hình nào. Không dùng câu TEST (tránh gửi tập test cho dịch vụ bên ngoài).
- **Mô hình:** bản mặc định trên giao diện web của ChatGPT, Gemini, DeepSeek, Grok tại ngày chạy. Ghi tên mô hình hiện trên giao diện, ngày, loại tài khoản.
- **Cách hỏi:** mỗi câu một cuộc trò chuyện mới; dán nguyên văn lời nhắc cố định: "Hãy trả lời câu hỏi pháp luật Việt Nam sau. Nêu rõ căn cứ (tên văn bản, Điều, khoản). Nếu không chắc chắn hoặc không có quy định, hãy nói rõ. Câu hỏi: …"; chép nguyên câu trả lời đầu tiên; không hỏi lại, không chọn lại. Tắt tìm kiếm web, bộ nhớ, suy luận sâu nếu giao diện cho phép; ghi lại cái nào không tắt được. File thu thập: `data/qa_bo_sung/zero_shot_thu_thap.xlsx` (riêng tư).
- **Hệ của nhóm:** câu trả lời của P và B1 trên đúng 40 câu này, lấy từ lần chạy bộ bổ sung trong NB10 (không chạy lại).
- **Chấm:** Phúc và Bắc chấm độc lập 40 câu × 6 hệ (P, B1, 4 mô hình) = 240 phiếu, ẩn tên hệ, trộn thứ tự, 4 tiêu chí thang 0–2 như mục 5, đối chiếu đáp án tham khảo và nguyên văn căn cứ. Kappa có trọng số bậc hai từng tiêu chí; ngưỡng 0,6 như mục 5. Mục 9 ghi "không chấm người trên bộ bổ sung" – riêng 40 câu này có chấm.
- **Độ đo:** điểm trung bình từng tiêu chí và tổng; chênh P − từng mô hình, bootstrap ghép cặp 2.000 lần (seed 42), KTC 95%; từ chối đúng ở 3 câu ngoài phạm vi. Phụ (không thay chấm người): Claude kiểm tự động câu trả lời có nêu đúng văn bản/Điều trong căn cứ đáp án không – ghi rõ là kiểm bằng AI.
- **Hạn chế phải ghi:** giao diện web không cố định phiên bản/nhiệt độ, kết quả có thể khác nếu hỏi lại; mô hình thương mại có thể chưa được huấn luyện trên văn bản 2025–2026 (Luật 91/2025, Luật 116/2025, các nghị định 2026) – đây là một phần lý do cần RAG, không phải lỗi so sánh; 40 câu, KTC rộng; một lần hỏi mỗi câu.
- **Thứ tự:** duyệt mục này → ghi `mau_zero_shot.txt` + commit → hỏi các mô hình → NB10 xong → tạo phiếu chấm chung → chấm → phân tích.

---
DA DUYET: Trần Hoàng Phúc, Lê Cao Đăng Minh, Nguyễn Lê Hoài Bắc, GVHD Lê Nhật Tùng, 28/10/2026