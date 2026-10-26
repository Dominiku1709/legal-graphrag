# -*- coding: utf-8 -*-
"""chay_cq_neo4j.py - Chuong 12 (nhiem vu 12.1-12.3): sau khi nap Neo4j, doi chieu voi NetworkX.
  1. So nut theo nhan, so canh theo loai trong Neo4j  vs  build_graph.py (expected_cq.json["dem"])
  2. Chay 17 truy van cypher/cq.cypher (CQ11 chay voi 2 ma)  vs  expected_cq.json["cq"]
  3. Cac ham graph_api.Neo4jGraph tren bo ma do                vs  expected_cq.json["ham"] (NxGraph)
Ra: docs/ch12/so_khop_neo4j.{json,md}. KHONG sua expected cho khop: neu khac, tim nguyen nhan (muc 12.5 tai lieu).
Chay: NEO4J_URI=bolt://localhost:7687 NEO4J_USER=neo4j NEO4J_PASSWORD=... python src/chay_cq_neo4j.py
"""
import csv
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from expected_cq import MA_DO  # noqa: E402
from graph_api import Neo4jGraph  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DONVI = {"Chuong", "Muc", "Dieu", "Khoan", "Diem"}


def doc_cq(path=ROOT / "cypher" / "cq.cypher"):
    """{'CQ1': cypher, ...}: moi khoi bat dau bang '// CQn -', ket thuc o dau ';'."""
    out, cur, buf = {}, None, []
    for line in open(path, encoding="utf-8"):
        m = re.match(r"//\s*(CQ\d+)\s*-", line)
        if m:
            cur, buf = m.group(1), []
            continue
        if cur and not line.lstrip().startswith("//") and line.strip():
            buf.append(line.rstrip())
            if line.rstrip().endswith(";"):
                out[cur] = "\n".join(buf).rstrip(";")
                cur = None
    return out


def chuan(v):
    if isinstance(v, list):
        return [chuan(x) for x in v]
    if isinstance(v, tuple):
        return [chuan(x) for x in v]
    if isinstance(v, dict):
        return {k: chuan(x) for k, x in v.items()}
    return v


def khoa(row):
    r = dict(row)
    if "cac_khoan_cung_dieu" in r:
        r["cac_khoan_cung_dieu"] = sorted(r["cac_khoan_cung_dieu"])
    return json.dumps(r, ensure_ascii=False, sort_keys=True)


