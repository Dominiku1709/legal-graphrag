# -*- coding: utf-8 -*-
"""kiem_trung_bo_moi.py - So cac cau trong bo danh gia de xuat (sheet Bo_danh_gia_de_xuat) voi bo QA cua nhom (DEV + TEST).

KHONG in noi dung cau hoi TEST: chi in ma cau moi, qid khop, diem giong, so can cu trung. Nguoi trong nhom tu mo
2 cau de so khi can.

  python scripts/kiem_trung_bo_moi.py --xlsx data/qa_bo_sung/Phan_loai_cau_hoi_AI_luat_NHAP.xlsx

Diem giong = max(Jaccard tu, Jaccard 3-ky-tu) giua 2 cau hoi (chu thuong, bo dau cau).
Phan loai (quy tac ghi truoc):
  >= 0,60                      trung          (cau da co trong bo QA cua nhom -> khong phai cau moi)
  0,40 - 0,60                  xem_lai        (nguoi so 2 cau va quyet dinh)
  < 0,40 va khong chung gold   moi            (ung vien bo danh gia moi)
  < 0,40 nhung chung gold      moi_cung_can_cu (cau hoi khac nhung hoi cung khoan -> nguoi xem)
Ket qua: data/qa_bo_sung/kiem_trung.csv + tom tat (khong co noi dung TEST).
"""
import argparse
import csv
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]


def chuan(s):
    s = unicodedata.normalize("NFC", s.lower())
    return re.sub(r"[^\w\s]", " ", s)


def jac(a, b):
    return len(a & b) / max(1, len(a | b))


def giong(x, y):
    x, y = chuan(x), chuan(y)
    w = jac(set(x.split()), set(y.split()))
    g = lambda s: {s[i:i + 3] for i in range(len(s) - 2)}
    return max(w, jac(g(x), g(y)))


def doc_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()] if p.exists() else []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--xlsx", required=True)
    ap.add_argument("--out", default=str(ROOT / "data" / "qa_bo_sung" / "kiem_trung.csv"))
    a = ap.parse_args()
    ws = load_workbook(a.xlsx, read_only=True)["Bo_danh_gia_de_xuat"]
    rows = list(ws.iter_rows(values_only=True))
    h = rows[0]
    moi = [dict(zip(h, r)) for r in rows[1:] if r[0]]
    qa = [("DEV", q) for q in doc_jsonl(ROOT / "data/qa/qa_dev.jsonl")] + \
         [("TEST", q) for q in doc_jsonl(ROOT / "data/qa/qa_test.jsonl")]
    n_test = sum(t == "TEST" for t, _ in qa)
    if n_test == 0:
        print("CANH BAO: khong thay data/qa/qa_test.jsonl -> chi so voi DEV, KET QUA CHUA DUNG DUOC")
    ra = []
    for r in moi:
        gold = {g.strip() for g in (r.get("can_cu_chinh_goi_y") or "").split(";") if g.strip()}
        best = max(qa, key=lambda tq: giong(r["cau_hoi"], tq[1]["question"]))
        d = giong(r["cau_hoi"], best[1]["question"])
        chung = sorted(gold & set(best[1].get("gold", [])))
        cung_can_cu = [tq[1]["qid"] for tq in qa if gold & set(tq[1].get("gold", []))]
        if d >= 0.60:
            kl = "trung"
        elif d >= 0.40:
            kl = "xem_lai"
        elif cung_can_cu:
            kl = "moi_cung_can_cu"
        else:
            kl = "moi"
        ra.append({"ma_moi": r["ma_moi"], "nguon": r["nguon"], "so_cau_goc": r["so_cau_goc"], "tap_khop": best[0],
                   "qid_khop": best[1]["qid"], "diem_giong": round(d, 2), "gold_chung_voi_cau_khop": "; ".join(chung),
                   "qid_cung_can_cu": "; ".join(cung_can_cu[:10]), "ket_luan": kl})
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(ra[0]))
        w.writeheader()
        w.writerows(ra)
    c = Counter(x["ket_luan"] for x in ra)
    print(f"So {len(ra)} cau voi DEV ({len(qa) - n_test}) + TEST ({n_test}) -> {out}")
    for k in ("trung", "xem_lai", "moi_cung_can_cu", "moi"):
        print(f"  {k:16s} {c.get(k, 0)}")
    print("  trung theo tap:", dict(Counter(x["tap_khop"] for x in ra if x["ket_luan"] == "trung")))


if __name__ == "__main__":
    main()
