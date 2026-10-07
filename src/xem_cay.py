# -*- coding: utf-8 -*-
"""
xem_cay.py - In MOT don vi (vd mot Dieu) o 2 dang de thay khac biet:
  (1) ban PHANG units.jsonl: moi don vi mot dong rieng, noi voi nhau bang parent_id
  (2) ban CAY data/xem_cay/corpus_cay.json: don vi con nam BEN TRONG don vi cha (ban xem, sinh tu units.jsonl)
Chay (tu thu muc goc repo):
  python src/xem_cay.py L91_2025.D9          # Dieu 9 Luat 91
  python src/xem_cay.py L91_2025.CII.M1      # ca Muc 1 Chuong II (dai)
  python src/xem_cay.py ND330_2026.D7 --tom  # chi in khung, cat bot noi dung
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "data" / "corpus"
XEM_CAY = Path(__file__).resolve().parents[1] / "data" / "xem_cay"
LEVELS = ("phan", "chuong", "muc", "tieu_muc", "dieu", "khoan", "diem")


def find(n, uid):
    if n.get("id") == uid:
        return n
    for lv in LEVELS:
        for c in n.get(lv, []) if isinstance(n.get(lv), list) else []:
            r = find(c, uid)
            if r:
                return r
    return None


def trim(n, k=60):
    n = dict(n)
    if "noi_dung" in n and len(n["noi_dung"]) > k:
        n["noi_dung"] = n["noi_dung"][:k] + "..."
    for lv in LEVELS:
        if isinstance(n.get(lv), list):
            n[lv] = [trim(c, k) for c in n[lv]]
    return n


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")   # cua so lenh Windows
    except Exception:
        pass
    if len(sys.argv) < 2:
        print(__doc__)
        return
    uid, tom = sys.argv[1], "--tom" in sys.argv
    doc_id = uid.split(".")[0]
    print("=" * 70, "\n(1) BAN PHANG - data/corpus/units.jsonl  (moi dong mot don vi, cha-con qua parent_id)\n" + "=" * 70)
    for line in open(ROOT / "units.jsonl", encoding="utf-8"):
        u = json.loads(line)
        if u["id"] == uid or u["id"].startswith(uid + ".") or (u["id"].startswith(doc_id + ".D") and u["parent_id"] == uid):
            t = u["text"][:50] + ("..." if len(u["text"]) > 50 else "")
            print(f'{{"id": "{u["id"]}", "level": "{u["level"]}", "parent_id": "{u["parent_id"]}", "text": "{t}"}}')
    doc = next(d for d in json.loads((XEM_CAY / "corpus_cay.json").read_text(encoding="utf-8")) if d["doc_id"] == doc_id)
    node = find({"id": None, **{lv: doc[lv] for lv in LEVELS if lv in doc}}, uid)
    if node is None:
        print(f"Khong tim thay {uid}")
        return
    print("\n" + "=" * 70, f"\n(2) BAN CAY - data/xem_cay/corpus_cay.json, van ban {doc_id}  (con nam BEN TRONG cha)\n" + "=" * 70)
    print(json.dumps(trim(node) if tom else node, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
