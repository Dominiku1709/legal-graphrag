# Chạy thử đầu–cuối không cần LLM (bộ sinh trích nguyên văn)

Nguồn: `data/runs/llm`. Khoảng tin cậy 95% bootstrap theo câu. Các độ đo tính trên câu trong phạm vi và không bị từ chối, trừ hai cột từ chối.

## Mô hình: `extractive`

| Cấu hình | Số câu | Trích dẫn P | Trích dẫn R | Con số đúng | Mã bịa (E1)/mã | Có lỗi kiểm chứng (E1–E7) | Câu không trích (W1) | Từ chối nhầm | Từ chối đúng | Token vào/ra TB | Sinh lại / dự phòng |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 | 49 | 0.245 [0.17; 0.33] | 0.379 [0.24; 0.52] | 39.9% | 0.0% | 0.0% [0%; 0%] | 0.0% | 0.0% | 0.0% | 0 / 0 | 0.0% / 0.0% |
| P-đồ thị | 49 | 0.245 [0.17; 0.33] | 0.379 [0.24; 0.52] | 39.9% | 0.0% | 0.0% [0%; 0%] | 0.0% | 0.0% | 0.0% | 0 / 0 | 0.0% / 0.0% |
| P (nháp đầu) | 49 | 0.245 | 0.379 | 39.9% | 0.0% | 0.0% [0%; 0%] | 0.0% | — | — | — | — |
| P | 49 | 0.245 [0.17; 0.33] | 0.379 [0.24; 0.52] | 39.9% | 0.0% | 0.0% [0%; 0%] | 0.0% | 0.0% | 0.0% | 0 / 0 | 0.0% / 0.0% |

McNemar trên "có lỗi kiểm chứng" (cặp câu cùng được trả lời):

| So sánh | Chỉ vế trái có lỗi | Chỉ vế phải có lỗi | p (hai phía) |
|---|---|---|---|
| P so với B1 | 0 | 0 | 1.000 |
| P so với P-đồ thị | 0 | 0 | 1.000 |
| P so với P (nháp đầu) | 0 | 0 | 1.000 |

