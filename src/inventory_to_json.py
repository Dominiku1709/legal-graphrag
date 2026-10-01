# -*- coding: utf-8 -*-
"""
inventory_to_json.py - Chuyen inventory.xlsx (sheet Kiem_ke, Chuong 5) thanh data/corpus/documents.json
va kiem tra tinh nhat quan. Chay: python src/inventory_to_json.py
"""
import json
import re
import sys
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
INV = ROOT / "inventory.xlsx"
OUT = ROOT / "data" / "corpus" / "documents.json"
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def lst(v):
    return [x.strip() for x in str(v or "").split(";") if x.strip()]


def val(v):
    return None if v is None or str(v).strip() == "" else str(v).strip()


def main():
    ws = load_workbook(INV, data_only=True)["Kiem_ke"]
    rows = list(ws.iter_rows(values_only=True))
    head = [str(h) for h in rows[0]]
    docs, errors, warns = [], [], []
    for r in rows[1:]:
        d = dict(zip(head, r))
        if not val(d.get("doc_id")):
            continue
        doc = {
            "doc_id": val(d["doc_id"]), "title": val(d["ten_day_du"]), "short_title": val(d["ten_rut_gon"]),
            "number": val(d["so_hieu"]), "type": val(d["loai"]), "issuer": val(d["co_quan"]),
            "issued": val(d["ngay_ban_hanh"]), "effective_from": val(d["ngay_hieu_luc"]),
            "effective_to": val(d["ngay_het_hieu_luc"]), "status": val(d["trang_thai"]),
            "layer": "chinh" if str(d["lop"] or "").startswith("chinh") else val(d["lop"]),
            "replaces": lst(d["thay_the"]), "replaced_by": lst(d["bi_thay_the_boi"]),
            "guides": lst(d["huong_dan"]), "guided_by": lst(d["duoc_huong_dan_boi"]),
            "source_url": val(d["nguon_chinh_thuc_url"]), "text_source_url": val(d["nguon_ban_text_url"]),
            "source_format": val(d["dinh_dang_goc"]), "has_text_layer": val(d["co_lop_chu"]),
            "sha256": val(d["sha256"]),
            "expected_articles": int(d["expected_articles"]) if val(d["expected_articles"]) else None,
            "notes": val(d["ghi_chu"]) or "",
        }
        for k in ("issued", "effective_from", "effective_to"):
            if doc[k] and not DATE.match(doc[k]):
                errors.append(f"{doc['doc_id']}: {k}='{doc[k]}' khong dung dang YYYY-MM-DD")
        for k in ("title", "short_title", "number", "status"):
            if not doc[k]:
                (errors if doc["layer"] == "chinh" else warns).append(f"{doc['doc_id']}: thieu {k}")
        docs.append(doc)
    ids = {d["doc_id"] for d in docs}
    by = {d["doc_id"]: d for d in docs}
    for d in docs:   # quan he hai chieu
        for a, b in (("replaces", "replaced_by"), ("guides", "guided_by")):
            for t in d[a]:
                if t not in ids:
                    warns.append(f"{d['doc_id']}.{a} -> {t}: chua co trong bang")
                elif d["doc_id"] not in by[t][b]:
                    errors.append(f"{d['doc_id']}.{a} co {t} nhung {t}.{b} thieu {d['doc_id']}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(docs, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Da ghi {len(docs)} van ban -> {OUT}")
    for w in warns:
        print("[CANH BAO]", w)
    for e in errors:
        print("[LOI]", e)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
