"""R7: goi y loai loi, giu phan Phuc da chot, sinh bang loi vao giua hai moc trong bao cao (nhan R5 gia lap)."""
import csv
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import r7_phan_tich_loi as r7  # noqa: E402

COT_L = ["bang", "sample_id", "tang", "loai", "nguon", "dich", "rule_id", "nhan_Minh", "nhan_Bac", "nhan_cuoi",
         "dich_dung", "nguon_nhan", "ly_do_trong_tai"]


def _ghi(p, cols, rows):
    with open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


@pytest.fixture
def mt(tmp_path, monkeypatch):
    dg = tmp_path / "danh_gia"
    dg.mkdir()
    mau = {r["sample_id"]: r for r in csv.DictReader(open(ROOT / "data/danh_gia/sample_precision.csv", encoding="utf-8-sig"))}
    chon = {}
    for sid, r in mau.items():                                  # mot dong moi loai can thu
        if r["nguon"] == "ND329_2026.D11.K4.Pa" and r["loai"] == "UY_QUYEN":
            chon["uq"] = (sid, r, "SAI_DICH")
        if r["loai"] == "QUY_DINH_CHI_TIET" and "qd" not in chon:
            chon["qd"] = (sid, r, "KHONG_PHAI")
        if r["loai"] == "THAM_CHIEU" and "này" in r["cum_goc"] and "," not in r["cum_goc"] and "tc" not in chon:
            chon["tc"] = (sid, r, "SAI_DICH")
    assert set(chon) == {"uq", "qd", "tc"}
    loi = {sid: n for sid, _, n in chon.values()}
    rows = [{"bang": "precision", "sample_id": sid, "tang": r["tang"], "loai": r["loai"], "nguon": r["nguon"],
             "dich": r["dich"], "rule_id": r["rule_id"], "nhan_Minh": loi.get(sid, "DUNG"), "nhan_Bac": loi.get(sid, "DUNG"),
             "nhan_cuoi": loi.get(sid, "DUNG"), "dich_dung": "", "nguon_nhan": "dong_y", "ly_do_trong_tai": ""}
            for sid, r in mau.items()]
    rows.append({"bang": "unresolved", "sample_id": "U001", "tang": "van ban ngoai corpus", "loai": "THAM_CHIEU",
                 "nguon": "ND356_2025.D1", "dich": "NGOAI:x", "rule_id": "R_REF_TEN_VB", "nhan_Minh": "TRONG_CORPUS",
                 "nhan_Bac": "TRONG_CORPUS", "nhan_cuoi": "TRONG_CORPUS", "dich_dung": "L91_2025.D2.K2",
                 "nguon_nhan": "dong_y", "ly_do_trong_tai": ""})
    _ghi(dg / "labels_final.csv", COT_L, rows)
    _ghi(dg / "recall_gold.csv", ["unit_id", "nhom", "dich", "ngoai_corpus", "bat_duoc"],
         [{"unit_id": "ND330_2026.D16.K4.Pc", "nhom": "chung", "dich": "ND330_2026.D16.K1.Pa", "ngoai_corpus": "", "bat_duoc": ""},
          {"unit_id": "ND330_2026.D16.K4.Pc", "nhom": "chung", "dich": "ND330_2026.D16.K2.Pa", "ngoai_corpus": "", "bat_duoc": "co"}])
    bc = tmp_path / "R7.md"
    shutil.copy(ROOT / "reports" / "R7_error_taxonomy.md", bc)
    monkeypatch.setattr(r7, "DG", dg)
    monkeypatch.setattr(r7, "BAO_CAO", bc)
    return dg, bc, chon


def test_goi_y_chot_bang(mt):
    dg, bc, chon = mt
    r7.buoc_goi_y()
    rows = list(csv.DictReader(open(dg / "r7_phan_loai.csv", encoding="utf-8-sig")))
    assert len(rows) == 5                                         # 3 precision + 1 unresolved + 1 recall bo sot
    gy = {(r["nguon_loi"], r["nguon"]): r["goi_y"] for r in rows}
    assert gy[("precision", "ND329_2026.D11.K4.Pa")] == "UY_QUYEN_TEN_CO_QUAN"
    assert gy[("unresolved", "ND356_2025.D1")] == "NHAM_VAN_BAN"
    assert gy[("recall", "ND330_2026.D16.K4.Pc")] == "SAI_CAP"   # he thong co canh tho toi D16.K1
    with pytest.raises(SystemExit):                               # chua chot -> khong sinh bang
        r7.buoc_bang()
    for r in rows:
        r["loai_loi_chot"] = r["goi_y"]
    rows[0]["ghi_chu"] = "Phuc da xem"
    _ghi(dg / "r7_phan_loai.csv", r7.COT, rows)
    r7.buoc_goi_y()                                               # chay lai khong mat phan da chot
    rows2 = list(csv.DictReader(open(dg / "r7_phan_loai.csv", encoding="utf-8-sig")))
    assert all(r["loai_loi_chot"] for r in rows2) and rows2[0]["ghi_chu"] == "Phuc da xem"
    r7.buoc_bang()
    s = bc.read_text(encoding="utf-8")
    khoi = s[s.index(r7.MOC_DAU):s.index(r7.MOC_CUOI)]
    assert "Tổng số lỗi trong mẫu: **5**" in khoi and "ND329_2026.D11.K4.Pa" in khoi
    assert "Ảnh hưởng tới R6" in khoi and "bảng uỷ quyền R6" in khoi
    assert s.count(r7.MOC_DAU) == 1 and s.startswith("# R7")      # phan viet tay giu nguyen
    r7.buoc_bang()                                                # chay lai: van mot khoi
    assert bc.read_text(encoding="utf-8").count(r7.MOC_DAU) == 1
