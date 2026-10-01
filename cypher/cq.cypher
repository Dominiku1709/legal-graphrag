// cq.cypher - 12 cau hoi nang luc (Chuong 9) viet cho do thi da nap bang load_neo4j.py (Chuong 12).
// Ket qua ky vong (tinh bang NetworkX tren cung du lieu): data/graph/expected_cq.json

// CQ1 - Khai niem "dữ liệu cá nhân nhạy cảm" duoc dinh nghia o dau?
MATCH (u:DonVi)-[:DINH_NGHIA]->(k:KhaiNiem {id: "KN:dữ liệu cá nhân nhạy cảm"}) RETURN u.id AS ket_qua;

// CQ2 - Khoan 2 Dieu 14 dan chieu toi dau?
MATCH (:DonVi {id: "L91_2025.D14.K2"})-[:THAM_CHIEU]->(d:DonVi) RETURN d.id AS ket_qua ORDER BY ket_qua;

// CQ3 - Ai dan chieu toi Dieu 19 hoac don vi con cua no?
MATCH (t:DonVi) WHERE t.id = "L91_2025.D19" OR t.id STARTS WITH "L91_2025.D19."
MATCH (s:DonVi)-[:THAM_CHIEU]->(t) RETURN DISTINCT s.id AS ket_qua ORDER BY ket_qua;

// CQ4 - "Buoc an": khoan 3 Dieu 2 giao Chinh phu -> nghi dinh nao (con hieu luc) huong dan chinh luat do?
MATCH (u:DonVi {id: "L91_2025.D2.K3"})-[:THUOC*1..6]->(home:VanBan)
MATCH (u)-[:UY_QUYEN]->(:CoQuan)-[:BAN_HANH]->(nd:VanBan)-[:HUONG_DAN]->(home)
WHERE nd.status <> "het_hieu_luc"
RETURN nd.doc_id AS ket_qua, nd.status AS status;

// CQ5 - Van ban nao huong dan Luat 91, do ai ban hanh?
MATCH (cq:CoQuan)-[:BAN_HANH]->(nd:VanBan)-[:HUONG_DAN]->(:VanBan {doc_id: "L91_2025"})
RETURN nd.doc_id AS ket_qua, cq.ten AS co_quan;

// CQ6 - Van ban nao chac chan con hieu luc (status da xac nhan)?
MATCH (vb:VanBan {status: "con_hieu_luc"}) RETURN vb.doc_id AS ket_qua ORDER BY ket_qua;

// CQ7 - Van ban nao thay the NĐ 13/2023?
MATCH (moi:VanBan)-[:THAY_THE]->(:VanBan {doc_id: "ND13_2023"}) RETURN moi.doc_id AS ket_qua;

// CQ8 - Bao nhieu don vi nhac toi (ap dung cho) ben kiem soat du lieu ca nhan?
MATCH (u:DonVi)-[:AP_DUNG_CHO]->(:ChuThe {id: "CT:bên kiểm soát dữ liệu cá nhân"}) RETURN count(DISTINCT u) AS ket_qua;

// CQ9 - Nhung don vi nao de cap "dữ liệu cá nhân nhạy cảm"?
MATCH (u:DonVi)-[:DE_CAP]->(:KhaiNiem {id: "KN:dữ liệu cá nhân nhạy cảm"}) RETURN u.id AS ket_qua ORDER BY ket_qua;

// CQ10 - Khoan dung truoc/sau khoan 5 Dieu 8, va Dieu chua no?
MATCH (k:DonVi {id: "L91_2025.D8.K5"})-[:THUOC]->(p)
OPTIONAL MATCH (a)-[:KE_TIEP]->(k) OPTIONAL MATCH (k)-[:KE_TIEP]->(b)
RETURN a.id AS truoc, b.id AS sau, p.id AS cha;

// CQ11 - Kiem tra ma trich dan (chay voi $ma = "L91_2025.D23.K1" va "L91_2025.D23.K9")
OPTIONAL MATCH (u:DonVi {id: $ma})-[:THUOC*1..6]->(vb:VanBan)
RETURN $ma AS ma, vb IS NOT NULL AS ton_tai, vb.doc_id AS van_ban, vb.status AS status;

// CQ12 - Duong di ngan nhat (THAM_CHIEU hoac THUOC, bo qua huong) giua D37.K1.Pd va D23.K1
MATCH p = shortestPath((a:DonVi {id: "L91_2025.D37.K1.Pd"})-[:THAM_CHIEU|THUOC*..4]-(b:DonVi {id: "L91_2025.D23.K1"}))
RETURN [n IN nodes(p) | n.id] AS ket_qua;
