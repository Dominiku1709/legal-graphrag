"""Theo bang gop y ra soat corpus (2026-10-05) va yeu cau GVHD 'MOT file units.jsonl + documents.json':
dinh dang, lop lich su + quan he hai chieu, can cu ban hanh, phieu kiem tra giu ket qua, luu y hieu luc."""
import csv
import json
import shutil
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import parse_legal as pl  # noqa: E402

DOCS = {d["doc_id"]: d for d in json.loads((ROOT / "data" / "corpus" / "documents.json").read_text(encoding="utf-8"))}


def test_mot_file_units_va_documents():
    from kiem_tra_ban_giao import kiem_dinh_dang
    units = [json.loads(x) for x in open(ROOT / "data" / "corpus" / "units.jsonl", encoding="utf-8")]
    assert kiem_dinh_dang(DOCS, units) == []
    assert not [p for p in (ROOT / "data" / "corpus").iterdir() if p.is_dir()]           # khong co thu muc tach van ban
    assert {u["doc_id"] for u in units} == {d for d, m in DOCS.items() if m["layer"] != "lich_su"}


def test_lop_lich_su_va_quan_he_hai_chieu():
    from kiem_tra_ban_giao import kiem_metadata
    assert kiem_metadata(DOCS) == []
    ls = {d: m for d, m in DOCS.items() if m["layer"] == "lich_su"}
    assert set(ls) == {"L24_2018", "L86_2015", "ND13_2023", "ND142_2016"}
    assert all(m["status"] == "het_hieu_luc" and m["effective_to"] for m in ls.values())
    assert DOCS["L24_2018"]["effective_to"] == DOCS["L116_2025"]["effective_from"] == "2026-07-01"
    assert DOCS["ND13_2023"]["effective_to"] == DOCS["ND356_2025"]["effective_from"]
    assert DOCS["ND142_2016"]["replaced_by"] == ["ND343_2026"]


def test_can_cu_ban_hanh_va_tt47():
    meta = [{"doc_id": "L91_2025", "number": "91/2025/QH15"}, {"doc_id": "L116_2025", "number": "116/2025/QH15"}]
    bases = ["Căn cứ Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15;",
             "Căn cứ Luật Xử lý vi phạm hành chính số 15/2012/QH13 được sửa đổi, bổ sung bởi Luật số 116/2025/QH15;"]
    assert pl.can_cu(bases, meta) == ["L91_2025"]                  # luat sua doi trong ngoac khong tinh la can cu
    assert DOCS["TT47_2026"]["guides"] == ["L116_2025"] and set(DOCS["TT47_2026"]["can_cu"]) == {"L91_2025", "L116_2025"}
    assert DOCS["TT47_2026"]["layer"] == "tuy_chon"


def test_metadata_nguon_va_doi_chieu_pdf():
    for d, m in DOCS.items():
        if m["layer"] == "lich_su":
            continue
        assert m["kiem_tra_pdf"]["co_lop_chu"] == m["has_text_layer"]
        assert m["doi_chieu_pdf"]["trang_thai"] == "da_doi_chieu"
        assert "chưa đối chiếu OCR" not in m["notes"] and "cần chạy check_pdf" not in m["notes"]
    assert DOCS["TT47_2026"]["has_text_layer"] == "mot_phan"


def test_phieu_kiem_tra_giu_ket_qua_da_dien(tmp_path, monkeypatch):
    shutil.copy(ROOT / "data" / "corpus" / "units.jsonl", tmp_path / "units.jsonl")
    monkeypatch.setattr(pl, "CORPUS", tmp_path)
    import review_ho_tro
    monkeypatch.setattr(review_ho_tro, "ho_tro", lambda doc_id, so: {})
    pl.run_sample()
    rows = list(csv.DictReader(open(tmp_path / "review_sheet.csv", encoding="utf-8-sig")))
    rows[0].update(nguoi_kiem_tra="Minh", ket_qua="dat")
    rows[1].update(nguoi_kiem_tra="Minh", ket_qua="loi", loai_loi="nhe", ghi_chu="thừa dấu cách", full_text="cũ")
    with open(tmp_path / "review_sheet.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=pl.REVIEW_COLS)
        w.writeheader()
        w.writerows(rows)
    pl.run_sample()                                                  # chay lai: KHONG duoc xoa ket qua
    moi = {r["id"]: r for r in csv.DictReader(open(tmp_path / "review_sheet.csv", encoding="utf-8-sig"))}
    assert moi[rows[0]["id"]]["ket_qua"] == "dat" and moi[rows[0]["id"]]["nguoi_kiem_tra"] == "Minh"
    assert moi[rows[1]["id"]]["loai_loi"] == "nhe" and moi[rows[1]["id"]]["ghi_chu"].startswith("[NỘI DUNG ĐÃ ĐỔI")
    assert len(moi) >= 12 * 3 and any("giai_thich_tu_ngu" in r["ly_do_chon"] for r in moi.values())


def test_luu_y_van_ban_het_hieu_luc():
    from pipeline import LegalQA
    fake = SimpleNamespace(docs=DOCS)
    note = LegalQA.luu_y_hieu_luc(fake, {"doc_hint": "L24_2018", "as_of": "2026-10-05"})
    assert "đã hết hiệu lực từ ngày 2026-07-01" in note and "116/2025/QH15" in note
    assert LegalQA.luu_y_hieu_luc(fake, {"doc_hint": "L24_2018", "as_of": "2025-12-31"}) == ""   # luc do con hieu luc
    assert LegalQA.luu_y_hieu_luc(fake, {"doc_hint": "L116_2025", "as_of": "2026-10-05"}) == ""


def test_thong_ke_doan_dai():
    units = [json.loads(x) for x in open(ROOT / "data" / "corpus" / "units.jsonl", encoding="utf-8")]
    md = "\n".join(pl.doan_dai(units))
    assert "ND327_2026.D7.K2.Ph" in md and "tiền tố" in md
