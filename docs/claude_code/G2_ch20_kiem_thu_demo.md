# G2 – Chương 20: kiểm thử chatbot trên máy demo (mục 20.6, 20.7)

Làm **sau G1**, để máy demo dùng đúng phiên bản `answer_gen.py` mà nhóm đã quyết. Kết quả ở giai đoạn này **không phải** kết quả chính thức: số chính thức chạy trên Kaggle (Ch.19, Ch.21). G2 chỉ để chứng minh hệ thống chạy ổn định trên máy demo và để lưu lại kết quả, đối chiếu vào hôm bảo vệ.

## Bạn làm tay

1. Mở ứng dụng Ollama. Nếu chưa có mô hình, chạy `ollama pull qwen3.5:4b` một lần.
2. Tắt các ứng dụng nặng GPU (game, trình duyệt có nhiều tab video).

## Prompt cho Claude Code

```
Giai đoạn G2 (Chương 20, mục 20.6). Đọc CLAUDE.md và docs/ch20/HUONG_DAN.md trước. Nêu các bước trước khi làm.
Chỉ dùng tập DEV và câu tự soạn. KHÔNG đọc data/qa/qa_test.jsonl.

1. Kiểm tra môi trường: conda env legal, python --version (3.13), nvidia-smi, ollama --version, ollama list
   (phải có qwen3.5:4b). Ghi digest của qwen3.5:4b và so với d8b0f5e9760c (digest dùng trên Kaggle). Khác thì báo,
   nhưng vẫn làm tiếp (đây là máy demo).
2. python -m pytest -q tests (phải pass hết).
3. Chạy lần lượt (mỗi lệnh báo thời gian ước tính trước khi chạy; Ollama phải đang mở):
   python finetune/ch20_kiem_tra_ai.py truy_hoi
   python finetune/ch20_kiem_tra_ai.py dau_cuoi
   python finetune/ch20_kiem_tra_ai.py cau_kho
   python finetune/ch20_kiem_tra_ai.py demo
   Kết quả nằm trong finetune/ket_qua/ch20/. Bước nào lỗi thì DỪNG, báo nguyên văn.
4. Tóm tắt trong chat (mỗi số ghi kèm tên file nguồn):
   - truy_hoi: số câu có top-10 vector giống NB5 và ngữ cảnh giống Ch.19 (trên tổng số câu);
   - dau_cuoi: số ngoại lệ (phải là 0), tỉ lệ dự phòng, thời gian TB / p95 / max;
   - cau_kho: câu nào sập, câu nào từ chối sai chỗ;
   - demo: trạng thái và căn cứ của 4 tình huống. Tình huống 4 (RQ4) đã lược bỏ.
   So với tiêu chí đạt 20.1 "chạy hết tập dev không lỗi".
5. Soạn NHÁP README.md ở gốc repo (hiện chưa có) gồm 4 phần:
   (a) Giới thiệu ngắn + cách chạy demo (lấy từ docs/ch20/HUONG_DAN.md);
   (b) mục "Xử lý dữ liệu người dùng" (mục 20.4) – CHỈ mô tả những gì code đang làm theo docs/ch20/HUONG_DAN.md
       và src/chatbot.py, không hứa thêm;
   (c) cấu trúc thư mục;
   (d) dòng "NHÁP – Claude soạn, Phúc chỉnh và duyệt (nhiệm vụ 20.3)".
   Thời hạn xóa nhật ký: ghi đúng giá trị HAN_XOA_LOG trong src/chatbot.py kèm "(nhóm xác nhận)".
6. git add finetune/ket_qua/ch20 README.md; commit "Ch20: kiem thu may demo + nhap README". Không push.
   Không add thư mục logs/.
```

## Bạn làm tay sau prompt (nhiệm vụ 20.2, 20.4)

1. Chạy `python -m streamlit run app/app.py`, hỏi lần lượt 4 câu demo trong `finetune/ch20_kiem_tra_ai.py` (DEMO): 1 giữ điều kiện, 2 đồ thị (bật chế độ gỡ lỗi), 3 nghị định hướng dẫn, 5 từ chối đúng.
2. Chụp ảnh từng tình huống, lưu vào `docs/ch20/anh_demo/1_...png` → `5_...png`.
3. Quay video dự phòng ≤ 5 phút (cả nhóm). Nên quay thêm một bản khi Ollama tắt, để thấy hệ thống tự chuyển sang trích nguyên văn (cho trường hợp phòng bảo vệ không có mạng hoặc GPU).
4. Phúc chỉnh README phần 20.3. Nhóm xác nhận `HAN_XOA_LOG`.
