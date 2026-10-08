"""Danh sach dan chieu (R1, dot 2): ten van ban o cuoi danh sach ';', cau dan cap cha goi luat bang ten,
'khoản N, khoản M Điều X' va 'điểm ... khoản A và khoản B'. Cau van lay nguyen van tu units.jsonl (doi chieu ban
TVPL trong data/raw), tru cau co danh dau TU VIET."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from extract_refs import extract  # noqa: E402

DOCS = [{"doc_id": "L116_2025", "title": "Luật An ninh mạng số 116/2025/QH15", "number": "116/2025/QH15",
         "type": "Luật", "layer": "chinh"},
        {"doc_id": "L91_2025", "title": "Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15", "number": "91/2025/QH15",
         "type": "Luật", "layer": "chinh"},
        {"doc_id": "ND356_2025", "title": "Nghị định số 356/2025/NĐ-CP", "number": "356/2025/NĐ-CP",
         "type": "Nghị định", "layer": "chinh"},
        {"doc_id": "ND343_2026", "title": "Nghị định số 343/2026/NĐ-CP", "number": "343/2026/NĐ-CP",
         "type": "Nghị định", "layer": "chinh"},
        {"doc_id": "ND341_2026", "title": "Nghị định số 341/2026/NĐ-CP", "number": "341/2026/NĐ-CP",
         "type": "Nghị định", "layer": "chinh"},
        {"doc_id": "ND333_2026", "title": "Nghị định số 333/2026/NĐ-CP", "number": "333/2026/NĐ-CP",
         "type": "Nghị định", "layer": "chinh"},
        {"doc_id": "ND330_2026", "title": "Nghị định số 330/2026/NĐ-CP", "number": "330/2026/NĐ-CP",
         "type": "Nghị định", "layer": "chinh"}]


def U(uid, level, text="", lead="", parent=None):
    parts = uid.split(".")
    return {"id": uid, "doc_id": parts[0], "level": level, "text": text, "lead": lead,
            "parent_id": parent if parent is not None else (".".join(parts[:-1]) if len(parts) > 2 else parts[0])}


def cay(doc, spec):
    """spec: {dieu: {khoan: 'diem chu cai' hoac ''}} -> cac don vi Dieu/Khoan/Diem co ton tai."""
    out = []
    for d, ks in spec.items():
        out.append(U(f"{doc}.D{d}", "dieu"))
        for k, ps in ks.items():
            out.append(U(f"{doc}.D{d}.K{k}", "khoan", "x"))
            out += [U(f"{doc}.D{d}.K{k}.P{'dd' if p == 'đ' else p}", "diem", "x") for p in ps.split()]
    return out


ND356_D1 = ("Nghị định này quy định chi tiết khoản 2, khoản 3 Điều 2; khoản 5 Điều 4; khoản 3 Điều 6; khoản 5 Điều 9; "
            "khoản 3 Điều 17; khoản 7 Điều 20; khoản 7 Điều 21; khoản 4 Điều 22; khoản 5 Điều 23; khoản 3 Điều 27; "
            "khoản 6 Điều 30; điểm b khoản 4 Điều 31; khoản 3 Điều 33; Điều 35; khoản 4 Điều 38 Luật Bảo vệ dữ liệu "
            "cá nhân và quy định các biện pháp để tổ chức thi hành Luật về nghiên cứu, phát triển các giải pháp bảo vệ "
            "dữ liệu cá nhân, cơ quan chuyên trách bảo vệ dữ liệu cá nhân, Cổng thông tin quốc gia về bảo vệ dữ liệu cá "
            "nhân; trách nhiệm của các bộ, ngành, địa phương trong bảo vệ dữ liệu cá nhân; kinh phí bảo đảm hoạt động "
            "bảo vệ dữ liệu cá nhân.")
L91_DICH = ["D2.K2", "D2.K3", "D4.K5", "D6.K3", "D9.K5", "D17.K3", "D20.K7", "D21.K7", "D22.K4", "D23.K5",
            "D27.K3", "D30.K6", "D31.K4.Pb", "D33.K3", "D35", "D38.K4"]


def test_nd356_ten_luat_cuoi_danh_sach_cham_phay():
    # L91 co du 16 dich; ND356 co san cac Dieu/Khoan trung so (de neu sai thi canh sai van duoc tao ra)
    l91 = cay("L91_2025", {2: {2: "", 3: ""}, 4: {5: ""}, 6: {3: ""}, 9: {5: ""}, 17: {3: ""}, 20: {7: ""},
                           21: {7: ""}, 22: {4: ""}, 23: {5: ""}, 27: {3: ""}, 30: {6: ""}, 31: {4: "a b"},
                           33: {3: ""}, 35: {}, 38: {4: ""}})
    nd = cay("ND356_2025", {2: {2: "", 3: ""}, 6: {3: ""}, 17: {3: ""}, 21: {7: ""}, 22: {4: ""}, 23: {5: ""},
                            27: {3: ""}, 33: {3: ""}, 35: {}})
    src = U("ND356_2025.D1", "dieu", ND356_D1, parent="ND356_2025")
    rows, unres, _ = extract(l91 + nd + [src], DOCS)
    got = {(r["dich"], r["loai"]) for r in rows if r["nguon"] == src["id"] and r["loai"] != "THAM_CHIEU_VB"}
    assert got == {(f"L91_2025.{x}", "QUY_DINH_CHI_TIET") for x in L91_DICH}
    assert not [r for r in unres if r["nguon"] == src["id"]]


def test_nd343_cau_dan_cha_goi_luat_bang_ten():
    lead = "Nghị định này quy định chi tiết một số điều của Luật An ninh mạng, gồm:"
    l116 = cay("L116_2025", {5: {1: "a b c d đ e g h i k l m n o"}, 8: {2: ""}, 22: {4: ""}, 34: {5: ""}})
    nd = cay("ND343_2026", {5: {1: ""}, 8: {2: ""}, 22: {}})
    k1 = U("ND343_2026.D1.K1", "khoan", lead, lead)
    pa = U("ND343_2026.D1.K1.Pa", "diem",
           "Điểm a, b, c, d, đ, e, g, h, i, k, l, m khoản 1 Điều 5, khoản 2 Điều 8, khoản 5 Điều 34 thuộc phạm vi "
           "quản lý của Bộ Quốc phòng;")  # rut gon danh sach
    pb = U("ND343_2026.D1.K1.Pb", "diem", "Khoản 4 Điều 22 về ngăn chặn xung đột thông tin trên không gian mạng.")
    rows, unres, _ = extract(l116 + nd + [U("ND343_2026.D1", "dieu"), k1, pa, pb], DOCS)
    got = {(r["nguon"], r["dich"], r["loai"]) for r in rows if r["nguon"].startswith("ND343_2026.D1.K1.")}
    diem = [f"L116_2025.D5.K1.P{'dd' if p == 'đ' else p}" for p in "a b c d đ e g h i k l m".split()]
    assert got == {(pa["id"], d, "QUY_DINH_CHI_TIET") for d in diem + ["L116_2025.D8.K2", "L116_2025.D34.K5"]} | \
        {(pb["id"], "L116_2025.D22.K4", "QUY_DINH_CHI_TIET")}
    assert not [r for r in unres if r["nguon"].startswith("ND343_2026")]


def test_nd341_diem_khoan_dung_truoc_va_bien_phap_thi_hanh():
    l116 = cay("L116_2025", {28: {1: "a b", 2: "a b c", 3: ""}, 29: {3: ""}})
    src = U("ND341_2026.D1", "dieu",
            "Nghị định này quy định chi tiết điểm a khoản 1, điểm c khoản 2, khoản 3 Điều 28, khoản 3 Điều 29 và "
            "biện pháp thi hành Luật An ninh mạng về sản phẩm mật mã dân sự, dịch vụ mật mã dân sự.", parent="ND341_2026")
    rows, unres, _ = extract(l116 + [src], DOCS)
    got = {(r["dich"], r["loai"]) for r in rows if r["nguon"] == src["id"]}
    assert got == {(d, "QUY_DINH_CHI_TIET") for d in
                   ("L116_2025.D28.K1.Pa", "L116_2025.D28.K2.Pc", "L116_2025.D28.K3", "L116_2025.D29.K3")}
    assert not [r for r in unres if r["nguon"] == src["id"]]


def test_cau_dan_chi_nhac_ten_luat_khong_ke_thua():
    # ND333_2026.D25.K1: cau dan nhac 'Điều 34 của Luật An ninh mạng' nhung khong khai bao pham vi
    lead = ("Cơ sở được tổ chức hoạt động tập huấn kiến thức, kỹ năng chuyên sâu về an ninh mạng cho các đối tượng "
            "quy định tại Điều 34 của Luật An ninh mạng khi đáp ứng đầy đủ các điều kiện sau đây:")
    l116 = cay("L116_2025", {24: {}, 34: {}})
    nd = cay("ND333_2026", {24: {}, 27: {}})
    k1 = U("ND333_2026.D25.K1", "khoan", lead, lead)
    pc = U("ND333_2026.D25.K1.Pc", "diem",
           "Có đội ngũ giảng viên đáp ứng chuẩn kiến thức, kỹ năng chuyên sâu tương ứng với chuẩn kiến thức, kỹ năng "
           "quy định tại Điều 24 và đáp ứng yêu cầu tại Điều 27 của Nghị định này;")
    rows, _, _ = extract(l116 + nd + [U("ND333_2026.D25", "dieu"), k1, pc], DOCS)
    assert {r["dich"] for r in rows if r["nguon"] == pc["id"]} == {"ND333_2026.D24", "ND333_2026.D27"}


def test_nd333_hoac_dieu_cua_luat():
    l116 = cay("L116_2025", {7: {}, 13: {}})
    nd = cay("ND333_2026", {7: {}})
    src = U("ND333_2026.D3.K6", "khoan",
            "Hành vi vi phạm pháp luật về an ninh thông tin mạng là hành vi vi phạm pháp luật về an ninh mạng phát sinh "
            "trong hoạt động bảo đảm an ninh thông tin mạng, thuộc trường hợp quy định tại Điều 7 hoặc Điều 13 của "
            "Luật An ninh mạng.")
    rows, _, _ = extract(l116 + nd + [U("ND333_2026.D3", "dieu"), src], DOCS)
    assert {(r["dich"], r["loai"]) for r in rows if r["nguon"] == src["id"]} == \
        {("L116_2025.D7", "THAM_CHIEU"), ("L116_2025.D13", "THAM_CHIEU")}


# ---- 'điểm ... khoản A và khoản B Điều này' (ND330) ----
def _nd330(dieu, spec, src_id, text):
    units = cay("ND330_2026", {dieu: spec}) + [U(src_id, "diem" if ".P" in src_id else "khoan", text)]
    rows, unres, _ = extract(units, DOCS)
    return ({r["dich"] for r in rows if r["nguon"] == src_id}, {r["dich"] for r in unres if r["nguon"] == src_id})


def test_nhan_cheo_khoan_sau_khong_co_diem_lay_ca_khoan():
    got, unres = _nd330(43, {1: "a b c d", 2: "a b", 4: "a"}, "ND330_2026.D43.K4.Pa",
                        "Buộc hủy, xóa tới mức không thể khôi phục dữ liệu cá nhân thu thập, xử lý khi không có sự đồng "
                        "ý hợp lệ đối với hành vi vi phạm tại điểm a, c khoản 1 và khoản 2 Điều này;")
    assert got == {"ND330_2026.D43.K1.Pa", "ND330_2026.D43.K1.Pc", "ND330_2026.D43.K2"} and not unres
    got, unres = _nd330(58, {2: "a b", 3: "", 4: "a b"}, "ND330_2026.D58.K4.Pb",
                        "Đình chỉ có thời hạn hoạt động cung cấp dịch vụ bảo vệ dữ liệu cá nhân từ 06 tháng đến 12 "
                        "tháng đối với hành vi vi phạm quy định tại điểm a, b khoản 2 và khoản 3 Điều này.")
    assert got == {"ND330_2026.D58.K2.Pa", "ND330_2026.D58.K2.Pb", "ND330_2026.D58.K3"} and not unres


def test_nhan_cheo_diem_dung_truoc_trong_danh_sach():
    got, unres = _nd330(61, {1: "a b c d", 2: "a b c d", 3: "", 4: "a b"}, "ND330_2026.D61.K4.Pa",
                        "Buộc hủy, xóa tới mức không thể khôi phục dữ liệu cá nhân đã thu thập, xử lý trái quy định đối "
                        "với hành vi vi phạm quy định tại điểm c, d khoản 1, điểm c, d khoản 2 và khoản 3 Điều này;")
    assert got == {"ND330_2026.D61.K1.Pc", "ND330_2026.D61.K1.Pd", "ND330_2026.D61.K2.Pc", "ND330_2026.D61.K2.Pd",
                   "ND330_2026.D61.K3"} and not unres


def test_nhan_cheo_phan_phoi_khi_khoan_sau_co_du_diem():
    # Dieu 37 khoan 9: khoan 5 co du diem b, c -> doc phan phoi (doi chieu ban TVPL)
    got, _ = _nd330(37, {4: "a b c d đ e", 5: "a b c d đ e g h", 9: "a b c"}, "ND330_2026.D37.K9.Pb",
                    "Buộc thu hồi đầu số, kho số viễn thông do thực hiện hành vi vi phạm tại các điểm b và c khoản 4 và "
                    "khoản 5 Điều này;")
    assert got == {"ND330_2026.D37.K4.Pb", "ND330_2026.D37.K4.Pc", "ND330_2026.D37.K5.Pb", "ND330_2026.D37.K5.Pc"}
    # Dieu 11 khoan 4: khoan 1 khong co diem đ (loi soan thao ban goc) -> van la unresolved
    got, unres = _nd330(11, {1: "a b c d", 2: "a b c d đ", 4: ""}, "ND330_2026.D11.K4",
                        "Các nội dung xử phạt quy định tại điểm d, đ khoản 1 và khoản 2 Điều này không áp dụng đối với "
                        "trường hợp cá nhân chia sẻ kinh nghiệm.")
    assert got == {"ND330_2026.D11.K1.Pd", "ND330_2026.D11.K2.Pd", "ND330_2026.D11.K2.Pdd"}
    assert unres == {"ND330_2026.D11.K1.Pdd"}


def test_cham_phay_khong_lan_khi_co_chu_xen_giua():
    # TU VIET: ';' kem chu khac -> hai menh de doc lap, khong lan ten luat ve truoc
    l91 = cay("L91_2025", {5: {}})
    nd = cay("ND356_2025", {3: {1: ""}})
    src = U("ND356_2025.D4.K1", "khoan", "Thực hiện theo khoản 1 Điều 3; trường hợp khác áp dụng Điều 5 Luật Bảo vệ "
                                          "dữ liệu cá nhân.")
    rows, _, _ = extract(l91 + nd + [U("ND356_2025.D4", "dieu"), src], DOCS)
    assert {r["dich"] for r in rows if r["nguon"] == src["id"]} == {"ND356_2025.D3.K1", "L91_2025.D5"}
