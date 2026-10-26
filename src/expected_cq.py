# -*- coding: utf-8 -*-
"""expected_cq.py - Ket qua KY VONG cua 17 CQ trong cypher/cq.cypher, tinh bang NetworkX tren cung nodes.csv/edges.csv
(Chuong 12, nhiem vu 12.2). Moi CQ duoc tinh lai DUNG Y NGHIA cua truy van Cypher tuong ung (cung cot tra ve), de
src/chay_cq_neo4j.py so tung dong. Kem phan "ham": ket qua cac ham graph_api.NxGraph tren mot bo ma do (cho test so khop
Neo4jGraph, nhiem vu 12.3).
Chay: python src/expected_cq.py -> data/graph/expected_cq.json
Kieu so sanh: "tap" = tap cac dong (khong xet thu tu); "duong_di" = do dai duong ngan nhat + duong hop le;
              "thu_tu_ord" = tap dong + thu tu ord khong giam.
"""
import json
import sys
from itertools import product
from pathlib import Path

import networkx as nx

sys.path.insert(0, str(Path(__file__).resolve().parent))
from graph_api import DONVI, NxGraph  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
MA_DO = {"refs_out": ["L91_2025.D14.K2", "L116_2025.D9.K1", "ND356_2025.D1"],
         "refs_in": ["L91_2025.D19", "L91_2025.D17", "L116_2025.D9"],
         "containing_doc": ["L91_2025.D2.K3", "ND330_2026.D20.K1.Pa", "L91_2025.D99.K1"],
         "neighbors": [["L91_2025.D8.K6"], ["ND356_2025.D7.K1"]],
         "siblings": ["L91_2025.D8.K5", "L91_2025.D8.K1", "L116_2025.D9.K1"],
         "delegation_docs": ["L91_2025.D2.K3", "L91_2025.D20.K7"],
         "mentions": ["KN:dữ liệu cá nhân nhạy cảm", "KN:sự đồng ý"],
         "check_citation": ["L91_2025.D23.K1", "L91_2025.D23.K9", "L91_2025.D99.K1"],
         "get_unit": ["L91_2025.D2.K3", "ND330_2026.D54.K1"]}


