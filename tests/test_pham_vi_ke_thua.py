"""Quy tac pham vi ke thua (R1): dieu sua doi luat khac (L116_2025.D43) - dan chieu khong ghi ten van ban thuoc
van ban ghi trong cau dan gan nhat, khong thuoc chinh L116. Cau van lay nguyen van tu units.jsonl (tru cau co danh
dau TU VIET)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from extract_refs import extract, pham_vi_ke_thua  # noqa: E402

DOCS = [{"doc_id": "L116_2025", "title": "Luật An ninh mạng số 116/2025/QH15", "number": "116/2025/QH15",
         "type": "Luật", "layer": "chinh"},
        {"doc_id": "L91_2025", "title": "Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15", "number": "91/2025/QH15",
         "type": "Luật", "layer": "chinh"},
        {"doc_id": "ND341_2026", "title": "Nghị định số 341/2026/NĐ-CP", "number": "341/2026/NĐ-CP",
         "type": "Nghị định", "layer": "tuy_chon"}]
K2_LEAD = ("Thay thế, bãi bỏ một số cụm từ của Luật Bảo vệ quyền lợi người tiêu dùng số 19/2023/QH15 "
           "như sau:")


def U(uid, level, text="", lead="", parent=None):
    parts = uid.split(".")
    return {"id": uid, "doc_id": parts[0], "level": level, "text": text, "lead": lead,
            "parent_id": parent if parent is not None else (".".join(parts[:-1]) if len(parts) > 2 else parts[0])}


# Dich TON TAI trong L116 (de neu quy tac sai thi canh sai van duoc tao ra) + cay Dieu 43
BASE = [U("L116_2025.D15", "dieu"), U("L116_2025.D15.K1", "khoan", "x"), U("L116_2025.D19", "dieu"),
        U("L116_2025.D19.K1", "khoan", "x"), U("L116_2025.D19.K2", "khoan", "x"), U("L116_2025.D19.K3", "khoan", "x"),
        U("L116_2025.D43", "dieu"),
        U("L116_2025.D43.K2", "khoan", K2_LEAD, K2_LEAD),
        U("L91_2025.D5", "dieu"), U("L91_2025.D5.K1", "khoan", "x"),
        U("ND341_2026.D5", "dieu"), U("ND341_2026.D5.K3", "khoan", "x"), U("ND341_2026.D6", "dieu")]


def run(*extra):
    rows, unres, _ = extract(BASE + list(extra), DOCS)
    return rows, unres


def test_a_d43_k2_khong_con_tro_vao_l116():
    pa = U("L116_2025.D43.K2.Pa", "diem",
           'Thay thế cụm từ "an toàn thông tin" bằng cụm từ "an ninh thông tin" tại điểm d khoản 1 Điều 16; '
           'cụm từ "an toàn, an ninh thông tin" bằng cụm từ "an ninh mạng" tại khoản 1 Điều 15, tên Điều 19, '
           'khoản 1 và khoản 3 Điều 19;')
    pb = U("L116_2025.D43.K2.Pb", "diem", 'Bãi bỏ cụm từ "an toàn thông tin mạng," tại khoản 3 Điều 19.')
    rows, unres = run(pa, pb)
    assert not [r for r in rows if r["nguon"].startswith("L116_2025.D43.K2.") and r["loai"] == "THAM_CHIEU"]
    ngoai = [r for r in unres if r["nguon"] in (pa["id"], pb["id"])]
    assert ngoai and {(r["dich"], r["ly_do"]) for r in ngoai} == {("NGOAI:19/2023/QH15", "van ban ngoai corpus")}
    assert pham_vi_ke_thua(BASE + [pa])[pa["id"]] == "19/2023/QH15"


def test_b_nd341_d6_giu_nguyen():
    k2 = U("ND341_2026.D6.K2", "khoan",
           "Hồ sơ đề nghị cấp sửa đổi Giấy phép kinh doanh sản phẩm, dịch vụ mật mã dân sự lập thành 01 bộ, nộp theo "
           "quy định tại khoản 3 Điều 5 Nghị định này, gồm: Đơn đề nghị sửa đổi Giấy phép theo Mẫu số 02 Phụ lục III "
           "kèm theo Nghị định này.")
    rows, unres = run(k2)
    assert {(r["dich"], r["loai"]) for r in rows if r["nguon"] == k2["id"]} == {("ND341_2026.D5.K3", "THAM_CHIEU")}
    assert not [r for r in unres if r["nguon"] == k2["id"]]


def test_c_theo_quy_dinh_cua_luat_nay_khong_ke_thua():
    lead = "Tổ chức, cá nhân thực hiện theo quy định của Luật này:"                       # TU VIET
    k = U("L116_2025.D20.K1", "khoan", lead, lead, parent="L116_2025.D20")
    p = U("L116_2025.D20.K1.Pa", "diem", "Trường hợp quy định tại khoản 2 Điều 19;")  # TU VIET
    units = BASE + [U("L116_2025.D20", "dieu"), k, p]
    assert p["id"] not in pham_vi_ke_thua(units) and k["id"] not in pham_vi_ke_thua(units)
    rows, _, _ = extract(units, DOCS)
    assert {(r["dich"], r["loai"]) for r in rows if r["nguon"] == p["id"]} == {("L116_2025.D19.K2", "THAM_CHIEU")}


def test_d_tu_ghi_ten_van_ban_thang_pham_vi_ke_thua():
    p = U("L116_2025.D43.K2.Pc", "diem",                                                     # TU VIET
          "Thay thế cụm từ tại khoản 3 Điều 19 và tại Điều 5 của Luật số 91/2025/QH15; tại khoản 1 Điều 15 Luật này.")
    rows, unres = run(p)
    got = {(r["dich"], r["loai"]) for r in rows if r["nguon"] == p["id"]}
    assert ("L91_2025.D5", "THAM_CHIEU") in got                     # ghi so hieu van ban trong corpus
    assert ("L116_2025.D15.K1", "THAM_CHIEU") in got                # 'Luật này'
    assert ("L116_2025.D19.K3", "THAM_CHIEU") not in got            # khong ghi ten -> ke thua 19/2023
    assert {r["dich"] for r in unres if r["nguon"] == p["id"]} == {"NGOAI:19/2023/QH15"}
    rid = {r["dich"]: r["rule_id"] for r in rows + unres if r["nguon"] == p["id"]}
    assert rid == {"L91_2025.D5": "R_REF_SO_HIEU", "L116_2025.D15.K1": "R_REF_VB_NAY",
                   "NGOAI:19/2023/QH15": "R_SCOPE_INHERIT", "L91_2025": "R_VB_SO_HIEU"}


def test_moi_dong_co_rule_id():
    p = U("L116_2025.D20.K2", "khoan", "Chính phủ quy định chi tiết khoản 1 Điều 19, Điều 15 và điểm a khoản này.",
          parent="L116_2025.D20")                                                           # TU VIET
    rows, unres = run(U("L116_2025.D20", "dieu"), p)
    assert {r["rule_id"] for r in rows if r["nguon"] == p["id"]} == {"R_REF_CUNG_VB", "R_UY_QUYEN_GIAO"}
    assert all(r["rule_id"] for r in rows + unres)


def test_cap_gan_nhat_duoc_uu_tien():
    lead_dieu = "Sửa đổi một số điều của Luật Dữ liệu số 60/2024/QH15 như sau:"            # TU VIET
    d = U("L116_2025.D44", "dieu", lead_dieu, lead_dieu)
    k = U("L116_2025.D44.K1", "khoan", K2_LEAD, K2_LEAD)
    p = U("L116_2025.D44.K1.Pa", "diem", "Bãi bỏ khoản 3 Điều 19.")                         # TU VIET
    k2 = U("L116_2025.D44.K2", "khoan", "Bãi bỏ khoản 1 Điều 19.")                          # TU VIET
    kt = pham_vi_ke_thua(BASE + [d, k, p, k2])
    assert kt[p["id"]] == "19/2023/QH15" and kt[k2["id"]] == "60/2024/QH15"


def test_ngoai_corpus_ghi_so_hieu_ca_khi_ten_luat_dai():
    k12 = U("L116_2025.D43.K12", "khoan",
            'Bãi bỏ cụm từ "an toàn thông tin mạng," tại khoản 6 Điều 16 của Luật Công an nhân dân số 37/2018/QH14 '
            "đã được sửa đổi, bổ sung một số điều theo Luật số 21/2023/QH15; tại khoản 1 Điều 66 của Luật Bầu cử đại "
            "biểu Quốc hội và đại biểu Hội đồng nhân dân số 85/2015/QH13 đã được sửa đổi, bổ sung một số điều.")
    _, unres = run(k12)
    assert {r["dich"] for r in unres if r["loai"] == "THAM_CHIEU"} == {"NGOAI:37/2018/QH14", "NGOAI:85/2015/QH13"}
