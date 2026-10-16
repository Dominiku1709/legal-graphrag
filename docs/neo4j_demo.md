# Xem đồ thị kg-v1.0 trong Neo4j

**Nguồn chính của đồ thị là các file CSV trong `data/graph/` ở tag `kg-v1.0`.** Neo4j chỉ dùng để xem, demo và truy vấn. Không sửa dữ liệu trong Neo4j; muốn đổi đồ thị thì sửa luật trích, sinh lại CSV và ra tag mới.

## 1. Kết nối
Tạo file `.env` ở gốc repo (đã có trong `.gitignore`, mật khẩu không bị commit):
```
NEO4J_URI=neo4j://127.0.0.1:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=<mat-khau>
NEO4J_DATABASE=neo4j
```
`NEO4J_DATABASE` là tên **database** bên trong instance (mặc định `neo4j`), không phải tên instance trong Neo4j Desktop.

## 2. Nạp và kiểm tra
```
python scripts/nap_neo4j.py           # database đích phải trống
python scripts/nap_neo4j.py --xoa     # xoá sạch database đích rồi nạp lại
python scripts/nap_neo4j.py --thu-muc <thư mục> --xoa   # đọc 4 file CSV/JSON từ thư mục thường, không cần git
python -m pytest -q tests/test_neo4j_khop.py
```
- Script đọc CSV **trực tiếp từ tag** (`git show kg-v1.0:...`), không đọc working tree. Nạp xong, script so số node theo nhãn và số cạnh theo loại với `kg_stats.json` của tag; nếu lệch thì thoát với mã lỗi 1.
- Test so `Neo4jGraph` với `NxGraph` (`src/graph_api.py`) trên 200 đơn vị ngẫu nhiên, 44 điểm uỷ quyền và 30 phép mở rộng 2 bước: kết quả phải giống hệt. Test tự bỏ qua khi không có Neo4j.
- Kết quả lần nạp 2026-10-14: 4.559 node, 8.948 cạnh, khớp `kg_stats.json`; test 3/3 đạt.

## 3. Sơ đồ dữ liệu
| Thành phần | Trong Neo4j |
|---|---|
| Node | Nhãn theo cột `nhan` (`VanBan`, `Chuong`, `Muc`, `Dieu`, `Khoan`, `Diem`, `KhaiNiem`, `CoQuan`) cộng nhãn chung `Nut`. Chương → Điểm có thêm nhãn `DonVi`. Thuộc tính lấy từ `nodes.csv` (`id`, `ten`, `text`, `doc_id`, `status`, `order`, …); `VanBan` có thêm `doc_id` |
| Cạnh | Kiểu quan hệ = cột `loai` (9 loại). Thuộc tính `cum_goc`; cạnh do bộ trích sinh có thêm `rule_id`, `cap_dich` |
| Phiên bản | `(:PhienBan {tag, commit, nap_luc})` |

Mã đơn vị: `<văn bản>.D<điều>.K<khoản>.P<điểm>`, điểm đ viết `Pdd`. Ví dụ `L91_2025.D9.K5`.

## 4. Câu truy vấn demo
Mở Neo4j Browser (Neo4j Desktop → **Open**). Câu nào trả về `p` (đường đi) thì hiện dạng đồ thị; câu trả về cột thì hiện dạng bảng. Trong Browser, bấm vào nhãn node ở khung bên phải và chọn caption là `id` hoặc `ten` để dễ đọc.

**4.1 Bản đang nạp**
```cypher
MATCH (p:PhienBan) RETURN p.tag, p.commit, p.nap_luc
```

**4.2 Cấu trúc một Điều** (Luật 91 Điều 9 – Sự đồng ý của chủ thể dữ liệu cá nhân: 5 khoản)
```cypher
MATCH p = (x:DonVi)-[:THUOC*1..2]->(d:Dieu {id: 'L91_2025.D9'}) RETURN p
```

**4.3 Nghị định 356 quy định chi tiết những điều khoản nào của Luật 91** (16 điều khoản)
```cypher
MATCH p = (n:Nut)-[:QUY_DINH_CHI_TIET]->(t:Nut)
WHERE n.id STARTS WITH 'ND356_2025' AND t.id STARTS WITH 'L91_2025'
RETURN p
```
Dạng bảng: thay `RETURN p` bằng `RETURN t.id, left(t.text, 80) ORDER BY t.order`.