def main():
    exp = json.load(open(ROOT / "data/graph/expected_cq.json", encoding="utf-8"))
    ord_ = {r["id"]: int(r["order"]) if r["order"] else 0
            for r in csv.DictReader(open(ROOT / "data/graph/nodes.csv", encoding="utf-8-sig"))}
    neo = Neo4jGraph(os.environ["NEO4J_URI"], os.environ["NEO4J_USER"], os.environ["NEO4J_PASSWORD"])
    kq = {"dem": {}, "cq": {}, "ham": {}}
    try:
        # 1. dem
        nut = {}
        for r in neo._q("MATCH (n) RETURN labels(n) AS l, count(*) AS c"):
            ten = [x for x in r["l"] if x != "DonVi"]
            nut[ten[0] if ten else "DonVi"] = nut.get(ten[0] if ten else "DonVi", 0) + r["c"]
        canh = {r["t"]: r["c"] for r in neo._q("MATCH ()-[e]->() RETURN type(e) AS t, count(*) AS c")}
        kq["dem"] = {"nut": {"neo4j": nut, "ky_vong": exp["dem"]["nut"], "khop": nut == exp["dem"]["nut"]},
                     "canh": {"neo4j": canh, "ky_vong": exp["dem"]["canh"], "khop": canh == exp["dem"]["canh"]}}
        # 2. CQ
        for cq, cy in doc_cq().items():
            e = exp["cq"][cq]
            if cq == "CQ11":
                dong = [r for ma in ("L91_2025.D23.K1", "L91_2025.D99.K1") for r in neo._q(cy, ma=ma)]
            else:
                dong = neo._q(cy)
            dong = chuan(dong)
            if e["kieu"] == "duong_di":
                p_neo = dong[0]["ket_qua"] if dong else None
                p_exp = e["dong"][0]["ket_qua"] if e["dong"] else None
                hop_le = bool(p_neo) and p_neo[0] == p_exp[0] and p_neo[-1] == p_exp[-1]
                khop = hop_le and len(p_neo) == len(p_exp)
                ghi = f"neo4j {p_neo} | ky vong (do dai {len(p_exp) - 1}) {p_exp}"
            else:
                a, b = sorted(map(khoa, dong)), sorted(map(khoa, e["dong"]))
                khop = a == b
                if khop and e["kieu"] == "thu_tu_ord":
                    seq = [ord_[r["ket_qua"]] for r in dong]
                    khop = seq == sorted(seq)
                ghi = f"{len(dong)} dong neo4j / {len(e['dong'])} dong ky vong"
                if not khop:
                    ghi += f" | thua {sorted(set(a) - set(b))[:3]} | thieu {sorted(set(b) - set(a))[:3]}"
            kq["cq"][cq] = {"khop": khop, "ghi": ghi}
        # 3. ham graph_api
        H = exp["ham"]
        ham = {"refs_out": {m: neo.refs(m) for m in MA_DO["refs_out"]},
               "refs_in": {m: neo.refs(m, "in") for m in MA_DO["refs_in"]},
               "containing_doc": {m: chuan(neo.containing_doc(m)) for m in MA_DO["containing_doc"]},
               "neighbors_2buoc": {"|".join(m): neo.neighbors(m, hops=2) for m in MA_DO["neighbors"]},
               "siblings": {m: list(neo.siblings(m)) for m in MA_DO["siblings"]},
               "delegation_docs": {m: [list(x) for x in neo.delegation_docs(m)] for m in MA_DO["delegation_docs"]},
               "mentions": {m: neo.mentions(m) for m in MA_DO["mentions"]},
               "check_citation": {m: neo.check_citation(m) for m in MA_DO["check_citation"]},
               "get_unit": {m: neo.get_unit(m) for m in MA_DO["get_unit"]}}
        for f, v in ham.items():
            for m, x in v.items():
                y = H[f][m]
                kq["ham"][f"{f}({m})"] = {"khop": chuan(x) == y, "neo4j": chuan(x), "ky_vong": y}
    finally:
        neo.close()
    out = ROOT / "docs" / "ch12"
    out.mkdir(parents=True, exist_ok=True)
    (out / "so_khop_neo4j.json").write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding="utf-8")
    n_cq = sum(v["khop"] for v in kq["cq"].values())
    n_ham = sum(v["khop"] for v in kq["ham"].values())
    md = ["# Đối chiếu Neo4j với NetworkX (nhiệm vụ 12.1–12.3)", "",
          "Sinh bởi `src/chay_cq_neo4j.py` sau khi nạp bằng `src/load_neo4j.py --wipe`. Kỳ vọng: `data/graph/expected_cq.json` "
          "(`src/expected_cq.py`, NetworkX trên cùng CSV).", "",
          f"- Số nút theo nhãn: **{'KHỚP' if kq['dem']['nut']['khop'] else 'KHÁC'}**; số cạnh theo loại: "
          f"**{'KHỚP' if kq['dem']['canh']['khop'] else 'KHÁC'}**",
          f"- Các truy vấn `cypher/cq.cypher`: **{n_cq}/{len(kq['cq'])} khớp**",
          f"- Hàm `graph_api` (Neo4jGraph vs NxGraph): **{n_ham}/{len(kq['ham'])} khớp**", "",
          "| CQ | Khớp | Ghi chú |", "|---|---|---|"]
    md += [f"| {k} | {'✓' if v['khop'] else '✗'} | {v['ghi']} |" for k, v in kq["cq"].items()]
    md += ["", "| Hàm(mã) | Khớp |", "|---|---|"] + [f"| `{k}` | {'✓' if v['khop'] else '✗ ' + json.dumps(v['neo4j'], ensure_ascii=False)[:120]} |"
                                                   for k, v in kq["ham"].items()]
    if not kq["dem"]["nut"]["khop"] or not kq["dem"]["canh"]["khop"]:
        md += ["", "Đếm Neo4j: " + json.dumps(kq["dem"], ensure_ascii=False)]
    (out / "so_khop_neo4j.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
