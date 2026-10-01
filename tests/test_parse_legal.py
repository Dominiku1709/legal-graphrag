"""Kiem tra parse_legal.py (v2) tren doan trich that cua Luat 91 (tests/fixtures/L91_trich.txt).
Fixture co cai san 2 'loi': 'xoá' (dat dau kieu cu) va '72 ngày' (sai so voi ban chinh thuc)."""
import json
import shutil
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
import parse_legal as pl  # noqa: E402


@pytest.fixture()
def units(tmp_path, monkeypatch):
    import docx
    raw, interim, corpus, corr = (tmp_path / p for p in ("raw", "interim", "corpus", "corrections"))
    for p in (raw, interim, corpus, corr):
        p.mkdir()
    d = docx.Document()
    for line in (HERE / "fixtures" / "L91_trich.txt").read_text(encoding="utf-8").splitlines():
        d.add_paragraph(line)
    d.save(raw / "L91_2025__text_mau.docx")
    shutil.copy(HERE / "fixtures" / "L91_2025.csv", corr / "L91_2025.csv")
    (corpus / "documents.json").write_text(json.dumps([{
        "doc_id": "L91_2025", "short_title": "Luật BVDLCN 2025", "status": "con_hieu_luc"}]), encoding="utf-8")
    for name, val in (("RAW", raw), ("INTERIM", interim), ("CORPUS", corpus), ("CORR", corr),
                      ("DOCS_META", corpus / "documents.json")):
        monkeypatch.setattr(pl, name, val)
    pl.run_extract()
    pl.run_parse()
    rows = [json.loads(x) for x in (corpus / "units.jsonl").read_text(encoding="utf-8").splitlines()]
    return {u["id"]: u for u in rows}, json.loads((corpus / "documents.json").read_text(encoding="utf-8"))


def test_cau_truc(units):
    u, _ = units
    assert u["L91_2025.CII.M1"]["heading"].startswith("BẢO VỆ DỮ LIỆU CÁ NHÂN TRONG QUÁ TRÌNH")
    assert u["L91_2025.D23"]["parent_id"] == "L91_2025.CII.M1"
    assert u["L91_2025.D29"]["parent_id"] == "L91_2025.CII.M2"
    assert "L91_2025.D4.K1.Pdd" in u
    assert u["L91_2025.D35"]["text"].startswith("Việc kiểm tra")          # Dieu khong chia khoan


def test_chuan_hoa_va_sua_loi(units):
    u, _ = units
    assert "xóa" in u["L91_2025.D4.K1.Pd"]["text"]                          # xoá -> xóa
    assert "72 giờ" in u["L91_2025.D23.K1"]["text"]                         # ap dung data/corrections


def test_cau_dan(units):
    u, _ = units
    assert "Quyền của chủ thể dữ liệu cá nhân bao gồm" in u["L91_2025.D4.K1.Pc"]["text_with_context"]
    # Moi o v2: cau dan cap Dieu duoc dua vao ngu canh cua khoan
    ctx = u["L91_2025.D29.K2"]["text_with_context"]
    assert "Tổ chức, cá nhân cung cấp dịch vụ mạng xã hội" in ctx
    assert u["L91_2025.D4.K5"]["text"].endswith("Chính phủ quy định chi tiết khoản này.")


def test_dung_o_phan_ket(units):
    u, docs = units
    assert all("Trần Thanh Mẫn" not in x["text"] for x in u.values())
    assert docs[0]["preamble_bases"][0].startswith("Căn cứ Hiến pháp")
