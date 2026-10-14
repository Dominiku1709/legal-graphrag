"""Test graph_api (backend NetworkX) tren mot do thi nho. So khop Neo4j: tests/test_neo4j_khop.py."""
import csv
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from graph_api import NxGraph  # noqa: E402

NODES = [("L", "VanBan", "con_hieu_luc"), ("ND", "VanBan", "con_hieu_luc"), ("NDcu", "VanBan", "het_hieu_luc"),
         ("CQ:Chính phủ", "CoQuan", ""), ("L.D1", "Dieu", "con_hieu_luc"), ("L.D1.K1", "Khoan", "con_hieu_luc"),
         ("L.D1.K2", "Khoan", "con_hieu_luc"), ("L.D2", "Dieu", "con_hieu_luc"), ("L.D2.K1", "Khoan", "con_hieu_luc")]
EDGES = [("L.D1", "L", "THUOC"), ("L.D2", "L", "THUOC"), ("L.D1.K1", "L.D1", "THUOC"), ("L.D1.K2", "L.D1", "THUOC"),
         ("L.D2.K1", "L.D2", "THUOC"), ("L.D1.K1", "L.D1.K2", "KE_TIEP"), ("L.D2.K1", "L.D1.K2", "THAM_CHIEU"),
         ("L.D1.K2", "CQ:Chính phủ", "UY_QUYEN"), ("CQ:Chính phủ", "ND", "BAN_HANH"), ("CQ:Chính phủ", "NDcu", "BAN_HANH"),
         ("ND", "L", "HUONG_DAN"), ("NDcu", "L", "HUONG_DAN")]


@pytest.fixture()
def g(tmp_path):
    with open(tmp_path / "nodes.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "nhan", "ten", "doc_id", "number", "status", "layer", "order", "text"])
        for i, lab, st in NODES:
            w.writerow([i, lab, i, "", "", st, "", "", "noi dung " + i])
    with open(tmp_path / "edges.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["nguon", "dich", "loai", "cum_goc"])
        w.writerows([(a, b, t, "") for a, b, t in EDGES])
    return NxGraph(tmp_path)


def test_refs_va_containing_doc(g):
    assert g.refs("L.D2.K1") == ["L.D1.K2"]
    assert g.refs("L.D1", "in") == ["L.D2.K1"]          # ke ca tham chieu toi don vi con
    assert g.containing_doc("L.D1.K2") == ("L", "con_hieu_luc")


def test_buoc_an_loc_hieu_luc(g):
    assert g.delegation_docs("L.D1.K2") == [("ND", "con_hieu_luc")]
    assert len(g.delegation_docs("L.D1.K2", only_valid=False)) == 2


def test_siblings_neighbors_citation(g):
    assert g.siblings("L.D1.K2") == ("L.D1.K1", None)
    assert g.neighbors(["L.D1.K2"]) == ["L.D2.K1"]
    assert g.check_citation("L.D9.K9")["ton_tai"] is False
