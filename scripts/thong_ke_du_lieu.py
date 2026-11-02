# -*- coding: utf-8 -*-
"""thong_ke_du_lieu.py - Chuong 23: so lieu du lieu cho bao cao (chi dem, KHONG in noi dung cau hoi/cau tra loi).

Doc (khong sua) cac file da chot: data/corpus/documents.json, units.jsonl, data/index/F1-D2-s42/meta.json,
data/graph/nodes.csv, edges.csv, data/qa/qa_dev.jsonl, qa_test.jsonl; va data/runs/e2e_*_test.jsonl (truong usage).
Ghi ra docs/ch23/thong_ke_du_lieu.json.
  python scripts/thong_ke_du_lieu.py
"""
import csv
import json
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "ch23" / "thong_ke_du_lieu.json"
HE = ("P", "B1", "B1v", "A1", "A2", "A3", "B0")


def jsonl(p):
    return [json.loads(x) for x in open(p, encoding="utf-8") if x.strip()]


def dem(xs):
    return dict(sorted(Counter(str(x) for x in xs).items()))


def corpus():
    docs = json.load(open(ROOT / "data/corpus/documents.json", encoding="utf-8"))
    units = jsonl(ROOT / "data/corpus/units.jsonl")
    meta = json.load(open(ROOT / "data/index/F1-D2-s42/meta.json", encoding="utf-8"))
    ids = set(meta["ids"])
    return {"so_van_ban": len({d["doc_id"] for d in docs}),
            "van_ban_theo_loai": dem(d.get("type") for d in docs),
            "van_ban_theo_layer": dem(d.get("layer") for d in docs),
            "so_don_vi": len(units),
            "don_vi_theo_level": dem(u["level"] for u in units),
            "so_doan_truy_hoi": len(meta["ids"]),
            "so_doan_truy_hoi_theo_level": dem(u["level"] for u in units if u["id"] in ids),
            "chi_muc": "data/index/F1-D2-s42/meta.json",
            "chi_muc_info_so_doan": meta["info"]["so_doan"]}


def do_thi():
    with open(ROOT / "data/graph/nodes.csv", encoding="utf-8-sig", newline="") as f:
        nodes = list(csv.DictReader(f))
    with open(ROOT / "data/graph/edges.csv", encoding="utf-8-sig", newline="") as f:
        edges = list(csv.DictReader(f))
    return {"so_dinh": len(nodes), "dinh_theo_nhan": dem(n["nhan"] for n in nodes),
            "so_canh": len(edges), "canh_theo_loai": dem(e["loai"] for e in edges)}


def qa(tap):
    q = jsonl(ROOT / f"data/qa/qa_{tap}.jsonl")
    return {"so_cau": len(q), "co_can_cu": sum(bool(x["gold"]) for x in q), "khong_can_cu": sum(not x["gold"] for x in q),
            "theo_type": dem(x.get("type") for x in q), "theo_hops": dem(x.get("hops") for x in q),
            "theo_needs_graph": dem(x.get("needs_graph") for x in q), "theo_difficulty": dem(x.get("difficulty") for x in q)}


def token():
    kq = {}
    for h in HE:
        p = ROOT / f"data/runs/e2e_{h}_test.jsonl"
        if not p.exists():
            continue
        rs = jsonl(p)
        u = [r.get("usage") or {} for r in rs]
        vao, ra = sum(x.get("in_tok", 0) for x in u), sum(x.get("out_tok", 0) for x in u)
        kq[h] = {"so_cau": len(rs), "so_lan_goi_llm": sum(len(x.get("lan_goi", [])) for x in u),
                 "dung_lai_tu_P": sum(bool(r.get("dung_lai_tu_P")) for r in rs),
                 "tong_in_tok": vao, "tong_out_tok": ra,
                 "tb_in_tok_moi_cau": round(vao / len(rs), 1), "tb_out_tok_moi_cau": round(ra / len(rs), 1)}
    return kq


def main():
    kq = {"ngay_tao": datetime.now().strftime("%Y-%m-%d %H:%M"), "corpus": corpus(), "do_thi": do_thi(),
          "qa": {"dev": qa("dev"), "test": qa("test")}, "token_test": token(),
          "ghi_chu_token": "usage cong moi lan goi LLM cua cau; cau dung_lai_tu_P chep nguyen dong P nen usage la cua P"}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(kq, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(kq, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