**4.4 Điểm uỷ quyền của Luật 91 và văn bản quy định chi tiết trực tiếp** (18 điểm)
```cypher
MATCH (u:DonVi)-[:UY_QUYEN]->(cq:CoQuan)
WHERE u.id STARTS WITH 'L91_2025'
OPTIONAL MATCH (nd:Nut)-[:QUY_DINH_CHI_TIET]->(t:DonVi)
WHERE t.id = u.id OR u.id STARTS WITH t.id + '.'
RETURN u.id AS diem_uy_quyen, cq.ten AS co_quan,
       collect(DISTINCT split(nd.id, '.')[0]) AS van_ban_qdct
ORDER BY u.id
```
Câu này chỉ xét quy định chi tiết **trực tiếp** (chính điểm đó hoặc cấp cha). Bảng độ phủ chính thức là của R6, có thêm các trường hợp phủ qua điểm khác, ví dụ `L91_2025.D20.K6.Pd` được phủ qua `D20.K7`.

**4.5 Mười đơn vị được tham chiếu nhiều nhất** (đứng đầu: `ND330_2026.D5`, 17 lần)
```cypher
MATCH (s)-[:THAM_CHIEU]->(t:DonVi)
RETURN t.id AS don_vi, t.ten AS ten, count(*) AS so_lan
ORDER BY so_lan DESC, don_vi LIMIT 10
```

**4.6 Ma trận dẫn chiếu giữa các văn bản** (chỉ có chiều nghị định → luật)
```cypher
MATCH (a:DonVi)-[e:THAM_CHIEU|QUY_DINH_CHI_TIET]->(b:DonVi)
WITH split(a.id, '.')[0] AS tu, split(b.id, '.')[0] AS toi, type(e) AS loai
WHERE tu <> toi
RETURN tu, toi, loai, count(*) AS so_canh ORDER BY so_canh DESC
```

**4.7 Chuỗi dẫn chiếu nhiều bước qua văn bản khác** (ví dụ `ND343_2026.D2.K1 → ND343_2026.D1.K1.Pa → L116_2025.D10.K6 → L116_2025.D10.K1`)
```cypher
MATCH p = (a:DonVi)-[:THAM_CHIEU|QUY_DINH_CHI_TIET*2..3]->(b:DonVi)
WHERE split(a.id, '.')[0] <> split(b.id, '.')[0]
  AND all(n IN nodes(p) WHERE single(m IN nodes(p) WHERE m = n))
RETURN p LIMIT 5
```

**4.8 Chu trình dẫn chiếu duy nhất** (Luật 116 Điều 15 khoản 4 ↔ 5, 6)
```cypher
MATCH p = (a:DonVi)-[:THAM_CHIEU]->(b:DonVi)-[:THAM_CHIEU]->(a)
WHERE a.id < b.id RETURN p
```

**4.9 Văn bản hướng dẫn từng luật**
```cypher
MATCH p = (vb:VanBan)-[:HUONG_DAN]->(l:VanBan) RETURN p
```

**4.10 Một lỗi đã biết, xem kèm `rule_id`** (tên cơ quan bị dính đuôi câu; R7 mục 2)
```cypher
MATCH (a:Nut {id: 'ND329_2026.D11.K4.Pa'})-[e:UY_QUYEN]->(cq:CoQuan)
RETURN a.id, cq.id, e.rule_id, e.cum_goc
```

## 5. Lưu ý
- Neo4j không thay đổi số liệu của paper: R5, R6, R7 vẫn tính trên CSV. Câu truy vấn ở đây là để minh hoạ.
- Muốn nạp lại (ví dụ khi có tag mới): `python scripts/nap_neo4j.py --tag <tag> --xoa`.
- `src/graph_api.py` (lớp `Neo4jGraph`) dùng đúng sơ đồ này. Đã kiểm khớp với `NxGraph` qua `tests/test_neo4j_khop.py`.
