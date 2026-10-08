# -*- coding: utf-8 -*-
"""
check_integrity.py - Kiem tra toan ven do thi tri thuc (R1). Chi doc file, chay bao nhieu lan cung duoc.
In DAT / KHONG DAT cho tung hang muc; thoat ma 1 neu co hang muc KHONG DAT.
  1. Moi dich (va nguon) trong edges.csv ton tai trong nodes.csv; dong NGOAI: chi nam o unresolved.csv
  2. Khong canh nao cham 4 van ban lich su, khong con loai THAY_THE (va khong con node lich su)
  3. Khong muc nao trong documents.json con replaces / replaced_by
  4. refs.csv la tap con cua edges.csv (theo nguon, dich, loai)
  5. So canh THUOC = so don vi trong units.jsonl; moi don vi dung mot canh THUOC, tro toi cha (hoac van ban)
  6. Khong co dong trung (nguon, dich, loai) trong edges.csv va refs.csv
  7. Khong canh nao trong reports/R1_d43_before.csv con trong refs.csv
  8. rule_id khong rong o refs.csv va unresolved.csv
Chay: python scripts/check_integrity.py
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORPUS, GRAPH = ROOT / "data" / "corpus", ROOT / "data" / "graph"
LICH_SU = {"L24_2018", "L86_2015", "ND13_2023", "ND142_2016"}


def doc_csv(path):
    return list(csv.DictReader(open(path, encoding="utf-8-sig")))


def key(r):
    return r["nguon"], r["dich"], r["loai"]


def vi_du(xs, n=3):
    xs = list(xs)
    return f"{len(xs)} loi, vd: {xs[:n]}" if xs else ""


def main():
    nodes, edges = doc_csv(GRAPH / "nodes.csv"), doc_csv(GRAPH / "edges.csv")
    refs, unres = doc_csv(GRAPH / "refs.csv"), doc_csv(GRAPH / "unresolved.csv")
    docs = json.loads((CORPUS / "documents.json").read_text(encoding="utf-8"))
    units = [json.loads(x) for x in (CORPUS / "units.jsonl").read_text(encoding="utf-8").splitlines()]
    node_ids = {n["id"] for n in nodes}
    kq = []

    thieu = [(e["nguon"], e["dich"]) for e in edges if e["dich"] not in node_ids or e["nguon"] not in node_ids]
    ngoai = [key(r) for r in edges + refs if r["dich"].startswith("NGOAI:")]
    kq.append(("1. Moi dich/nguon trong edges.csv co trong nodes.csv; NGOAI: chi o unresolved.csv",
               not thieu and not ngoai,
               f"{len(edges)} canh, {len(node_ids)} node" if not thieu and not ngoai else
               "; ".join(x for x in (vi_du(thieu), "NGOAI ngoai unresolved: " + vi_du(ngoai) if ngoai else "") if x)))

    def cham(x):
        return x.split(".")[0] in LICH_SU
    lich_su = [key(e) for e in edges if cham(e["nguon"]) or cham(e["dich"])]
    thay_the = [key(e) for e in edges if e["loai"] == "THAY_THE"]
    node_ls = sorted(n["id"] for n in nodes if n["id"] in LICH_SU)
    kq.append(("2. Khong canh/node nao cua 4 van ban lich su; khong con THAY_THE",
               not lich_su and not thay_the and not node_ls,
               "0 canh, 0 node, 0 THAY_THE" if not lich_su and not thay_the and not node_ls else
               f"canh: {vi_du(lich_su)}; THAY_THE: {len(thay_the)}; node: {node_ls}"))

    con = [d["doc_id"] for d in docs if "replaces" in d or "replaced_by" in d]
    kq.append(("3. documents.json khong con replaces / replaced_by", not con,
               f"{len(docs)} van ban" if not con else f"con o: {con}"))

    ek = {key(e) for e in edges}
    ngoai_tap = [key(r) for r in refs if key(r) not in ek]
    kq.append(("4. refs.csv la tap con cua edges.csv (nguon, dich, loai)", not ngoai_tap,
               f"{len(refs)}/{len(refs)} dong co trong edges.csv" if not ngoai_tap else vi_du(ngoai_tap)))

    thuoc = [e for e in edges if e["loai"] == "THUOC"]
    ra = Counter(e["nguon"] for e in thuoc)
    cha = {e["nguon"]: e["dich"] for e in thuoc}
    sai_so = [u["id"] for u in units if ra[u["id"]] != 1]
    sai_cha = [u["id"] for u in units if ra[u["id"]] == 1 and cha[u["id"]] != (u["parent_id"] or u["doc_id"])]
    la = sorted(set(ra) - {u["id"] for u in units})
    ok5 = len(thuoc) == len(units) and not sai_so and not sai_cha and not la
    kq.append(("5. So canh THUOC = so don vi; moi don vi dung 1 THUOC toi cha", ok5,
               f"THUOC {len(thuoc)} = don vi {len(units)}" if ok5 else
               f"THUOC {len(thuoc)}, don vi {len(units)}; khac 1 canh: {vi_du(sai_so)}; sai cha: {vi_du(sai_cha)}; "
               f"nguon la: {la[:3]}"))

    trung = {f: [k for k, n in Counter(key(r) for r in rs).items() if n > 1] for f, rs in
             (("edges.csv", edges), ("refs.csv", refs))}
    kq.append(("6. Khong dong trung (nguon, dich, loai) trong edges.csv, refs.csv", not any(trung.values()),
               "0 dong trung" if not any(trung.values()) else
               "; ".join(f"{f}: {vi_du(v)}" for f, v in trung.items() if v)))

    d43_path = ROOT / "reports" / "R1_d43_before.csv"
    if d43_path.exists():
        d43 = doc_csv(d43_path)
        rk = {key(r) for r in refs}
        con_d43 = [key(r) for r in d43 if key(r) in rk]
        kq.append(("7. Canh sai o L116_2025.D43 (reports/R1_d43_before.csv) khong con trong refs.csv", not con_d43,
                   f"0/{len(d43)} con lai" if not con_d43 else f"{len(con_d43)}/{len(d43)} con lai: {con_d43[:3]}"))
    else:
        kq.append(("7. Canh sai o L116_2025.D43 (reports/R1_d43_before.csv) khong con trong refs.csv", False,
                   "thieu file reports/R1_d43_before.csv"))

    rong = {f: sum(1 for r in rs if not (r.get("rule_id") or "").strip()) for f, rs in
            (("refs.csv", refs), ("unresolved.csv", unres))}
    co_cot = all("rule_id" in rs[0] for rs in (refs, unres) if rs)
    kq.append(("8. rule_id khong rong o refs.csv va unresolved.csv", co_cot and not any(rong.values()),
               f"refs {len(refs)}, unresolved {len(unres)} dong deu co rule_id" if co_cot and not any(rong.values())
               else ("thieu cot rule_id" if not co_cot else f"dong rong: {rong}")))

    for ten, ok, chi_tiet in kq:
        print(f"[{'DAT' if ok else 'KHONG DAT'}] {ten} - {chi_tiet}")
    dat = all(ok for _, ok, _ in kq)
    print(f"\n=> {'DAT' if dat else 'KHONG DAT'} ({sum(ok for _, ok, _ in kq)}/{len(kq)} hang muc)")
    return dat


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(0 if main() else 1)
