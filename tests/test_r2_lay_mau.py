"""R2: lay mau tai lap duoc, dung ke hoach mau, sheet khong lo rule_id / canh he thong."""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import r2_lay_mau as r2  # noqa: E402


def _data():
    load = lambda p: list(csv.DictReader(open(ROOT / "data" / "graph" / p, encoding="utf-8-sig")))
    units = [json.loads(x) for x in (ROOT / "data" / "corpus" / "units.jsonl").read_text(encoding="utf-8").splitlines()]
    return load("refs.csv"), load("edges.csv"), load("unresolved.csv"), units


def test_cung_seed_cung_mau():
    d = _data()
    a, b = r2.lay_mau(*d), r2.lay_mau(*d)
    assert a == b


def test_ke_hoach_mau():
    p, u, rc, log = r2.lay_mau(*_data())
    tt, sm = log["tong_the"], log["so_mau"]
    assert sm["THAM_CHIEU_cung_vb"] == min(150, tt["THAM_CHIEU_cung_vb"])
    for k in r2.TANG[1:]:                                   # tang nho: cham toan bo
        assert sm[k] == tt[k]
    assert len(p) == sum(sm[k] for k in r2.TANG) == len({r["sample_id"] for r in p})
    assert len({(r["nguon"], r["dich"], r["loai"]) for r in p}) == len(p)          # khong trung dong
    pilot = [r for r in p if r["dot"] == "pilot"]
    assert len(pilot) == 20 and {r["tang"] for r in pilot} == set(r2.TANG) and p[:20] == pilot
    assert sm["unresolved_khong_ton_tai"] == tt["unresolved_khong_ton_tai"] and len(u) == 40 + tt["unresolved_khong_ton_tai"]
    assert len(rc) == 100 and len({r["unit_id"] for r in rc}) == 100
    assert [sum(r["nhom"] == g for r in rc) for g in ("chung", "Minh", "Bac")] == [20, 40, 40]


def test_sheet_khong_lo_rule_id_va_canh_he_thong(tmp_path):
    from openpyxl import load_workbook
    refs, edges, unres, units_l = _data()
    p, u, rc, _ = r2.lay_mau(refs, edges, unres, units_l)
    units = {x["id"]: x for x in units_l}
    nodes = {r["id"]: r for r in csv.DictReader(open(ROOT / "data" / "graph" / "nodes.csv", encoding="utf-8-sig"))}
    f = tmp_path / "s.xlsx"
    r2.ghi_sheet(f, "Minh", p, u, rc, units, nodes, "0" * 40)
    wb = load_workbook(f, rich_text=True)
    for ws in wb.worksheets[1:]:
        head = [c.value for c in ws[1]]
        assert not {"rule_id", "tang", "ly_do"} & set(head)
        for row in ws.iter_rows(min_row=2, values_only=True):
            assert not any(str(v).startswith("R_") for v in row if v)
    rec = wb["recall"]
    assert rec.max_row - 1 == 60
    for row in rec.iter_rows(min_row=2, values_only=True):
        assert row[4:] == (None, None, None, None)              # khong dien san dan chieu he thong
    assert wb["precision"].max_row - 1 == len(p)
