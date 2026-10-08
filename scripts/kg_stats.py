# -*- coding: utf-8 -*-
"""
kg_stats.py - Thong ke do thi tri thuc ban cuoi -> data/graph/kg_stats.json (R1, kg-v1.0).
Ghi commit hash cua HEAD; neu working tree con thay doi chua commit thi "dirty": true (khi do so lieu CHUA gan duoc
voi commit - commit code truoc roi chay lai).
Chay: python scripts/kg_stats.py
"""
import csv
import json
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GRAPH = ROOT / "data" / "graph"
OUT = GRAPH / "kg_stats.json"
NHAN = ["VanBan", "Chuong", "Muc", "Dieu", "Khoan", "Diem", "KhaiNiem", "CoQuan"]
KHONG_THUOC_VB = "(khong thuoc van ban)"


def doc_csv(name):
    return list(csv.DictReader(open(GRAPH / name, encoding="utf-8-sig")))


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout.strip()


def van_ban(x):
    return x.split(".")[0]


def ty_le(a, b):
    return {"so": a, "tren": b, "ty_le": round(a / b, 4) if b else None}


def buoc_ngan_nhat(adj, kmax=3):
    """So cap (u, v), u != v, co duong ngan nhat dung k buoc (k = 1..kmax) theo do thi adj (BFS tu moi dinh)."""
    dem = Counter()
    for s in adj:
        thay, bien = {s}, {s}
        for k in range(1, kmax + 1):
            bien = {v for u in bien for v in adj.get(u, ()) if v not in thay}
            thay |= bien
            dem[k] += len(bien)
    return {str(k): dem[k] for k in range(1, kmax + 1)}


