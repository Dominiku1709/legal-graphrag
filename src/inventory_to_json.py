# -*- coding: utf-8 -*-
"""
inventory_to_json.py - Chuyen inventory.xlsx (sheet Kiem_ke, Chuong 5) thanh data/corpus/documents.json
va kiem tra tinh nhat quan. Chay: python src/inventory_to_json.py

documents.json la MOT file cho moi van ban cua corpus (kem units.jsonl la MOT file cho moi don vi) - theo yeu cau GVHD.
Ngoai cac truong cua bang kiem ke, script gan them (neu co du lieu):
  kiem_tra_pdf  : ket qua check_pdf.py tren PDF ban goc (docs/check_pdf.json): so trang, co_lop_chu, ngay kiem
  doi_chieu_pdf : ket qua Chuong 6 (docs/ch06/tong_hop.json): so cho lech theo ket luan, so loi ban text da sua, bien ban
Van ban lop lich_su chi co metadata (khong co file goc, khong co don vi) - dung cho THAY_THE va loc hieu luc (RQ4).
"""
import json
import re
import sys
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
INV = ROOT / "inventory.xlsx"
CHECK_PDF = ROOT / "docs" / "check_pdf.json"
CH06 = ROOT / "docs" / "ch06" / "tong_hop.json"
NGUON_PDF = ROOT / "docs" / "nguon_pdf.json"
OUT = ROOT / "data" / "corpus" / "documents.json"
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def lst(v):
    return [x.strip() for x in str(v or "").split(";") if x.strip()]


def val(v):
    return None if v is None or str(v).strip() == "" else str(v).strip()


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--inventory", default=str(INV))
    ap.add_argument("--out", default=str(OUT), help="mac dinh ghi de data/corpus/documents.json")
    a = ap.parse_args()
    out = Path(a.out)
    ws = load_workbook(a.inventory, data_only=True)["Kiem_ke"]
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
            "downloaded_by": val(d.get("nguoi_tai")), "downloaded_at": val(d.get("ngay_tai")),
            "preamble_bases": [], "closing": [], "can_cu": [],     # parse_legal.py dien cho van ban co toan van
        }
        if doc["layer"] == "lich_su" and doc["status"] != "het_hieu_luc":
            warns.append(f"{doc['doc_id']}: lop lich_su nhung trang_thai = {doc['status']}")
        for k in ("issued", "effective_from", "effective_to"):
            if doc[k] and not DATE.match(doc[k]):
                errors.append(f"{doc['doc_id']}: {k}='{doc[k]}' khong dung dang YYYY-MM-DD")
        for k in ("title", "short_title", "number", "status"):
            if not doc[k]:
                (errors if doc["layer"] == "chinh" else warns).append(f"{doc['doc_id']}: thieu {k}")
        docs.append(doc)
    kq_pdf = json.loads(CHECK_PDF.read_text(encoding="utf-8")) if CHECK_PDF.exists() else {}
    ch06 = {x["doc_id"]: x for x in json.loads(CH06.read_text(encoding="utf-8"))} if CH06.exists() else {}
    nguon = json.loads(NGUON_PDF.read_text(encoding="utf-8")) if NGUON_PDF.exists() else {}
    for doc in docs:
        k, c = kq_pdf.get(doc["doc_id"]), ch06.get(doc["doc_id"])
        doc["kiem_tra_pdf"] = ({"file": f"data/raw/{k['file']}", "so_trang": k["so_trang"], "co_lop_chu": k["co_lop_chu"],
                                "trang_co_chu": len(k["trang_co_chu"]), "ngay_kiem": k["ngay_kiem"],
                                "nguon_pdf": nguon.get(doc["doc_id"], {}).get("mo_ta")} if k else None)
        if k and doc["has_text_layer"] != k["co_lop_chu"]:
            warns.append(f"{doc['doc_id']}: co_lop_chu = {doc['has_text_layer']} nhung check_pdf.py ra {k['co_lop_chu']}")
        doc["doi_chieu_pdf"] = ({"trang_thai": "da_doi_chieu" if not c["dem"].get("can_soat") else "dang_soat",
                                 "so_cho_lech": c["so_lech"], "ket_luan": {x: n for x, n in c["dem"].items() if n},
                                 "loi_ban_text_da_sua": c["dem"].get("text_sai", 0), "cer_ocr": round(c["cer"], 4),
                                 "bien_ban": f"docs/ch06/doi_chieu_{doc['doc_id']}.md",
                                 "nguoi_kiem_tra_lai": None} if c else None)
        if doc["layer"] != "lich_su" and doc["has_text_layer"] == "khong" and not c:
            warns.append(f"{doc['doc_id']}: PDF khong co lop chu nhung chua doi chieu (Chuong 6)")
    ids = {d["doc_id"] for d in docs}
    by = {d["doc_id"]: d for d in docs}
    for d in docs:   # quan he hai chieu
        for a, b in (("replaces", "replaced_by"), ("guides", "guided_by")):
            for t in d[a]:
                if t not in ids:
                    warns.append(f"{d['doc_id']}.{a} -> {t}: chua co trong bang")
                elif d["doc_id"] not in by[t][b]:
                    errors.append(f"{d['doc_id']}.{a} co {t} nhung {t}.{b} thieu {d['doc_id']}")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(docs, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")
    print(f"Da ghi {len(docs)} van ban -> {out}")
    for w in warns:
        print("[CANH BAO]", w)
    for e in errors:
        print("[LOI]", e)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
