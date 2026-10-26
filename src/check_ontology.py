# -*- coding: utf-8 -*-
"""
check_ontology.py - Kiem tra do thi (nodes.csv, edges.csv) co tuan thu ontology.yaml khong (Chuong 9).
Chay: python src/check_ontology.py
"""
import csv
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
ONTO = yaml.safe_load(open(ROOT / "ontology" / "ontology.yaml", encoding="utf-8"))
GRAPH = ROOT / "data" / "graph"


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--graph", default=str(GRAPH), help="thu muc chua nodes.csv, edges.csv")
    g = Path(ap.parse_args().graph)
    nodes = {r["id"]: r for r in csv.DictReader(open(g / "nodes.csv", encoding="utf-8-sig"))}
    edges = list(csv.DictReader(open(g / "edges.csv", encoding="utf-8-sig")))
    errs = []
    for nid, r in nodes.items():
        spec = ONTO["nodes"].get(r["nhan"])
        if spec is None:
            errs.append(f"nhan la '{r['nhan']}' o nut {nid}")
            continue
        for f in spec.get("bat_buoc", []):
            if not r.get(f):
                errs.append(f"{nid} ({r['nhan']}): thieu thuoc tinh {f}")
    bad = Counter()
    for e in edges:
        spec = ONTO["edges"].get(e["loai"])
        if spec is None:
            errs.append(f"loai canh la '{e['loai']}'")
            continue
        a, b = nodes.get(e["nguon"]), nodes.get(e["dich"])
        if a is None or b is None:
            errs.append(f"canh {e['loai']} tro toi nut khong ton tai: {e['nguon']} -> {e['dich']}")
            continue
        if a["nhan"] not in spec["tu"] or b["nhan"] not in spec["den"]:
            bad[(e["loai"], a["nhan"], b["nhan"])] += 1
        if "cum_goc" in spec.get("thuoc_tinh", []) and not e.get("cum_goc"):
            errs.append(f"canh {e['loai']} {e['nguon']} -> {e['dich']} thieu cum_goc")
    for (t, x, y), n in bad.items():
        errs.append(f"{n} canh {t} sai mien/mien gia tri: {x} -> {y}")
    print(f"Nut: {len(nodes)} | Canh: {len(edges)} | Vi pham: {len(errs)}")
    for m in errs[:30]:
        print("  [LOI]", m)
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
