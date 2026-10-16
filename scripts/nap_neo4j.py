# -*- coding: utf-8 -*-
"""
nap_neo4j.py - Nap do thi kg-v1.0 vao Neo4j de XEM / DEMO. Nguon chinh van la CSV trong data/graph (tag kg-v1.0);
khong sua du lieu trong Neo4j.

- Mac dinh doc nodes.csv, edges.csv, refs.csv, kg_stats.json TRUC TIEP tu tag (git show <tag>:...), khong doc working
  tree. --thu-muc <dir>: doc 4 file do tu mot thu muc thuong (khong can git; vd goi zip gui ra ngoai); tag / commit
  lay tu <dir>/phien_ban.json neu co.
- Node: nhan theo cot `nhan` (VanBan, Chuong, Muc, Dieu, Khoan, Diem, KhaiNiem, CoQuan) + nhan chung `Nut`;
  Chuong..Diem them nhan `DonVi`; VanBan them thuoc tinh `doc_id` (khop src/graph_api.py Neo4jGraph).
- Canh: kieu quan he = cot `loai`; thuoc tinh `cum_goc`; canh do bo trich sinh them `rule_id`, `cap_dich` (tu refs.csv).
- Node (:PhienBan {tag, commit, nap_luc}) ghi ban dang nap.
- Database dich phai trong; neu khong, chi xoa khi chay voi --xoa.
- Sau khi nap: so node theo nhan, canh theo loai phai khop kg_stats.json cua tag (sai -> thoat ma 1).
Ket noi doc tu bien moi truong / .env: NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, NEO4J_DATABASE (mac dinh neo4j).
Chay: python scripts/nap_neo4j.py [--tag kg-v1.0] [--xoa]
      python scripts/nap_neo4j.py --thu-muc data --xoa
"""
import argparse
import csv
import io
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DON_VI = {"Chuong", "Muc", "Dieu", "Khoan", "Diem"}
NHAN = ("VanBan", "Chuong", "Muc", "Dieu", "Khoan", "Diem", "KhaiNiem", "CoQuan")
LO = 1000


class Nguon:
    """Doc file du lieu tu tag git (mac dinh) hoac tu mot thu muc thuong (--thu-muc)."""

    def __init__(self, tag, thu_muc=None):
        self.tag, self.dir = tag, Path(thu_muc) if thu_muc else None
        if self.dir:
            pb = self.dir / "phien_ban.json"
            meta = json.loads(pb.read_text(encoding="utf-8")) if pb.exists() else {}
            self.tag = meta.get("tag", tag)
            self.commit = meta.get("commit", "khong ro (doc tu thu muc)")
        else:
            self.commit = subprocess.run(["git", "-C", str(ROOT), "rev-list", "-n", "1", tag],
                                         capture_output=True, text=True).stdout.strip()

    def bytes(self, path):
        if self.dir:
            return (self.dir / Path(path).name).read_bytes()
        return git_show(self.tag, path)

    def csv(self, path):
        return list(csv.DictReader(io.StringIO(self.bytes(path).decode("utf-8-sig"))))


def git_show(tag, path):
    return subprocess.run(["git", "-C", str(ROOT), "show", f"{tag}:{path}"], capture_output=True, check=True).stdout


def ket_noi():
    try:
        from dotenv import load_dotenv
        load_dotenv(ROOT / ".env")                       # khong ghi de bien moi truong da dat
        load_dotenv(Path.cwd() / ".env")
    except ImportError:
        pass
    from neo4j import GraphDatabase
    from neo4j.exceptions import AuthError, ServiceUnavailable
    thieu = [k for k in ("NEO4J_URI", "NEO4J_USER", "NEO4J_PASSWORD") if not os.environ.get(k)]
    if thieu:
        sys.exit(f"Thieu {', '.join(thieu)}: tao file .env (xem .env.mau / docs/neo4j_demo.md)")
    d = GraphDatabase.driver(os.environ["NEO4J_URI"], auth=(os.environ["NEO4J_USER"], os.environ["NEO4J_PASSWORD"]))
    try:
        d.verify_connectivity()
    except ServiceUnavailable:
        sys.exit(f"Khong ket noi duoc Neo4j o {os.environ['NEO4J_URI']}: instance da Start chua? dung cong 7687 chua?")
    except AuthError:
        sys.exit("Sai NEO4J_USER / NEO4J_PASSWORD trong .env")
    return d, os.environ.get("NEO4J_DATABASE") or "neo4j"


def lo(rows, n=LO):
    for i in range(0, len(rows), n):
        yield rows[i:i + n]


def chuan_node(r):
    p = {k: v for k, v in r.items() if v not in ("", None)}
    if p.get("order", "").lstrip("-").isdigit():
        p["order"] = int(p["order"])
    if r["nhan"] == "VanBan":
        p["doc_id"] = r["id"]
    return p