def tinh(graph_dir=ROOT / "data" / "graph"):
    g = NxGraph(graph_dir)
    G = g.G
    A = G.nodes

    def la_dv(n):
        return n in A and A[n]["nhan"] in DONVI

    def ra(n, loai):
        return [v for _, v, e in G.out_edges(n, data=True) if e["loai"] == loai] if n in G else []

    def vao(n, loai):
        return [u for u, _, e in G.in_edges(n, data=True) if e["loai"] == loai] if n in G else []

    def to_tien_vb(u):          # (u)-[:THUOC*1..6]->(vb:VanBan)
        out, front = set(), {u}
        for _ in range(6):
            front = {p for n in front for p in ra(n, "THUOC")}
            out |= {p for p in front if A[p]["nhan"] == "VanBan"}
        return sorted(out)

    def null(x):          # load_neo4j.py luu chuoi rong "" nguyen dang (khong thanh null) -> giu nguyen
        return x

    cq = {}
    kn, ct = "KN:dữ liệu cá nhân nhạy cảm", "CT:bên kiểm soát dữ liệu cá nhân"
    cq["CQ1"] = ("tap", [{"ket_qua": u} for u in vao(kn, "DINH_NGHIA") if la_dv(u)])
    cq["CQ2"] = ("tap", [{"ket_qua": d} for d in sorted(set(ra("L91_2025.D14.K2", "THAM_CHIEU"))) if la_dv(d)])
    ts = [t for t in A if la_dv(t) and (t == "L91_2025.D19" or t.startswith("L91_2025.D19."))]
    cq["CQ3"] = ("tap", [{"ket_qua": s} for s in sorted({s for t in ts for s in vao(t, "THAM_CHIEU") if la_dv(s)})])
    u = "L91_2025.D2.K3"
    rows = []
    for home in to_tien_vb(u):
        for c in ra(u, "UY_QUYEN"):
            if A[c]["nhan"] != "CoQuan":
                continue
            for nd in ra(c, "BAN_HANH"):
                if A[nd]["nhan"] == "VanBan" and home in ra(nd, "HUONG_DAN") and A[nd]["status"] != "het_hieu_luc":
                    rows.append({"ket_qua": nd, "status": A[nd]["status"]})
    cq["CQ4"] = ("tap", rows)
    cq["CQ5"] = ("tap", [{"ket_qua": nd, "co_quan": A[c]["ten"]} for nd in vao("L91_2025", "HUONG_DAN") if A[nd]["nhan"] == "VanBan"
                         for c in vao(nd, "BAN_HANH") if A[c]["nhan"] == "CoQuan"])
    cq["CQ6"] = ("tap", [{"ket_qua": n} for n in sorted(A) if A[n]["nhan"] == "VanBan" and A[n]["status"] == "con_hieu_luc"])
    cq["CQ7"] = ("tap", [{"ket_qua": m} for m in vao("ND13_2023", "THAY_THE") if A[m]["nhan"] == "VanBan"])
    cq["CQ8"] = ("tap", [{"ket_qua": len({x for x in vao(ct, "AP_DUNG_CHO") if la_dv(x)})}])
    cq["CQ9"] = ("tap", [{"ket_qua": x} for x in sorted({x for x in vao(kn, "DE_CAP") if la_dv(x)})])
    k = "L91_2025.D8.K5"
    cq["CQ10"] = ("tap", [{"truoc": a, "sau": b, "cha": p} for p in ra(k, "THUOC")
                          for a in (vao(k, "KE_TIEP") or [None]) for b in (ra(k, "KE_TIEP") or [None])])
    r11 = []
    for ma in ("L91_2025.D23.K1", "L91_2025.D99.K1"):
        vbs = to_tien_vb(ma) if la_dv(ma) else []
        r11 += [{"ma": ma, "ton_tai": True, "van_ban": v, "status": A[v]["status"]} for v in vbs] or \
               [{"ma": ma, "ton_tai": False, "van_ban": None, "status": None}]
    cq["CQ11"] = ("tap", r11)
    H = nx.Graph([(a, b) for a, b, e in G.edges(data=True) if e["loai"] in ("THAM_CHIEU", "THUOC")])
    p = nx.shortest_path(H, "L91_2025.D37.K1.Pd", "L91_2025.D23.K1")
    cq["CQ12"] = ("duong_di", [{"ket_qua": p}] if len(p) - 1 <= 4 else [])
    r13 = []
    for k1 in ra("ND330_2026.D20.K1.Pa", "THUOC"):
        if not la_dv(k1):
            continue
        for d in ra(k1, "THUOC"):
            if la_dv(d):
                r13.append({"khoan_muc_phat": k1, "cau_dan": null(A[k1]["text"]),
                            "cac_khoan_cung_dieu": sorted(x for x in vao(d, "THUOC") if la_dv(x))})
    cq["CQ13"] = ("tap", r13)
    cq["CQ14"] = ("tap", [{"noi_dung": null(A["L91_2025.D25.K2.Pb"]["text"]), "cau_dan": null(A[k2]["text"])}
                          for k2 in ra("L91_2025.D25.K2.Pb", "THUOC") if la_dv(k2)])
    d54 = "ND330_2026.D54"
    con = {x for x in vao(d54, "THUOC") if la_dv(x)}
    con |= {y for x in list(con) for y in vao(x, "THUOC") if la_dv(y)}
    cq["CQ15"] = ("thu_tu_ord", [{"ket_qua": x, "noi_dung": null(A[x]["text"])}
                                 for x in sorted(con, key=lambda x: (int(A[x]["order"]) if A[x]["order"] else 0, x))])

    # 12.4: CQ cho cac loai cau da buoc con thieu (tong_hop, dieu_kien)
    def de_cap(kn_id):
        return {x for x in vao(kn_id, "DE_CAP") if la_dv(x)}
    cq["CQ16"] = ("tap", [{"ket_qua": x} for x in sorted(de_cap("KN:dữ liệu cá nhân cơ bản") & de_cap(kn))
                          if x.startswith("ND331_2026.")])
    cq["CQ17"] = ("tap", [{"ket_qua": x} for x in sorted(de_cap("KN:mật mã dân sự"))
                          if x.startswith("ND341_2026.") and "thu hồi" in A[x]["text"]])

    ham = {"refs_out": {m: g.refs(m) for m in MA_DO["refs_out"]},
           "refs_in": {m: g.refs(m, "in") for m in MA_DO["refs_in"]},
           "containing_doc": {m: g.containing_doc(m) for m in MA_DO["containing_doc"]},
           "neighbors_2buoc": {"|".join(m): g.neighbors(m, hops=2) for m in MA_DO["neighbors"]},
           "siblings": {m: list(g.siblings(m)) for m in MA_DO["siblings"]},
           "delegation_docs": {m: [list(x) for x in g.delegation_docs(m)] for m in MA_DO["delegation_docs"]},
           "mentions": {m: g.mentions(m) for m in MA_DO["mentions"]},
           "check_citation": {m: g.check_citation(m) for m in MA_DO["check_citation"]},
           "get_unit": {m: g.get_unit(m) for m in MA_DO["get_unit"]}}
    dem_nut = {}
    for n in A:
        dem_nut[A[n]["nhan"]] = dem_nut.get(A[n]["nhan"], 0) + 1
    dem_canh = {}
    for _, _, e in G.edges(data=True):
        dem_canh[e["loai"]] = dem_canh.get(e["loai"], 0) + 1
    return {"cq": {k: {"kieu": v[0], "dong": v[1]} for k, v in cq.items()}, "ham": ham,
            "dem": {"nut": dem_nut, "canh": dem_canh, "tong_nut": G.number_of_nodes(), "tong_canh": G.number_of_edges()}}


def main():
    res = tinh()
    out = ROOT / "data" / "graph" / "expected_cq.json"
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for k, v in res["cq"].items():
        s = json.dumps(v["dong"], ensure_ascii=False)
        print(k, v["kieu"], f"{len(v['dong'])} dong", s[:160])
    print("Tong:", res["dem"]["tong_nut"], "nut,", res["dem"]["tong_canh"], "canh ->", out)


if __name__ == "__main__":
    main()
