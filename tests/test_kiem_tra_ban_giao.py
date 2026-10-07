"""kiem_tra_ban_giao.py phai bat duoc: nhay so, sai thu tu, sai thu bac, van ban khong co trong file goc."""
import io
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
import kiem_tra_ban_giao as kt  # noqa: E402


def cay_mau():
    return {"doc_id": "X", "chuong": [
        {"id": "X.CI", "so": "I", "ten": "A", "dieu": [
            {"id": "X.D1", "so": "1", "ten": "B", "khoan": [
                {"id": "X.D1.K1", "so": "1", "noi_dung": "k1:", "diem": [
                    {"id": "X.D1.K1.Pa", "so": "a", "noi_dung": "a"},
                    {"id": "X.D1.K1.Pb", "so": "b", "noi_dung": "b"},
                    {"id": "X.D1.K1.Pc", "so": "c", "noi_dung": "c"},
                    {"id": "X.D1.K1.Pd", "so": "d", "noi_dung": "d"},
                    {"id": "X.D1.K1.Pdd", "so": "đ", "noi_dung": "dd"},
                    {"id": "X.D1.K1.Pe", "so": "e", "noi_dung": "e"}]}]}]},
        {"id": "X.CII", "so": "II", "ten": "C", "dieu": [
            {"id": "X.D2", "so": "2", "ten": "D", "noi_dung": "x"}]}]}


def test_cay_dung_khong_loi():
    assert kt.kiem_cay(cay_mau()) == []


def test_bat_nhay_so_dieu():
    c = cay_mau()
    c["chuong"][1]["dieu"][0]["so"] = "3"          # Dieu 1 -> Dieu 3: thieu Dieu 2
    assert any("Điều" in e for e in kt.kiem_cay(c))


def test_bat_sai_thu_tu_diem():
    c = cay_mau()
    ds = c["chuong"][0]["dieu"][0]["khoan"][0]["diem"]
    ds[4]["so"] = "c"                                # d, c, e (loi cua ban text L116)
    assert kt.kiem_cay(c)


def test_bat_sai_thu_bac():
    c = cay_mau()
    k = c["chuong"][0]["dieu"][0]["khoan"][0]
    k["chuong"] = [{"id": "X.CIII", "so": "III", "ten": "Z"}]   # Chuong nam trong Khoan
    assert any("thứ bậc" in e for e in kt.kiem_cay(c))


def _docx(paras):
    body = "".join(f"<w:p><w:r><w:t>{p}</w:t></w:r></w:p>" for p in paras)
    xml = ('<?xml version="1.0" encoding="UTF-8"?><w:document xmlns:w="http://schemas.openxmlformats.org/'
           f'wordprocessingml/2006/main"><w:body>{body}</w:body></w:document>')
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("word/document.xml", xml)
    b.seek(0)
    return b


def test_doc_docx_doc_lap_va_tim_nguyen_van():
    goc = kt.doc_docx(_docx(["Điều 1. Tên", "1. Nội dung khoản “một”", "tiếp đoạn hai."]))
    assert kt.co_nguyen_van('Nội dung khoản "một" tiếp đoạn hai.', goc)      # noi 2 doan + chuan hoa ngoac kep
    assert not kt.co_nguyen_van("Nội dung bịa thêm", goc)
