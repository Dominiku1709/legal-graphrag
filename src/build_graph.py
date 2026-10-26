# -*- coding: utf-8 -*-
"""
build_graph.py - Dung do thi tri thuc tu corpus (Chuong 10).
Dau vao : data/corpus/documents.json, data/corpus/units.jsonl, data/graph/refs.csv (tu extract_refs.py)
Dau ra  : data/graph/nodes.csv, data/graph/edges.csv (dung de nap Neo4j o Chuong 12)
          va in thong ke + ket qua kiem tra.
Chay: python src/extract_refs.py && python src/build_graph.py
"""
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import networkx as nx

ROOT = Path(__file__).resolve().parents[1]
CORPUS, GRAPH = ROOT / "data" / "corpus", ROOT / "data" / "graph"
LABEL = {"chuong": "Chuong", "muc": "Muc", "dieu": "Dieu", "khoan": "Khoan", "diem": "Diem"}


def slug_cq(name):
    return "CQ:" + name.strip()


def defined_term(text):
    """'Dữ liệu cá nhân nhạy cảm là dữ liệu ...' -> 'Dữ liệu cá nhân nhạy cảm'."""
    m = re.match(r"^(.{3,80}?)\s+là\s+", text)
    if not m or len(m.group(1).split()) > 12:
        return None
    return re.sub(r"\s+được hiểu$", "", m.group(1).strip())   # "X được hiểu là ..." -> "X" (sua 14/10/2026)


def build():
    docs = json.loads((CORPUS / "documents.json").read_text(encoding="utf-8"))
    units = [json.loads(x) for x in (CORPUS / "units.jsonl").read_text(encoding="utf-8").splitlines()]
    refs = list(csv.DictReader(open(GRAPH / "refs.csv", encoding="utf-8-sig")))
    G = nx.MultiDiGraph()
    for d in docs:
        G.add_node(d["doc_id"], nhan="VanBan", ten=d.get("short_title") or d["doc_id"],
                   status=d.get("status"), layer=d.get("layer"), number=d.get("number"),
                   effective_from=d.get("effective_from"), effective_to=d.get("effective_to"))
        if d.get("issuer"):
            G.add_node(slug_cq(d["issuer"]), nhan="CoQuan", ten=d["issuer"])
            G.add_edge(slug_cq(d["issuer"]), d["doc_id"], loai="BAN_HANH")
    for d in docs:
        for t in d.get("guides", []):
            if t in G:
                G.add_edge(d["doc_id"], t, loai="HUONG_DAN")
        for t in d.get("replaces", []):
            if t in G:
                G.add_edge(d["doc_id"], t, loai="THAY_THE")
        for t in d.get("can_cu", []):                 # can cu ban hanh (tu dong 'Căn cứ ...' cua van ban)
            if t in G and t not in d.get("guides", []):
                G.add_edge(d["doc_id"], t, loai="CAN_CU")
    for u in units:
        G.add_node(u["id"], nhan=LABEL[u["level"]], doc_id=u["doc_id"], number=u["number"],
                   ten=u["heading"] or "", text=u["text"], status=u.get("status"), order=u["order"])
    siblings = defaultdict(list)
    for u in units:
        parent = u["parent_id"] or u["doc_id"]
        G.add_edge(u["id"], parent, loai="THUOC")
        siblings[parent].append(u)
    for kids in siblings.values():
        kids.sort(key=lambda x: x["order"])
        for a, b in zip(kids, kids[1:]):
            if a["level"] == b["level"]:
                G.add_edge(a["id"], b["id"], loai="KE_TIEP")
    # Khai niem tu Dieu "Giai thich tu ngu"
    for u in units:
        if u["level"] == "khoan":
            head = G.nodes.get(u["parent_id"], {}).get("ten", "")
            if "Giải thích từ ngữ" in head:
                term = defined_term(u["text"])
                if term:
                    kid = "KN:" + term.lower()
                    G.add_node(kid, nhan="KhaiNiem", ten=term)
                    G.add_edge(u["id"], kid, loai="DINH_NGHIA")
    # Canh tu NER (Chuong 11): DE_CAP -> KhaiNiem, AP_DUNG_CHO -> ChuThe
    ner_path = ROOT / "data" / "ner" / "entities.jsonl"
    if not ner_path.exists():
        ner_path = ROOT / "data" / "ner" / "silver.jsonl"
    if ner_path.exists():
        for line in open(ner_path, encoding="utf-8"):
            d = json.loads(line)
            if d["id"] not in G:
                continue
            for e in d["entities"]:
                if e["label"] == "KHAI_NIEM":
                    kid = "KN:" + e["canon"].lower()
                    if kid not in G:
                        G.add_node(kid, nhan="KhaiNiem", ten=e["canon"])
                    if not G.has_edge(d["id"], kid):          # 1 canh moi cap, bo qua neu da co DINH_NGHIA
                        G.add_edge(d["id"], kid, loai="DE_CAP", cum_goc=e["text"])
                elif e["label"] == "CHU_THE":
                    cid = "CT:" + e["canon"].lower()
                    if cid not in G:
                        G.add_node(cid, nhan="ChuThe", ten=e["canon"])
                    if not G.has_edge(d["id"], cid):
                        G.add_edge(d["id"], cid, loai="AP_DUNG_CHO", cum_goc=e["text"])
    for r in refs:
        if r["loai"] == "UY_QUYEN":
            G.add_node(r["dich"], nhan="CoQuan", ten=r["dich"][3:])
        G.add_edge(r["nguon"], r["dich"], loai=r["loai"], cum_goc=r["cum_goc"])
    return G


def check(G):
    """Kiem tra rang buoc co ban cua do thi (Chuong 9, muc 9.6)."""
    errs = []
    for n, a in G.nodes(data=True):
        if "nhan" not in a:
            errs.append(f"nut khong co nhan (canh tro toi nut chua dung): {n}")
        elif a["nhan"] in LABEL.values():
            outs = [v for _, v, e in G.out_edges(n, data=True) if e["loai"] == "THUOC"]
            if len(outs) != 1:
                errs.append(f"{n}: co {len(outs)} canh THUOC (phai la 1)")
    T = nx.DiGraph([(u, v) for u, v, e in G.edges(data=True) if e["loai"] == "THUOC"])
    if not nx.is_directed_acyclic_graph(T):
        errs.append("THUOC co chu trinh")
    for u, v, e in G.edges(data=True):
        if e["loai"] == "THAM_CHIEU" and u == v:
            errs.append(f"THAM_CHIEU tu tro: {u}")
    return errs


def export(G):
    GRAPH.mkdir(parents=True, exist_ok=True)
    with open(GRAPH / "nodes.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "nhan", "ten", "doc_id", "number", "status", "layer", "order", "text"])
        for n, a in G.nodes(data=True):
            w.writerow([n, a.get("nhan"), a.get("ten", ""), a.get("doc_id", ""), a.get("number", ""),
                        a.get("status", ""), a.get("layer", ""), a.get("order", ""), a.get("text", "")])
    with open(GRAPH / "edges.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["nguon", "dich", "loai", "cum_goc"])
        for u, v, e in G.edges(data=True):
            w.writerow([u, v, e["loai"], e.get("cum_goc", "")])


if __name__ == "__main__":
    G = build()
    export(G)
    print("Nut:", dict(Counter(a.get("nhan") for _, a in G.nodes(data=True))))
    print("Canh:", dict(Counter(e["loai"] for _, _, e in G.edges(data=True))))
    errs = check(G)
    print("Loi kiem tra:", len(errs))
    for e in errs[:20]:
        print("  ", e)