def nap(tag, xoa, thu_muc=None):
    ng = Nguon(tag, thu_muc)
    tag, commit = ng.tag, ng.commit
    nodes = ng.csv("data/graph/nodes.csv")
    edges = ng.csv("data/graph/edges.csv")
    refs = {(r["nguon"], r["dich"], r["loai"]): r for r in ng.csv("data/graph/refs.csv")}
    stats = json.loads(ng.bytes("data/graph/kg_stats.json"))
    d, db = ket_noi()
    q = lambda cy, **p: d.execute_query(cy, p, database_=db)[0]
    co = q("MATCH (n) RETURN count(n) AS n")[0]["n"]
    if co and not xoa:
        sys.exit(f"Database '{db}' dang co {co} node. Chay lai voi --xoa de xoa sach roi nap.")
    if co:
        while q("MATCH (n) WITH n LIMIT 10000 DETACH DELETE n RETURN count(*) AS c")[0]["c"]:
            pass
        print(f"Da xoa {co} node cu trong '{db}'")
    q("CREATE CONSTRAINT nut_id IF NOT EXISTS FOR (n:Nut) REQUIRE n.id IS UNIQUE")
    for nhan in NHAN:
        rows = [chuan_node(r) for r in nodes if r["nhan"] == nhan]
        them = ":DonVi" if nhan in DON_VI else ""
        for b in lo(rows):
            q(f"UNWIND $rows AS r CREATE (n:Nut:{nhan}{them}) SET n = r", rows=b)
    la = sorted({r["nhan"] for r in nodes} - set(NHAN))
    if la:
        sys.exit(f"nodes.csv co nhan chua biet: {la}")
    for loai in sorted({e["loai"] for e in edges}):
        if not loai.replace("_", "").isalnum():
            sys.exit(f"loai canh khong hop le: {loai}")
        rows = []
        for e in edges:
            if e["loai"] != loai:
                continue
            p = {"cum_goc": e["cum_goc"]} if e["cum_goc"] else {}
            r = refs.get((e["nguon"], e["dich"], e["loai"]))
            if r:
                p.update({"rule_id": r["rule_id"], "cap_dich": r["cap_dich"]})
            rows.append({"a": e["nguon"], "b": e["dich"], "p": p})
        for b in lo(rows):
            q(f"UNWIND $rows AS r MATCH (a:Nut {{id: r.a}}), (b:Nut {{id: r.b}}) CREATE (a)-[e:{loai}]->(b) SET e = r.p",
              rows=b)
    q("CREATE (:PhienBan {tag: $tag, commit: $commit, nap_luc: $t, nguon: 'data/graph/*.csv tai tag'})",
      tag=tag, commit=commit, t=datetime.now(timezone.utc).isoformat(timespec="seconds"))

    # ---- kiem tra khop kg_stats.json cua tag
    loi = []
    n_nhan = {r["nhan"]: r["c"] for r in q("MATCH (n:Nut) RETURN n.nhan AS nhan, count(*) AS c")}
    for k, v in stats["node"]["theo_nhan"].items():
        if n_nhan.get(k, 0) != v:
            loi.append(f"node {k}: Neo4j {n_nhan.get(k, 0)} != kg_stats {v}")
    n_loai = {r["t"]: r["c"] for r in q("MATCH ()-[e]->() RETURN type(e) AS t, count(*) AS c")}
    for k, v in stats["canh"]["theo_loai"].items():
        if n_loai.get(k, 0) != v:
            loi.append(f"canh {k}: Neo4j {n_loai.get(k, 0)} != kg_stats {v}")
    tong_n, tong_e = sum(n_nhan.values()), sum(n_loai.values())
    if tong_n != stats["node"]["tong"] or tong_e != stats["canh"]["tong"]:
        loi.append(f"tong: Neo4j {tong_n} node / {tong_e} canh != kg_stats {stats['node']['tong']} / {stats['canh']['tong']}")
    d.close()
    print(f"Da nap {tag} ({commit[:7]}{', tu thu muc ' + str(thu_muc) if thu_muc else ''}) vao '{db}': "
          f"{tong_n} node, {tong_e} canh")
    print("  node:", dict(sorted(n_nhan.items())))
    print("  canh:", dict(sorted(n_loai.items())))
    if loi:
        print("KHONG KHOP kg_stats.json:\n  " + "\n  ".join(loi))
        sys.exit(1)
    print("Khop kg_stats.json cua tag: DAT")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="kg-v1.0")
    ap.add_argument("--xoa", action="store_true", help="xoa sach database dich truoc khi nap")
    ap.add_argument("--thu-muc", help="doc nodes.csv, edges.csv, refs.csv, kg_stats.json tu thu muc nay (khong dung git)")
    a = ap.parse_args()
    nap(a.tag, a.xoa, a.thu_muc)
