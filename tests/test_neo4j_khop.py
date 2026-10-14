"""Neo4j (scripts/nap_neo4j.py) tra loi giong het NetworkX doc CSV (src/graph_api.py) tren do thi kg-v1.0.
Tu bo qua khi khong co Neo4j (.env / bien NEO4J_*) hoac Neo4j chua nap kg-v1.0."""
import csv
import os
import random
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from graph_api import Neo4jGraph, NxGraph  # noqa: E402

TAG = "kg-v1.0"


@pytest.fixture(scope="module")
def hai_ben():
    try:
        from dotenv import load_dotenv
        load_dotenv(ROOT / ".env")
    except ImportError:
        pass
    if not os.environ.get("NEO4J_URI"):
        pytest.skip("khong co NEO4J_URI")
    try:
        neo = Neo4jGraph(os.environ["NEO4J_URI"], os.environ["NEO4J_USER"], os.environ["NEO4J_PASSWORD"],
                         database=os.environ.get("NEO4J_DATABASE") or "neo4j")
        pb = neo._q("MATCH (p:PhienBan) RETURN p.tag AS tag")
    except Exception as e:                                       # Neo4j khong chay / sai database
        pytest.skip(f"khong ket noi duoc Neo4j: {type(e).__name__}")
    if [r["tag"] for r in pb] != [TAG]:
        neo.close()
        pytest.skip(f"Neo4j chua nap {TAG} (chay scripts/nap_neo4j.py)")
    yield NxGraph(ROOT / "data" / "graph"), neo
    neo.close()


def _don_vi(n=200, seed=0):
    ids = [r["id"] for r in csv.DictReader(open(ROOT / "data" / "graph" / "nodes.csv", encoding="utf-8-sig"))
           if r["nhan"] in ("Chuong", "Muc", "Dieu", "Khoan", "Diem")]
    return random.Random(seed).sample(ids, n)


def test_dem_khop(hai_ben):
    nx_, neo = hai_ben
    assert neo._q("MATCH (n:Nut) RETURN count(n) AS c")[0]["c"] == nx_.G.number_of_nodes()
    assert neo._q("MATCH ()-[e]->() RETURN count(e) AS c")[0]["c"] == nx_.G.number_of_edges()


def test_truy_van_khop_tren_200_don_vi(hai_ben):
    nx_, neo = hai_ben
    for u in _don_vi():
        assert neo.containing_doc(u) == nx_.containing_doc(u), u
        assert neo.siblings(u) == nx_.siblings(u), u
        for loai in (("THAM_CHIEU",), ("THAM_CHIEU", "QUY_DINH_CHI_TIET", "UY_QUYEN")):
            assert neo.refs(u, "out", loai) == nx_.refs(u, "out", loai), (u, loai)
        assert neo.refs(u, "in") == nx_.refs(u, "in"), u


def test_uy_quyen_va_lan_can_khop(hai_ben):
    nx_, neo = hai_ben
    nguon_uq = sorted({u for u, _, e in nx_.G.edges(data=True) if e["loai"] == "UY_QUYEN"})
    assert len(nguon_uq) == 44
    for u in nguon_uq:
        assert [list(x) for x in neo.delegation_docs(u)] == [list(x) for x in nx_.delegation_docs(u)], u
    for u in _don_vi(30, seed=1):
        assert neo.neighbors([u], hops=2) == nx_.neighbors([u], hops=2), u
