# G0 – Cập nhật code từ gói zip

**Bạn làm tay:** tải file zip mới (ví dụ `goi_du_an_26_10_v3.zip`) về thư mục Downloads.

```
Cập nhật repo từ gói zip mới. Đọc CLAUDE.md trước.
Gói: <tên file zip> trong thư mục Downloads của tôi (không thấy thì hỏi tôi, đừng đoán).
Thư mục dự án: thư mục hiện tại (legal-graphrag).

1. Kiểm tra finetune\models\F1-D2-s42\model.safetensors còn đó, ghi lại dung lượng.
2. git status. Nếu có thay đổi chưa commit thì báo tôi và DỪNG.
3. Giải nén zip vào một thư mục tạm bên ngoài repo.
4. Liệt kê các file trong bản giải nén mà khác hoặc chưa có trong repo (so theo nội dung). Nếu có file trong repo đang có
   chỉnh sửa riêng của tôi (lịch sử git cho thấy commit không phải từ gói zip) thì báo trước khi chép.
5. Chép đè toàn bộ lên repo, không xóa file nào. Kiểm tra lại model.safetensors vẫn đúng dung lượng như bước 1.
6. conda activate legal; python -m pytest -q tests. Tất cả phải pass. Có lỗi thì báo nguyên văn, KHÔNG tự sửa.
7. git add -A; git commit -m "Cap nhat tu <ten zip>". Không push. Xóa thư mục tạm.
Báo cáo ngắn: số file đổi, kết quả pytest, commit hash.
```
