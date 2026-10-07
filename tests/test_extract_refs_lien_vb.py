"""Tham chieu LIEN VAN BAN (nghi dinh -> luat) - bo sung cho extract_refs.py tren corpus 12 van ban."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from extract_refs import extract  # noqa: E402

DOCS = [{"doc_id": "L116_2025", "title": "Luật An ninh mạng số 116/2025/QH15", "number": "116/2025/QH15",
         "type": "Luật", "layer": "chinh"},
        {"doc_id": "L91_2025", "title": "Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15", "number": "91/2025/QH15",
         "type": "Luật", "layer": "chinh"},
        {"doc_id": "ND333_2026", "title": "Nghị định số 333/2026/NĐ-CP quy định chi tiết một số điều",
         "number": "333/2026/NĐ-CP", "type": "Nghị định", "layer": "chinh"}]


def U(uid, text, level="khoan"):
    parts = uid.split(".")
    return {"id": uid, "level": level, "text": text, "parent_id": ".".join(parts[:-1]) if len(parts) > 2 else parts[0]}


BASE = [U("L116_2025.D9", "", "dieu"), U("L116_2025.D9.K5", "x"), U("L116_2025.D10", "", "dieu"),
        U("L116_2025.D10.K6", "x"), U("L116_2025.D12", "x", "dieu"), U("L91_2025.D26", "", "dieu"),
        U("L91_2025.D26.K1", "x"), U("ND333_2026.D9", "", "dieu"), U("ND333_2026.D9.K5", "x")]


def run(uid, text, level="khoan"):
    rows, unres, _ = extract(BASE + [U(uid, text, level)], DOCS)
    return {(r["dich"], r["loai"]) for r in rows if r["nguon"] == uid}, unres


def test_ten_ngan_cua_luat():
    got, _ = run("ND333_2026.D20.K1", "Thực hiện theo khoản 1 Điều 26 Luật Bảo vệ dữ liệu cá nhân.")
    assert got == {("L91_2025.D26.K1", "THAM_CHIEU")}


def test_danh_sach_dung_chung_pham_vi_va_quy_dinh_chi_tiet():
    got, _ = run("ND333_2026.D1", "Nghị định này quy định chi tiết khoản 5 Điều 9, khoản 6 Điều 10 và Điều 12 "
                                  "của Luật An ninh mạng về bảo vệ hệ thống thông tin.", "dieu")
    assert got == {("L116_2025.D9.K5", "QUY_DINH_CHI_TIET"), ("L116_2025.D10.K6", "QUY_DINH_CHI_TIET"),
                   ("L116_2025.D12", "QUY_DINH_CHI_TIET")}


def test_luat_cu_cung_ten_khong_nham_sang_luat_moi():
    got, unres = run("ND333_2026.D30.K1", "Hồ sơ lập theo Điều 9 Luật An ninh mạng năm 2018 tiếp tục có giá trị.")
    assert got == set()
    assert any(r["dich"].startswith("NGOAI:") for r in unres)


def test_dieu_nay_khong_bi_keo_sang_van_ban_khac():
    got, _ = run("ND333_2026.D9.K6", "Trường hợp quy định tại khoản 5 Điều này và Điều 12 của Luật An ninh mạng.")
    assert ("ND333_2026.D9.K5", "THAM_CHIEU") in got and ("L116_2025.D12", "THAM_CHIEU") in got
