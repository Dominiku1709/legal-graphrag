"""Cay long nhau (build_tree.py) phai giu dung thu bac va dung nguoc ra lai duoc ban phang units.jsonl."""
import json
import shutil
import sys
from pathlib import Path

import docx
import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
import build_tree as bt  # noqa: E402
import parse_legal as pl  # noqa: E402


@pytest.fixture()
def cay(tmp_path, monkeypatch):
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
    units = pl.load_units()
    docs = json.loads((corpus / "documents.json").read_text(encoding="utf-8"))
    return units, bt.build(units, docs)


def test_thu_bac(cay):
    _, tree = cay
    doc = tree[0]
    c2 = next(n for n in doc["chuong"] if n["id"] == "L91_2025.CII")      # Van ban > Chuong
    m1 = c2["muc"][0]                                                       # Chuong > Muc
    assert m1["id"] == "L91_2025.CII.M1"
    d23 = next(n for n in m1["dieu"] if n["id"] == "L91_2025.D23")          # Muc > Dieu
    assert d23["khoan"][0]["id"] == "L91_2025.D23.K1"                       # Dieu > Khoan
    d4 = next(n for n in doc["chuong"][0]["dieu"] if n["id"] == "L91_2025.D4")
    assert [p["so"] for p in d4["khoan"][0]["diem"]][:5] == ["a", "b", "c", "d", "đ"]   # Khoan > Diem


def test_dung_nguoc_khop_ban_phang(cay):
    units, tree = cay
    keys = ("id", "doc_id", "level", "number", "parent_id", "order", "heading", "lead", "text")
    flat = bt.flatten(tree)
    assert [{k: u[k] for k in keys} for u in units] == flat
