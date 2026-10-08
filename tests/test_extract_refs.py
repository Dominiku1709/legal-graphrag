"""Test extract_refs.py voi cac mau tham chieu kho (Chuong 10).
Cau van lay tu Luat 91 (nguyen van) va mau cau thuong gap trong Nghi dinh (tu viet, danh dau ND_)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from extract_refs import extract  # noqa: E402

DOCS = [{"doc_id": "L91_2025", "title": "Luật Bảo vệ dữ liệu cá nhân", "number": "91/2025/QH15", "layer": "chinh"},
        {"doc_id": "ND356_2025", "title": "Nghị định quy định chi tiết Luật Bảo vệ dữ liệu cá nhân",
         "number": "356/2025/NĐ-CP", "layer": "chinh"}]


def U(uid, text, level="khoan"):
    parts = uid.split(".")
    return {"id": uid, "level": level, "text": text, "parent_id": ".".join(parts[:-1]) if len(parts) > 2 else parts[0]}


BASE = [U(f"L91_2025.D{d}", "", "dieu") for d in (2, 4, 8, 19, 21, 22, 33)] + \
       [U(f"L91_2025.D8.K{k}", "x") for k in (3, 4, 5, 6)] + \
       [U("L91_2025.D19.K1", "x"), U("L91_2025.D19.K1.Pb", "x", "diem"), U("L91_2025.D4.K3", "x"),
        U("L91_2025.D33.K2", "x"), U("L91_2025.D2.K3", "x"), U("ND356_2025.D5", "", "dieu")]


def run(uid, text, level="khoan"):
    rows, unres, internal = extract(BASE + [U(uid, text, level)], DOCS)
    return {(r["dich"], r["loai"]) for r in rows if r["nguon"] == uid}, unres, internal


def test_danh_sach_khoan_cung_dieu():
    got, _, _ = run("L91_2025.D8.K6", "Mức phạt tiền tối đa quy định tại các khoản 3, 4 và 5 Điều này được áp dụng đối với tổ chức;")
    assert got == {(f"L91_2025.D8.K{k}", "THAM_CHIEU") for k in (3, 4, 5)}


def test_diem_khoan_dieu_khac():
    got, _, _ = run("L91_2025.D16.K2.Pc", "trường hợp quy định tại điểm b khoản 1 Điều 19 của Luật này;", "diem")
    assert got == {("L91_2025.D19.K1.Pb", "THAM_CHIEU")}


def test_danh_sach_hon_hop():
    got, _, _ = run("L91_2025.D38.K2", "không thực hiện quy định tại Điều 21, Điều 22 và khoản 2 Điều 33 của Luật này trong thời gian 05 năm")
    assert got == {("L91_2025.D21", "THAM_CHIEU"), ("L91_2025.D22", "THAM_CHIEU"), ("L91_2025.D33.K2", "THAM_CHIEU")}


def test_dieu_nay_noi_bo_khong_tao_canh():
    got, _, internal = run("L91_2025.D22.K4", "Chính phủ quy định chi tiết Điều này.")
    assert ("L91_2025.D22", "THAM_CHIEU") not in got and internal == 1
    assert ("CQ:Chính phủ", "UY_QUYEN") in got


def test_uy_quyen_dang_theo_quy_dinh():
    got, _, _ = run("L91_2025.D20.K6.Pd", "Các trường hợp khác theo quy định của Chính phủ.", "diem")
    assert got == {("CQ:Chính phủ", "UY_QUYEN")}


def test_van_ban_theo_so_hieu():
    got, _, _ = run("L91_2025.D39.K1", "theo quy định của Nghị định số 356/2025/NĐ-CP")
    assert ("ND356_2025", "THAM_CHIEU_VB") in got


def test_van_ban_ngoai_corpus_theo_so_hieu():
    # NĐ 13/2023 da het hieu luc, khong co trong corpus -> chua giai quyet, khong tao canh
    got, unres, _ = run("L91_2025.D39.K1", "theo quy định của Nghị định số 13/2023/NĐ-CP ngày 17 tháng 4 năm 2023")
    assert not [d for d, loai in got if loai == "THAM_CHIEU_VB"]
    assert {(r["dich"], r["ly_do"]) for r in unres if r["loai"] == "THAM_CHIEU_VB"} == \
        {("NGOAI:13/2023/NĐ-CP", "van ban ngoai corpus")}


def test_nghi_dinh_dan_luat_khong_co_chu_cua():
    # ND_: mau cau thuong gap trong nghi dinh (tu viet)
    got, _, _ = run("ND356_2025.D5.K1", "Danh mục dữ liệu cá nhân nhạy cảm quy định tại khoản 3 Điều 2 Luật Bảo vệ dữ liệu cá nhân gồm:")
    assert got == {("L91_2025.D2.K3", "THAM_CHIEU")}


def test_nghi_dinh_quy_dinh_chi_tiet():
    got, _, _ = run("ND356_2025.D5.K2", "Nghị định này quy định chi tiết khoản 3 Điều 4 Luật Bảo vệ dữ liệu cá nhân.")
    assert got == {("L91_2025.D4.K3", "QUY_DINH_CHI_TIET")}


def test_khong_ton_tai_vao_danh_sach_chua_giai_quyet():
    got, unres, _ = run("L91_2025.D8.K7", "theo quy định tại khoản 9 Điều 8 của Luật này")
    assert not got and unres and unres[0]["ly_do"] == "khong ton tai trong corpus"
