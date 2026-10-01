import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from build_index import VectorIndex  # noqa: E402
from evaluate_retrieval import paired_bootstrap, per_query  # noqa: E402
from retrievers import rrf  # noqa: E402


def test_quy_tac_trung_con_chau_duoc_tinh_cha_khong():
    m = per_query(["L.D19.K1.Pc", "x"], ["L.D19.K1"])
    assert m["R@1"] == 1.0 and m["MRR@10"] == 1.0
    m = per_query(["L.D19", "x"], ["L.D19.K1.Pc"])          # truy hoi ca Dieu khi can cu la diem: KHONG trung
    assert m["R@10"] == 0.0


def test_ndcg_hai_can_cu():
    m = per_query(["a", "x", "b"], ["a", "b"])
    assert abs(m["nDCG@10"] - (1 + 0.5) / (1 + 1 / np.log2(3))) < 1e-9
    assert m["R@1"] == 0.5 and m["R@3"] == 1.0


def test_mot_can_cu_khong_duoc_tinh_hai_lan():
    m = per_query(["L.D8.K3", "L.D8.K3.Pa"], ["L.D8.K3"])
    assert m["nDCG@10"] == 1.0


def test_rrf():
    out = rrf([[("a", 9), ("b", 8)], [("b", 5), ("c", 4)]])
    assert out[0][0] == "b"


def test_index_loc_hieu_luc():
    P = [{"id": "cu", "status": "het_hieu_luc"}, {"id": "moi", "status": "con_hieu_luc"}]
    vi = VectorIndex.build(np.array([[1, 0], [0.9, 0.1]]), P)
    assert vi.search(np.array([1, 0]), 1, only_valid=False)[0][0] == "cu"
    assert vi.search(np.array([1, 0]), 1)[0][0] == "moi"


def test_paired_bootstrap_bang_nhau():
    rows = {f"q{i}": {"R@5": 0.5} for i in range(10)}
    diff, p = paired_bootstrap(rows, rows, "R@5")
    assert diff == 0 and p == 1.0
