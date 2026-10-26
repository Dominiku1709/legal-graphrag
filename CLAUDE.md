# CLAUDE.md – luật làm việc cho Claude Code trong repo này

Đồ án tốt nghiệp FPT, nhóm GFA26AI20: "GraphRAG-Enhanced Fine-tuned PhoBERT for Legal QA" (Luật 91/2025/QH15, Luật 116/2025/QH15 và các nghị định hướng dẫn).
Nhóm: Trần Hoàng Phúc (trưởng nhóm), Lê Cao Đăng Minh, Nguyễn Lê Hoài Bắc. GVHD: Lê Nhật Tùng.
Người dùng máy này: Bắc. Máy: Windows 11, RTX 4050 Laptop 6 GB, conda env `legal` (Python 3.13), Ollama + `qwen3.5:4b` (chỉ cho demo).
Làm theo tài liệu hướng dẫn Chương 1–24 của GVHD. Cải tiến hay lệch so với tài liệu phải ghi rõ, không làm âm thầm.
Danh sách việc còn lại và prompt từng giai đoạn: `docs/claude_code/README.md`.

## Luật bắt buộc (không có ngoại lệ)

1. **Không bịa, không giả số liệu hay thông tin.** Mọi con số trong tài liệu và báo cáo phải lấy từ một file kết quả có thật trong repo, và ghi kèm đường dẫn file đó. Không có số thì ghi "chưa có", không ước lượng. Số chạy thử bằng LLM giả hay vector giả (`--gia_vector`, Ollama giả) **không bao giờ** được đưa vào báo cáo.
2. **Tập test chỉ chạy MỘT lần, trên Kaggle (NB10).** Không chạy `finetune/ch21_chay.py --tap test` trên máy này. Không chạy lại NB3 (RQ1). Không đọc, in hay tóm tắt nội dung `data/qa/qa_test.jsonl` hay kết quả test, trừ khi đang ở giai đoạn được phép (G4 trở đi) và Bắc yêu cầu.
3. **Đã chốt thì không sửa.** Sau khi có tag `ch21-chot`, không sửa file nào nằm trong danh sách của `scripts/ma_bam_chot.py` (code, corpus, đồ thị, chỉ mục, mô hình, bộ câu hỏi). Cần sửa thì dừng lại và báo Bắc. Cấu hình đã chốt ở Ch.18: RRF(BM25 k1 0,9 b 0,3 + PhoBERT F1-D2-s42; k 10, n 50, w 2), GraphRAG m 5 / e 3 / n_seed 3; Qwen3.5-4B, prompt v2, temperature 0, seed 42, num_ctx 8192.
4. **Không chọn hay chỉnh gì trên dữ liệu held-out.** Quy tắc chọn phải ghi trước, rồi mới chạy.
5. **Mô hình chính thức** là `finetune/models/F1-D2-s42` bản V2 (NB2 Version 1, 10/10/2026): `train_log.json` có `phut` 6,0 và dev MRR 0,5329019579648675. Bản V2_5 (11/10, W&B) chỉ là bản chạy lại để kiểm tra tái lập. Không đổi, không ghi đè thư mục `finetune/models`.
6. **Việc của người do người làm.** Gồm: chấm người (Ch.21), nguyên nhân gốc (Ch.22), duyệt kế hoạch, người đọc ở tiêu chí 4 của Ch.19. Claude chỉ tạo phiếu, tính toán, hoặc soạn nháp khi được yêu cầu. Bản nháp phải ghi "NHÁP – Claude soạn, chờ nhóm duyệt" và tuân thủ khai báo dùng AI (mục 23.5).
7. **Không bao giờ tự điền** dòng `DA DUYET:`, tên người duyệt, tên người chấm hay người đọc. Các ô này do nhóm tự viết.
8. **Khóa bí mật** (W&B, Gemini, HF…) chỉ để trong Kaggle Secrets hoặc gõ ở terminal. Không ghi vào file, không commit, không in ra.
9. **Repo GitHub `Dominiku1709/legal-graphrag` để CÔNG KHAI.** Tập test (`data/qa/qa_test.jsonl`) và mọi file chứa câu hỏi hay câu trả lời trên test đều nằm trong `.gitignore`: kết quả từng câu, phiếu chấm, file lỗi Ch.22. Không bao giờ dùng `git add -f` với các file này, và không chép chúng vào chỗ khác trong repo. Sau khi tạo hoặc sửa các file đó, chạy `python scripts/bam_tep_rieng.py --ghi` rồi commit `docs/ch21/ma_bam_tep_rieng.txt`. Chỉ mã băm được đưa lên GitHub. Nhắc Bắc sao lưu bản gốc vào chỗ riêng tư của nhóm.
10. **Nhật ký chatbot** (`logs/`) không đưa lên GitHub và không gửi đi đâu.
11. **Chỉ sửa đúng file được yêu cầu.** Muốn sửa thêm file khác thì hỏi trước.

## Cách làm việc

- Trả lời bằng **tiếng Việt**, ngắn gọn. **Nêu các bước sẽ làm trước khi làm.** Báo cáo hay tóm tắt viết ngay trong chat; chỉ làm file khi Bắc nói "làm file báo cáo".
- Chạy lệnh trong thư mục repo và trong env `legal`: `conda activate legal`, rồi `python ...` (dùng `python -m streamlit` và `python -m pytest`).
- Đường dẫn có dấu cách hay dấu tiếng Việt (ví dụ `D:\luật data\...`) phải đặt trong ngoặc kép.
- Trước khi commit: chạy `python -m pytest -q tests`, phải pass hết. Commit có thông điệp tiếng Việt không dấu. Chỉ `git push` khi Bắc yêu cầu.
- Lệnh dài hay gọi Ollama: báo trước thời gian ước tính. Không chạy song song hai việc dùng GPU.
- Khi gặp lỗi: báo nguyên văn lỗi và đề xuất cách sửa, rồi chờ Bắc đồng ý. Không tự sửa code đã chốt cho "chạy được".
