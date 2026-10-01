# -*- coding: utf-8 -*-
"""expected_cq.py - Tinh ket qua ky vong cua 12 CQ bang NetworkX (Chuong 12), ghi data/graph/expected_cq.json.
Sau khi nap Neo4j, chay cq.cypher va so voi file nay: phai GIONG HET."""
import json
import sys
from pathlib import Path

import networkx as nx

sys.path.insert(0, str(Path(__file__).resolve().parent))
from graph_api import NxGraph  # noqa: E402

g = NxGraph()
G = g.G


def ins(n, loai):
    return sorted(u for u, _, e in G.in_edges(n, data=True) if e["loai"] == loai)


H = nx.Graph([(u, v) for u, v, e in G.edges(data=True) if e["loai"] in ("THAM_CHIEU", "THUOC")])
res = {
    "CQ1": ins("KN:dữ liệu cá nhân nhạy cảm", "DINH_NGHIA"),
    "CQ2": g.refs("L91_2025.D14.K2"),
    "CQ3": g.refs("L91_2025.D19", "in"),
    "CQ4": g.delegation_docs("L91_2025.D2.K3"),
    "CQ5": [(vb, G.nodes[cq]["ten"]) for vb in ins("L91_2025", "HUONG_DAN") for cq in ins(vb, "BAN_HANH")],
    "CQ6": sorted(n for n, a in G.nodes(data=True) if a["nhan"] == "VanBan" and a["status"] == "con_hieu_luc"),
    "CQ7": ins("ND13_2023", "THAY_THE"),
    "CQ8": len(set(ins("CT:bên kiểm soát dữ liệu cá nhân", "AP_DUNG_CHO"))),
    "CQ9": g.mentions("KN:dữ liệu cá nhân nhạy cảm"),
    "CQ10": {"truoc_sau": g.siblings("L91_2025.D8.K5"), "cha": g._out("L91_2025.D8.K5", "THUOC")[0]},
    "CQ11": [g.check_citation("L91_2025.D23.K1"), g.check_citation("L91_2025.D23.K9")],
    "CQ12": nx.shortest_path(H, "L91_2025.D37.K1.Pd", "L91_2025.D23.K1"),
}
out = Path(__file__).resolve().parents[1] / "data" / "graph" / "expected_cq.json"
out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
for k, v in res.items():
    print(k, v)