def main():
    nodes, edges = doc_csv("nodes.csv"), doc_csv("edges.csv")
    refs, unres = doc_csv("refs.csv"), doc_csv("unresolved.csv")
    nhan = {n["id"]: n["nhan"] for n in nodes}

    # Node theo nhan x van ban
    node_vb = defaultdict(Counter)
    for n in nodes:
        vb = n["id"] if n["nhan"] == "VanBan" else (n["doc_id"] or KHONG_THUOC_VB)
        node_vb[n["nhan"]][vb] += 1
    node = {"tong": len(nodes), "theo_nhan": {k: sum(node_vb[k].values()) for k in NHAN},
            "theo_nhan_va_van_ban": {k: dict(sorted(node_vb[k].items())) for k in NHAN}}
    la = sorted(set(nhan.values()) - set(NHAN))
    if la:
        node["nhan_khac"] = la

    # Canh theo loai; THAM_CHIEU cung / lien van ban
    tc = [e for e in edges if e["loai"] == "THAM_CHIEU"]
    cung = sum(van_ban(e["nguon"]) == van_ban(e["dich"]) for e in tc)
    canh = {"tong": len(edges), "theo_loai": dict(sorted(Counter(e["loai"] for e in edges).items())),
            "THAM_CHIEU": {"cung_van_ban": cung, "lien_van_ban": len(tc) - cung}}

    # Cap dich (refs.csv) va ty le dich co cap con
    co_con = {e["dich"] for e in edges if e["loai"] == "THUOC"}
    tc_refs = [r for r in refs if r["loai"] == "THAM_CHIEU"]
    cap_dich = {"theo_loai_canh": {loai: dict(sorted(Counter(r["cap_dich"] for r in refs if r["loai"] == loai).items()))
                                   for loai in sorted({r["loai"] for r in refs})},
                "THAM_CHIEU_dich_co_cap_con": ty_le(sum(r["dich"] in co_con for r in tc_refs), len(tc_refs))}

    # Unresolved
    unresolved = {"tong": len(unres), "theo_ly_do": dict(sorted(Counter(r["ly_do"] for r in unres).items())),
                  "theo_van_ban_nguon": {vb: dict(sorted(c.items())) for vb, c in sorted(
                      ((vb, Counter(r["ly_do"] for r in unres if van_ban(r["nguon"]) == vb))
                       for vb in {van_ban(r["nguon"]) for r in unres}))}}

    # Do phu: Khoan / Diem co >= 1 canh THAM_CHIEU ra
    co_ra = {e["nguon"] for e in tc}
    do_phu = {}
    for lv in ("Khoan", "Diem"):
        ids = [n["id"] for n in nodes if n["nhan"] == lv]
        do_phu[lv] = ty_le(sum(i in co_ra for i in ids), len(ids))
    kd = [n["id"] for n in nodes if n["nhan"] in ("Khoan", "Diem")]
    do_phu["Khoan_va_Diem"] = ty_le(sum(i in co_ra for i in kd), len(kd))

    # Bac vao: top 10 don vi duoc tham chieu nhieu nhat
    vao = Counter(e["dich"] for e in tc)
    top = [{"id": i, "nhan": nhan.get(i), "so_canh_THAM_CHIEU_vao": n}
           for i, n in sorted(vao.items(), key=lambda x: (-x[1], x[0]))[:10]]

    # Chuoi: so cap noi qua dung 1, 2, 3 buoc THAM_CHIEU
    co_huong, vo_huong = defaultdict(set), defaultdict(set)
    for e in tc:
        if e["nguon"] != e["dich"]:
            co_huong[e["nguon"]].add(e["dich"])
            vo_huong[e["nguon"]].add(e["dich"])
            vo_huong[e["dich"]].add(e["nguon"])
    chuoi = {"co_huong": buoc_ngan_nhat(co_huong),
             "vo_huong": {k: v // 2 for k, v in buoc_ngan_nhat(vo_huong).items()}}

    trang_thai = git("status", "--porcelain")
    out = {
        "phien_ban": "kg-v1.0",
        "commit": git("rev-parse", "HEAD"),
        "dirty": bool(trang_thai),
        "so_file_chua_commit": len(trang_thai.splitlines()) if trang_thai else 0,
        "thoi_diem_tao": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        "node": node, "canh": canh, "cap_dich": cap_dich, "unresolved": unresolved,
        "do_phu": do_phu, "top10_duoc_tham_chieu": top, "chuoi_THAM_CHIEU": chuoi,
        "dinh_nghia": {
            "THAM_CHIEU": "chi canh loai THAM_CHIEU trong edges.csv (khong gom QUY_DINH_CHI_TIET, THAM_CHIEU_VB, UY_QUYEN)",
            "cung_lien_van_ban": "so sanh tien to doc_id cua nguon va dich",
            "node_theo_van_ban": "VanBan tinh theo chinh id; Chuong..Diem theo cot doc_id; KhaiNiem, CoQuan dung chung "
                                 f"cho ca corpus nen xep vao '{KHONG_THUOC_VB}'",
            "dich_co_cap_con": "dong THAM_CHIEU trong refs.csv co dich la cha (dich cua canh THUOC) cua it nhat mot don vi",
            "do_phu": "ty le node Khoan / Diem co it nhat 1 canh THAM_CHIEU ra",
            "top10": "xep theo so canh THAM_CHIEU vao, hoa thi xep theo id",
            "chuoi_co_huong": "so cap co thu tu (u, v), u != v, duong NGAN NHAT theo chieu canh THAM_CHIEU dai dung k",
            "chuoi_vo_huong": "so cap khong thu tu {u, v}, duong NGAN NHAT khi bo chieu canh THAM_CHIEU dai dung k",
        },
    }
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Da ghi {OUT.relative_to(ROOT)} (commit {out['commit'][:7]}, dirty={out['dirty']})")
    print(f"Node {node['tong']} | Canh {canh['tong']} | THAM_CHIEU cung/lien VB {cung}/{len(tc) - cung} | "
          f"dich co cap con {cap_dich['THAM_CHIEU_dich_co_cap_con']['so']}/{len(tc_refs)} | unresolved {len(unres)}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
