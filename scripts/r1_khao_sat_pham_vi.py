# -*- coding: utf-8 -*-
"""
r1_khao_sat_pham_vi.py - Khao sat quy tac pham vi van ban (R1, Phase 2a). CHI DOC du lieu, khong sua src/.

Dau ra:
  reports/R1_d43_before.csv     canh trong refs.csv xuat phat tu L116_2025.D43* (kem pham vi dung theo cau dan)
  reports/R1_scope_matches.csv  MOI cho khop regex SCOPE tren truong lead va text cua toan bo units.jsonl
In ra: cac Dieu co ten chua "sửa đổi" / "bổ sung" / "bãi bỏ"; so cho khop; so cho nghi khop nham.
Chay: python scripts/r1_khao_sat_pham_vi.py
R1_d43_before.csv la BAN LUU truoc khi sua (check_integrity.py hang muc 7 doc file nay): da co thi KHONG ghi de,
tru khi chay voi --ghi-de (chay lai sau khi sua se ghi canh D43 cua refs.csv MOI, mat bang chung 19 canh sai).
"""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORPUS, GRAPH, REPORTS = ROOT / "data" / "corpus", ROOT / "data" / "graph", ROOT / "reports"

# Regex phac thao cua nhiem vu R1 (giu nguyen, khong chinh)
SCOPE = re.compile(r"của\s+((?:Bộ\s+)?[Ll]uật|Nghị định|Thông tư)[^;:]*?số\s+(\d+/\d{4}/[A-ZĐ0-9\-]+)")
TEN_DIEU_SUA_DOI = re.compile(r"sửa đổi|bổ sung|bãi bỏ", re.I)
VAN_BAN = re.compile(r"\b(?:Bộ\s+luật|Luật|Nghị định|Thông tư|Nghị quyết)\b")
SO_HIEU = re.compile(r"số\s+(?:số\s+)?\d+/\d{4}/[A-ZĐ0-9\-]+")
NGU_CANH = 50                                   # ky tu moi ben -> ngu canh ~100 ky tu quanh cho khop


def main():
    units = [json.loads(x) for x in (CORPUS / "units.jsonl").read_text(encoding="utf-8").splitlines()]
    docs = json.loads((CORPUS / "documents.json").read_text(encoding="utf-8"))
    by_id = {u["id"]: u for u in units}
    so_hieu_corpus = {d["number"]: d["doc_id"] for d in docs}
    con = Counter()
    for u in units:                             # so don vi con chau (de biet pham vi ke thua anh huong bao nhieu)
        p = u["parent_id"]
        while p in by_id:
            con[p] += 1
            p = by_id[p]["parent_id"]

    def dieu_cua(u):
        while u and u["level"] != "dieu":
            u = by_id.get(u["parent_id"])
        return u

    REPORTS.mkdir(exist_ok=True)

    # 1. Canh sai tu L116_2025.D43*
    refs = list(csv.DictReader(open(GRAPH / "refs.csv", encoding="utf-8-sig")))
    d43 = [r for r in refs if r["nguon"].startswith("L116_2025.D43")]

    def pham_vi_cau_dan(uid):
        """Cau dan gan nhat (chinh don vi hoac cap cha) co cum 'của <van ban> ... số X' -> (don_vi, X)."""
        u = by_id.get(uid)
        while u:
            m = SCOPE.search(u.get("lead") or "")
            if m:
                return u["id"], m.group(2)
            u = by_id.get(u["parent_id"])
        return "", ""
    if (REPORTS / "R1_d43_before.csv").exists() and "--ghi-de" not in sys.argv:
        print("R1_d43_before.csv da co (ban luu truoc khi sua) - KHONG ghi de; dung --ghi-de neu that su can")
    else:
        with open(REPORTS / "R1_d43_before.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(refs[0].keys()) + ["cau_dan_tai", "pham_vi_dung"])
            w.writeheader()
            for r in d43:
                tai, x = pham_vi_cau_dan(r["nguon"])
                w.writerow({**r, "cau_dan_tai": tai, "pham_vi_dung": x})

    # 2. Dieu co ten chua "sửa đổi" / "bổ sung" / "bãi bỏ"
    dieu_sd = [u for u in units if u["level"] == "dieu" and TEN_DIEU_SUA_DOI.search(u["heading"] or "")]

    # 3. Moi cho khop SCOPE tren lead + text
    rows = []
    for u in units:
        dieu = dieu_cua(u)
        trong_dieu_sd = bool(dieu and TEN_DIEU_SUA_DOI.search(dieu["heading"] or ""))
        for field in ("lead", "text"):
            s = u.get(field) or ""
            for m in SCOPE.finditer(s):
                span = m.group(0)
                nghi = []
                if re.search(r"\bnày\b", span):
                    nghi.append("doan khop chua 'này' (vd 'của Luật này'): so hieu co the cua van ban khac")
                if len(VAN_BAN.findall(span)) > 1:
                    nghi.append("doan khop co hon mot ten van ban: so hieu bat duoc co the cua van ban sau")
                if len(span) > 150:
                    nghi.append(f"doan khop dai {len(span)} ky tu")
                cau_sau = re.split(r"[;:]", s[m.end():])[0]
                if SO_HIEU.search(cau_sau):
                    nghi.append("cung menh de con so hieu khac sau cho khop (vd 'đã được sửa đổi ... theo Luật số ...')")
                ke_thua = ""
                if field == "lead" and con[u["id"]]:
                    ke_thua = (f"{con[u['id']]} don vi con se ke thua" +
                               ("" if trong_dieu_sd else " - NGOAI Dieu sua doi"))
                rows.append({
                    "unit_id": u["id"], "level": u["level"], "field": field, "doan_khop": span,
                    "loai_vb": m.group(1), "so_hieu": m.group(2),
                    "trong_corpus": so_hieu_corpus.get(m.group(2), ""),
                    "dieu_sua_doi": "co" if trong_dieu_sd else "",
                    "ke_thua": ke_thua,
                    "nghi_khop_nham": "co" if nghi else "", "ly_do_nghi": "; ".join(nghi),
                    "ngu_canh": s[max(0, m.start() - NGU_CANH):m.end() + NGU_CANH].replace("\n", " "),
                })
    with open(REPORTS / "R1_scope_matches.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print(f"R1_d43_before.csv: {len(d43)} canh tu L116_2025.D43* "
          f"(dich thuoc L116_2025: {sum(r['dich'].startswith('L116_2025.') for r in d43)})")
    print(f"Dieu co ten chua sua doi/bo sung/bai bo: {len(dieu_sd)}")
    for u in dieu_sd:
        print(f"   {u['id']}: {u['heading']}")
    print(f"R1_scope_matches.csv: {len(rows)} cho khop "
          f"(lead {sum(r['field'] == 'lead' for r in rows)}, text {sum(r['field'] == 'text' for r in rows)}; "
          f"trong Dieu sua doi {sum(bool(r['dieu_sua_doi']) for r in rows)}; "
          f"so hieu trong corpus {sum(bool(r['trong_corpus']) for r in rows)}; "
          f"nghi khop nham {sum(bool(r['nghi_khop_nham']) for r in rows)})")
    print("Ly do nghi:", dict(Counter(x for r in rows for x in r["ly_do_nghi"].split("; ") if x)))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
