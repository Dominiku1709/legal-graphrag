# Chốt cấu hình truy hồi cho test (Chương 21)

Bắc chốt 16/10/2026 14:00 (tin nhắn "vậy thì tôi chốt"). Không đổi sau thời điểm này; mọi thay đổi phải ghi lý do và chạy lại dev.

- Tầng 1: RRF(BM25 k1 = 0,9, b = 0,3; F1-D2-s42), k = 10, n = 50, w = 2; đầu vào text_truy_hoi
- Re-ranker: không dùng (quy tắc (c) Ch.16 không đạt)
- GraphRAG: m = 5, n_seed = 3, e = 3, cạnh THAM_CHIEU + QUY_DINH_CHI_TIET, chiều ra, biến thể đợt 2 tắt

Mã băm SHA-1 lúc chốt:

```
445ec82275c8c07234b95ad74fb69880d7a41192  src/pipeline.py
e3a8c55104927f325a6450d8dea68545b97c425a  src/graph_retrieval.py
6bce54d8ec3fad26dc212c27ccda8d58a53cd4dd  src/query_preprocess.py
e052a59021d603501c405c6bd6d34b3ffa785567  src/retrievers.py
7d70d14706570d5a73ec473e43b9ecda0dd7b202  finetune/ket_qua/ch16/chon_rrf.json
e2f2fc1b5430874afa662c591f881894ccd9889a  finetune/ket_qua/bm25_tham_so.json
767c307d99945ba153a7d0fd5e4103c6a1b5c8d3  finetune/ket_qua/ch18/chon_graphrag.json
8fba9f243cece79ce7d0d5ecfb830d89369489f4  data/graph/nodes.csv
afc3af9bc90fa3ac6f01bad4185f28d5a7aebfef  data/graph/edges.csv
```

Ghi chú: Chương 19 sẽ sửa phần sinh câu trả lời trong `src/pipeline.py` nên mã băm file này sẽ đổi. Khi đó phải chạy lại truy hồi dev và chứng minh ngữ cảnh giống hệt (`finetune/ket_qua/ch18/ngu_canh_dev.jsonl`).
