"""Test Phan V: tien xu ly cau hoi, dinh kem ngu canh do thi, kiem tra trich dan."""
import csv
import datetime as dt
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from citation_check import check, citation_prf  # noqa: E402
from graph_api import NxGraph  # noqa: E402
from graph_retrieval import build_context  # noqa: E402
from query_preprocess import analyze  # noqa: E402

TODAY = dt.date(2026, 10, 1)


def test_nhac_thang_dieu_khoan_va_viet_tat():
    a = analyze("Theo khoản 1 Điều 23 Luật BVDLCN thì cty phải báo trong bao lâu?", TODAY)
    assert a["refs"] == ["L91_2025.D23.K1"] and a["doc_hint"] == "L91_2025"
    assert "công ty" in a["text_norm"] and a["qtype"] == "thoi_han_con_so"


def test_moc_thoi_gian_va_khong_dau():
    assert analyze("Năm 2025 công ty có phải lập hồ sơ không?", TODAY)["as_of"] == "2025-12-31"
    assert analyze("Ngày 15/3/2026 thì áp dụng luật nào?", TODAY)["as_of"] == "2026-03-15"
    assert analyze("cong ty co phai lap ho so danh gia tac dong khong", TODAY)["no_diacritics"] is True


@pytest.fixture()
def g(tmp_path):
    nodes = [("L", "VanBan", "con_hieu_luc"), ("C", "VanBan", "het_hieu_luc"), ("L.D1", "Dieu", "con_hieu_luc"),
             ("L.D1.K1", "Khoan", "con_hieu_luc"), ("L.D2", "Dieu", "con_hieu_luc"), ("L.D2.K1", "Khoan", "con_hieu_luc"),
             ("L.D2.K2", "Khoan", "con_hieu_luc"), ("C.D1", "Dieu", "het_hieu_luc"), ("C.D1.K1", "Khoan", "het_hieu_luc")]
    edges = [("L.D1", "L", "THUOC"), ("L.D2", "L", "THUOC"), ("L.D1.K1", "L.D1", "THUOC"), ("L.D2.K1", "L.D2", "THUOC"),
             ("L.D2.K2", "L.D2", "THUOC"), ("C.D1", "C", "THUOC"), ("C.D1.K1", "C.D1", "THUOC"),
             ("L.D1.K1", "L.D2", "THAM_CHIEU")]
    with open(tmp_path / "nodes.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "nhan", "ten", "doc_id", "number", "status", "layer", "order", "text"])
        for i, lab, st in nodes:
            w.writerow([i, lab, i, "", "", st, "", "", ""])
    with open(tmp_path / "edges.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["nguon", "dich", "loai", "cum_goc"])
        w.writerows([(a, b, t, "") for a, b, t in edges])
    return NxGraph(tmp_path)


def test_dinh_kem_theo_do_thi(g):
    ids = {"L.D1.K1", "L.D2.K1", "L.D2.K2", "C.D1.K1"}
    first = lambda q, k: [("L.D1.K1", 9.0), ("C.D1.K1", 8.0)]
    ctx = build_context("q", first, g, ids, {"C.D1.K1": "het_hieu_luc"}, m=2, e=3, n_seed=1)
    assert [c["id"] for c in ctx if c["nguon"] == "tang1"] == ["L.D1.K1"]          # van ban het hieu luc bi loc
    assert [c["id"] for c in ctx if c["nguon"] == "do_thi"] == ["L.D2.K1", "L.D2.K2"]  # Dieu 2 -> cac khoan cua no


def test_kiem_tra_trich_dan(g):
    texts = {"L.D1.K1": "phải thông báo chậm nhất là 72 giờ", "C.D1.K1": "nội dung cũ"}
    assert check("Phải thông báo chậm nhất là 72 giờ [L.D1.K1].", {"L.D1.K1"}, g, texts)["dat"]
    loi = lambda a: [e[0] for e in check(a, {"L.D1.K1", "C.D1.K1"}, g, texts)["loi"]]
    assert loi("Phải thông báo trong 72 ngày [L.D1.K1].") == ["E4"]
    assert loi("Nội dung cũ [C.D1.K1].") == ["E3"]      # (ban goc: "Theo quy định cũ" - nay con bi E6 vi gan nhu khong co chu trong doan trich)
    assert loi("Phải thông báo [L.D9.K9].") == ["E1"]
    assert loi("Phải thông báo [L.D2.K1].")[0] == "E2"   # L.D2.K1 khong co van ban trong `texts` -> them E6


def test_citation_prf():
    assert citation_prf(["A.D1.K1.Pa", "A.D2.K1"], ["A.D1.K1"]) == (0.5, 1.0)
