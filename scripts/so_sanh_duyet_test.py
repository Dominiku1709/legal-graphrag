# -*- coding: utf-8 -*-
"""so_sanh_duyet_test.py - Sau khi nguoi duyet tap TEST (phieu_duyet_test.xlsx): kiem tra phieu, so voi ban goc 12/10,
xuat ban test da duyet. KHONG in noi dung cau hoi/dap an - chi ma cau va so luong.

  python src/validate_qa.py data/qa/phieu_duyet_test.xlsx --out data/qa/qa_test_duyet_tho.jsonl --cho_phep_llm "<ly do>"
  python scripts/so_sanh_duyet_test.py
-> data/qa/qa_test_duyet.jsonl (bo cau 'loai'; cau hoi lay NGUYEN VAN tu ban goc) + docs/ch21/duyet_test_tom_tat.json
   (chi ma cau, so luong - commit duoc). Ma thoat 1 neu phieu chua dat.
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from text_norm import normalize_text  # noqa: E402

TRUONG = ("gold", "support", "type", "hops", "needs_graph", "answer", "as_of", "difficulty")


def doc(p):
    return [json.loads(x) for x in open(p, encoding="utf-8") if x.strip()]


def chuan(q, k):
    v = q.get(k)
    if k in ("gold", "support"):
        return sorted(v or [])
    if k == "answer":
        return normalize_text(v or "")
    if k == "as_of":
        return str(v or "")[:10]
    if k == "hops":
        return int(v or 0)
    return v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--goc", default=str(ROOT / "data/qa/qa_test.jsonl"))
    ap.add_argument("--phieu", default=str(ROOT / "data/qa/phieu_duyet_test.xlsx"))
    ap.add_argument("--duyet", default=str(ROOT / "data/qa/qa_test_duyet_tho.jsonl"))
    ap.add_argument("--out", default=str(ROOT / "data/qa/qa_test_duyet.jsonl"))
    ap.add_argument("--bao", default=str(ROOT / "docs/ch21/duyet_test_tom_tat.json"))
    a = ap.parse_args()
    goc = {q["qid"]: q for q in doc(a.goc)}
    moi = {q["qid"]: q for q in doc(a.duyet)}
    ws = load_workbook(a.phieu, read_only=True, data_only=True)["QA"]
    rows = list(ws.iter_rows(values_only=True))
    h = list(rows[0])
    phieu = {r[h.index("qid")]: dict(zip(h, r)) for r in rows[1:] if r[h.index("qid")]}

    loi = []
    if set(goc) != set(moi) or set(goc) != set(phieu):
        loi.append(f"tap qid khac nhau: goc {len(goc)}, phieu {len(phieu)}, xuat {len(moi)}; "
                   f"thieu {sorted(set(goc) - set(moi))[:10]}, thua {sorted(set(moi) - set(goc))[:10]}")
    kq = {"giu": [], "sua": {}, "loai": [], "da_duyet_truoc": []}
    nguoi = Counter()
    for qid in sorted(goc):
        g, m, p = goc[qid], moi.get(qid), phieu.get(qid) or {}
        if m is None:
            continue
        kl = (p.get("ket_luan_duyet") or "").strip()
        if (m.get("question") or "").strip() != (g["question"] or "").strip():
            loi.append(f"{qid}: cau hoi bi sua (khong duoc sua cau hoi - dung 'loai')")
        doi = [k for k in TRUONG if chuan(m, k) != chuan(g, k)]
        st = m.get("status")
        if st == "loai" or kl == "loai":
            if not (st == "loai" and kl == "loai"):
                loi.append(f"{qid}: ket_luan_duyet '{kl}' va trang_thai '{st}' khong khop (loai)")
            if not (p.get("ly_do_duyet") or "").strip():
                loi.append(f"{qid}: loai nhung khong ghi ly_do_duyet")
            kq["loai"].append(qid)
            continue
        if st != "da_duyet" or not m.get("reviewer"):
            loi.append(f"{qid}: chua duyet (trang_thai '{st}', nguoi_duyet '{m.get('reviewer') or ''}')")
            continue
        if m.get("reviewer") == m.get("author"):
            loi.append(f"{qid}: nguoi duyet trung nguoi soan")
        nguoi[m["reviewer"]] += 1
        if kl == "da_duyet_truoc":
            if doi:
                loi.append(f"{qid}: cau da duyet truoc nhung bi doi {doi}")
            kq["da_duyet_truoc"].append(qid)
        elif kl == "giu":
            if doi:
                loi.append(f"{qid}: ghi 'giu' nhung da doi {doi} -> ghi 'sua' va ly do")
            kq["giu"].append(qid)
        elif kl == "sua":
            if not doi:
                loi.append(f"{qid}: ghi 'sua' nhung khong doi truong nao")
            if not (p.get("ly_do_duyet") or "").strip():
                loi.append(f"{qid}: sua nhung khong ghi ly_do_duyet")
            kq["sua"][qid] = doi
        else:
            loi.append(f"{qid}: ket_luan_duyet trong/khong hop le '{kl}'")

    tom = {"so_cau_goc": len(goc), "giu": len(kq["giu"]), "sua": len(kq["sua"]), "loai": len(kq["loai"]),
           "da_duyet_truoc": len(kq["da_duyet_truoc"]), "nguoi_duyet": dict(nguoi),
           "sua_theo_truong": dict(Counter(k for v in kq["sua"].values() for k in v)),
           "sua_can_cu_chinh": sorted(q for q, v in kq["sua"].items() if "gold" in v),
           "ma_sua": kq["sua"], "ma_loai": kq["loai"], "so_cau_sau_duyet": len(goc) - len(kq["loai"])}
    print(json.dumps({k: v for k, v in tom.items() if k != "ma_sua"}, ensure_ascii=False, indent=1))
    if loi:
        print(f"\n{len(loi)} LOI - CHUA xuat ban da duyet:")
        for x in loi[:60]:
            print("[LOI]", x)
        sys.exit(1)
    with open(a.out, "w", encoding="utf-8") as f:
        for qid in sorted(goc):
            if qid in kq["loai"]:
                continue
            m = dict(moi[qid])
            m["question"] = goc[qid]["question"]          # nguyen van ban goc (RQ1 da chay tren cau nay)
            m["da_duyet"] = True
            m["lexical_overlap"] = goc[qid].get("lexical_overlap") if "gold" not in kq["sua"].get(qid, []) else m.get("lexical_overlap")
            f.write(json.dumps(m, ensure_ascii=False) + "\n")
    Path(a.bao).parent.mkdir(parents=True, exist_ok=True)
    Path(a.bao).write_text(json.dumps(tom, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\nDa xuat {a.out} ({tom['so_cau_sau_duyet']} cau) va {a.bao}")


if __name__ == "__main__":
    main()
