# -*- coding: utf-8 -*-
"""
r1_khong_ton_tai.py - Xuat cac dong 'khong ton tai trong corpus' con lai sau R1 de DOC TAY (R1, Phase 2b).
Dau ra: reports/R1_khong_ton_tai_con_lai.csv = cac cot cua unresolved.csv + van_ban_nguon (text don vi nguon)
        + goi_y (phan loai TU DONG, chi de tham khao) + ly_do_doc_tay (DE TRONG - nguoi doc dien).
So sanh voi R1_d43_before.csv: in so canh trong do con nam trong refs.csv (phai la 0).
Chay: python scripts/r1_khong_ton_tai.py
File dau ra nay da duoc DOC TAY (cot ly_do_doc_tay, trang_thai_duyet, ...): da co thi KHONG ghi de, tru khi chay
voi --ghi-de (se mat ket qua doc tay).
"""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORPUS, GRAPH, REPORTS = ROOT / "data" / "corpus", ROOT / "data" / "graph", ROOT / "reports"
NHAN_CHEO = re.compile(r"điểm\s+[a-zđ](?:\s*,\s*[a-zđ])*(?:\s+và\s+[a-zđ])?\s+khoản\s+\d+\s*(?:,|và)\s*khoản\s+\d+")


def goi_y(r, u, by_id):
    """Phan loai tu dong (de nguoi doc kiem lai, KHONG thay cho doc tay)."""
    cum, text = r["cum_goc"], u["text"]
    if NHAN_CHEO.search(cum):
        return ("bo trich nhan cheo: 'điểm ... khoản A và khoản B' bi hieu la diem cua CA khoan B; "
                f"cap tren {r['dich'].rsplit('.', 1)[0]} {'co' if r['dich'].rsplit('.', 1)[0] in by_id else 'KHONG co'} trong corpus")
    cha = by_id.get(u["parent_id"]) or {}
    if re.search(r"của (Luật|Nghị định) [A-ZĐ][^,:;]*", cha.get("lead") or "") and \
            not re.search(r"\bsố\s+\d", cha["lead"]):
        return f"cau dan cap cha goi van ban BANG TEN, khong co so hieu: '{cha['lead'][:80]}'"
    sau = text[text.find(cum) + len(cum):]
    if re.search(r"(Luật|Nghị định) [A-ZĐ]", sau) and re.search(r";", text):
        return "ten van ban dung o cuoi danh sach (sau dau ';' hoac 'và biện pháp'), khong lan nguoc toi cum nay"
    return ""


def main():
    units = {json.loads(x)["id"]: json.loads(x) for x in open(CORPUS / "units.jsonl", encoding="utf-8")}
    unres = list(csv.DictReader(open(GRAPH / "unresolved.csv", encoding="utf-8-sig")))
    con = [r for r in unres if r["ly_do"] == "khong ton tai trong corpus"]
    REPORTS.mkdir(exist_ok=True)
    if (REPORTS / "R1_khong_ton_tai_con_lai.csv").exists() and "--ghi-de" not in sys.argv:
        print("R1_khong_ton_tai_con_lai.csv da co ket qua doc tay - KHONG ghi de; dung --ghi-de neu that su can")
    else:
        with open(REPORTS / "R1_khong_ton_tai_con_lai.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(unres[0].keys()) + ["van_ban_nguon", "goi_y", "ly_do_doc_tay"])
            w.writeheader()
            for r in con:
                u = units[r["nguon"]]
                w.writerow({**r, "van_ban_nguon": u["text"], "goi_y": goi_y(r, u, units), "ly_do_doc_tay": ""})
    refs = {(r["nguon"], r["dich"], r["loai"]) for r in csv.DictReader(open(GRAPH / "refs.csv", encoding="utf-8-sig"))}
    d43 = list(csv.DictReader(open(REPORTS / "R1_d43_before.csv", encoding="utf-8-sig")))
    con_d43 = [r for r in d43 if (r["nguon"], r["dich"], r["loai"]) in refs]
    print(f"R1_d43_before.csv: {len(d43)} canh; con trong refs.csv: {len(con_d43)}")
    print(f"R1_khong_ton_tai_con_lai.csv: {len(con)} dong 'khong ton tai trong corpus'")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
