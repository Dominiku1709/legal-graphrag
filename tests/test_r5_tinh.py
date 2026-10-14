"""R5: kappa, Wilson, hoi y va chot nhan tren sheet R2 that, dien nhan gia lap."""
import csv
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import r5_tinh as r5  # noqa: E402


def test_wilson_va_kappa():
    assert r5.wilson(8, 10) == (0.8, 0.4902, 0.9433)             # gia tri Wilson 95% chuan cho 8/10
    assert r5.wilson(10, 10)[2] == 1.0 and r5.wilson(0, 0) is None
    assert r5.kappa(list("DDSS"), list("DSSS")) == 0.5            # po = 0,75; pe = 0,5
    assert r5.kappa(list("DDSS"), list("DDSS")) == 1.0
    assert r5.dien_giai(0.85) == "gan nhu hoan toan" and r5.dien_giai(0.3) == "yeu"


def _dien(path, nguoi, sai_p=(), them_recall=None):
    """Dien sheet gia lap: precision DUNG (tru sai_p), unresolved dung theo quyet dinh he thong, recall 'khong co'."""
    from openpyxl import load_workbook
    wb = load_workbook(path)
    p = wb["precision"]
    for row in p.iter_rows(min_row=2):
        sai = row[0].value in sai_p
        row[9].value, row[10].value = ("SAI_DICH", "dich sai cap") if sai else ("DUNG", None)
    u = wb["unresolved"]
    for row in u.iter_rows(min_row=2):
        ngoai = row[6].value == "ngoai corpus"
        row[7].value = "NGOAI_DUNG" if ngoai else "KHONG_TON_TAI_DUNG"
        row[9].value = None if ngoai else "van ban goc dan sai"
    rc = wb["recall"]
    for row in rc.iter_rows(min_row=2):
        row[5].value = "không có"
    if them_recall:
        uid, dich = them_recall
        for row in rc.iter_rows(min_row=2):
            if row[1].value == uid:
                row[5].value = dich
    wb.save(path)


@pytest.fixture
def moi_truong(tmp_path, monkeypatch):
    dg = tmp_path / "danh_gia"
    (dg / "da_cham").mkdir(parents=True)
    for f in ("sample_precision.csv", "sample_unresolved.csv", "sample_recall.csv", "sampling_log.json"):
        shutil.copy(ROOT / "data" / "danh_gia" / f, dg / f)
    for n in r5.NGUOI:
        shutil.copy(ROOT / "data" / "danh_gia" / f"sheet_cham_{n}.xlsx", dg / "da_cham" / f"sheet_cham_{n}.xlsx")
    monkeypatch.setattr(r5, "DG", dg)
    monkeypatch.setattr(r5, "IN", dg / "da_cham")
    return dg


def test_sheet_chua_dien_bi_tu_choi(moi_truong):
    with pytest.raises(SystemExit):
        r5.buoc_kappa()


def test_kappa_hoi_y_chot(moi_truong):
    dg = moi_truong
    chung = next(r["unit_id"] for r in csv.DictReader(open(dg / "sample_recall.csv", encoding="utf-8-sig"))
                 if r["nhom"] == "chung")
    _dien(dg / "da_cham" / "sheet_cham_Minh.xlsx", "Minh", sai_p={"P005", "P100"}, them_recall=(chung, "L116_2025.D5.K1"))
    _dien(dg / "da_cham" / "sheet_cham_Bac.xlsx", "Bac")
    r5.buoc_kappa()
    kq = json.loads((dg / "kappa_truoc_hoi_y.json").read_text(encoding="utf-8"))
    assert kq["precision"]["tat_ca"]["n"] == 380 and kq["precision"]["tat_ca"]["dong_y"] == 378
    assert kq["precision"]["khong_pilot"]["n"] == 360 and kq["precision"]["khong_pilot"]["dong_y"] == 359  # P005 la pilot
    assert sum(kq["precision"][t]["n"] for t in r5.TANG) == 360
    hp = list(csv.DictReader(open(dg / "hoi_y_precision.csv", encoding="utf-8-sig")))
    hr = list(csv.DictReader(open(dg / "hoi_y_recall.csv", encoding="utf-8-sig")))
    assert [r["sample_id"] for r in hp] == ["P005", "P100"] and [(r["unit_id"], r["dich"]) for r in hr] == [(chung, "L116_2025.D5.K1")]
    with pytest.raises(SystemExit):                                # chua trong tai -> khong chot
        r5.buoc_chot()
    for p, cot, gia_tri in ((dg / "hoi_y_precision.csv", "nhan_chot", "DUNG"), (dg / "hoi_y_recall.csv", "giu", "co")):
        rows = list(csv.DictReader(open(p, encoding="utf-8-sig")))
        for r in rows:
            r[cot], r["ly_do_trong_tai"] = gia_tri, "doc lai van ban"
        with open(p, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    r5.buoc_kappa()                                               # chay lai KHONG mat phan da dien
    assert list(csv.DictReader(open(dg / "hoi_y_precision.csv", encoding="utf-8-sig")))[0]["nhan_chot"] == "DUNG"
    r5.buoc_chot()
    ev = json.loads((dg / "edge_eval.json").read_text(encoding="utf-8"))
    p = ev["precision"]
    assert p["THAM_CHIEU_cung_vb"]["so_cham"] == 150 and p["THAM_CHIEU_cung_vb"]["precision"] == 1.0
    assert "wilson95" in p["THAM_CHIEU_cung_vb"] and "wilson95" not in p["UY_QUYEN"]       # toan bo: khong CI
    assert p["QUY_DINH_CHI_TIET"]["tong_the"] == p["QUY_DINH_CHI_TIET"]["so_cham"] == 62
    assert ev["trong_tai"]["precision"] == 2
    assert ev["recall"]["trong_corpus"]["gold"] == 1
    labels = list(csv.DictReader(open(dg / "labels_final.csv", encoding="utf-8-sig")))
    assert len(labels) == 380 + 42 and all(x["nhan_cuoi"] for x in labels)
