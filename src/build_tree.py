# -*- coding: utf-8 -*-
"""
build_tree.py - Xuat corpus dang CAY LONG NHAU: Van ban > Chuong > Muc > Dieu > Khoan > Diem.
Doc tu data/corpus/units.jsonl + documents.json (do parse_legal.py sinh), KHONG parse lai van ban,
nen cay va ban phang luon cung mot nguon. Ham flatten() dung nguoc cay ra lai ban phang; test
tests/test_cay.py kiem tra hai ban khop tung truong.

Chay: python src/build_tree.py
Dau ra (BAN XEM, khong phai corpus chinh thuc - corpus chinh thuc la MOT file data/corpus/units.jsonl + documents.json):
  data/xem_cay/corpus_cay.json         toan bo corpus dang cay (MOT file, danh sach van ban, moi van ban mot cay)
  data/xem_cay/corpus_cay.txt          ban doc nhanh (MOT file, thut le theo cap)
  data/xem_cay/units_thut_le.txt       units.jsonl THUT LE theo cap: dong N = dong N cua units.jsonl (cung id, cung thu tu)
Khong chuong nao doc ban cay lam dau vao; kiem_tra_thu_bac.py va kiem_tra_ban_giao.py dung no de kiem tra cheo.

Hinh dang (moi cap con co TEN RIENG, thut le 2 cach):
  {"doc_id": "L91_2025", "ten": "...", "thong_tin": {so hieu, hieu luc, quan he, ...},
   "chuong": [ {"id": "L91_2025.CII", "so": "II", "ten": "...",
                "muc": [ {"id": "L91_2025.CII.M1", "so": "1", "ten": "...",
                          "dieu": [ {"id": "L91_2025.D9", "so": "9", "ten": "...",
                                     "khoan": [ {"id": "L91_2025.D9.K2", "so": "2", "noi_dung": "...",
                                                 "diem": [ {"id": "L91_2025.D9.K2.Pa", "so": "a", "noi_dung": "..."} ]} ]} ]} ]} ]}
  Van ban khong co Chuong (vd TT47) thi bat dau bang "dieu". Van ban co Phan (vd Bo luat) thi bat dau
  bang "phan"; Muc co Tieu muc thi Muc chua "tieu_muc", Tieu muc chua "dieu"
  (bo cuc day du theo Luat 64/2025: phan > chuong > muc > tieu_muc > dieu > khoan > diem).
Truong cua nut: id (giong units.jsonl), so, ten (Chuong/Muc/Dieu), noi_dung (= 'text'),
  cau_dan (chi khi khac noi_dung, vd khoan ngam K0), va danh sach con theo cap.
"""
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import parse_legal as pl  # noqa: E402

TREE_ALL = pl.XEM_CAY / "corpus_cay.json"
TREE_TXT = pl.XEM_CAY / "corpus_cay.txt"
UNITS_TXT = pl.XEM_CAY / "units_thut_le.txt"
TEN_CAP = {"phan": "PHẦN", "chuong": "CHƯƠNG", "muc": "MỤC", "tieu_muc": "TIỂU MỤC", "dieu": "ĐIỀU", "khoan": "KHOẢN",
           "diem": "ĐIỂM"}


def units_thut_le(units, buoc=4):
    """Moi dong cua units.jsonl -> mot dong thut le theo DO SAU THAT (dem qua parent_id), cung thu tu, cung id.
    Dieu nam trong Muc thut sau hon Dieu nam thang trong Chuong; Dieu cua van ban khong co Chuong (TT47) khong thut."""
    by = {u["id"]: u for u in units}

    def sau(u):
        d, p = 0, u["parent_id"]
        while p:
            d, p = d + 1, by[p]["parent_id"]
        return d
    out = []
    for u in units:
        lv = u["level"]
        if lv in ("phan", "chuong", "muc", "tieu_muc", "dieu"):
            ten = {"phan": "Phần", "chuong": "Chương", "muc": "Mục", "tieu_muc": "Tiểu mục", "dieu": "Điều"}[lv]
            nhan = f"{ten} {u['number']}. {u['heading']}" + (f"  |  {u['text']}" if u["text"] else "")
        else:
            nhan = f"{'Khoản' if lv == 'khoan' else 'Điểm'} {u['number']}: {u['text'] or u['lead']}"
        out.append(" " * buoc * sau(u) + f"[{TEN_CAP[lv]}] {u['id']}   {nhan}")
    return "\n".join(out) + "\n"

DOC_FIELDS = [  # documents.json -> ten truong trong cay (giu ten tieng Anh de khop cac chuong sau)
    "doc_id", "number", "title", "short_title", "type", "issuer", "issued", "effective_from",
    "effective_to", "status", "layer", "replaces", "replaced_by", "guides", "guided_by",
    "preamble_bases", "source_url", "text_source_url", "expected_articles", "notes"]


LEVELS = ("phan", "chuong", "muc", "tieu_muc", "dieu", "khoan", "diem")   # Luat 64/2025: bo cuc day du
CHILD_KEY = {lv: lv for lv in LEVELS}


def node_of(u, kids):
    """Moi nut: id, so, ten (neu co), noi_dung (neu co), cau_dan (neu khac noi_dung),
    roi toi DANH SACH CON dat ten theo cap: 'muc' / 'dieu' / 'khoan' / 'diem'."""
    n = {"id": u["id"], "so": u["number"]}
    if u["heading"]:
        n["ten"] = u["heading"]
    if u["text"]:
        n["noi_dung"] = u["text"]
    if u["lead"] and u["lead"] != u["text"]:
        n["cau_dan"] = u["lead"]
    ks = kids.get(u["id"], [])
    if ks:
        levels = {k["level"] for k in ks}
        assert len(levels) == 1, f"{u['id']}: con thuoc nhieu cap {levels}"
        n[CHILD_KEY[ks[0]["level"]]] = [node_of(k, kids) for k in ks]
    return n


def build(units, docs, phu_luc=None):
    phu_luc = phu_luc or {}
    out = []
    for d in docs:
        du = [u for u in units if u["doc_id"] == d["doc_id"]]
        if not du:
            continue
        kids = {}
        for u in sorted(du, key=lambda x: x["order"]):
            kids.setdefault(u["parent_id"], []).append(u)
        cnt = {lv: sum(1 for u in du if u["level"] == lv) for lv in LEVELS}
        info = {k: d.get(k) for k in DOC_FIELDS if k in d and k != "doc_id"}
        info["so_don_vi"] = {"tong": len(du), **cnt}
        if phu_luc.get(d["doc_id"]):
            info["phu_luc_ngoai_corpus"] = phu_luc[d["doc_id"]]
        top = kids.get(None, [])
        doc = {"doc_id": d["doc_id"], "ten": d.get("title"), "thong_tin": info}
        doc[CHILD_KEY[top[0]["level"]]] = [node_of(u, kids) for u in top]   # 'chuong' (hoac 'dieu' neu khong co Chuong)
        out.append(doc)
    return out


def children(n):
    """Tra ve (cap_con, danh_sach_con) cua mot nut hoac van ban."""
    for lv in LEVELS:
        if lv in n and isinstance(n[lv], list):
            return lv, n[lv]
    return None, []


def flatten(tree_docs):
    """Dung nguoc: cay -> danh sach don vi (id, doc_id, level, number, parent_id, order, heading, lead, text)."""
    rows = []
    for doc in tree_docs:
        order = [0]

        def walk(n, level, parent):
            order[0] += 1
            kl, ks = children(n)
            text = n.get("noi_dung", "")
            lead = n.get("cau_dan", "")
            if not lead and text and ((level == "khoan" and kl == "diem") or
                                      (level == "dieu" and kl == "khoan" and any(c["so"] != "0" for c in ks))):
                lead = text
            rows.append({"id": n["id"], "doc_id": doc["doc_id"], "level": level, "number": n["so"],
                         "parent_id": parent, "order": order[0], "heading": n.get("ten", ""),
                         "lead": lead, "text": text})
            for c in ks:
                walk(c, kl, n["id"])
        lv, tops = children(doc)
        for t in tops:
            walk(t, lv, None)
    return rows


def outline(doc):
    """Ban xem nhanh: moi dong mot don vi, thut le theo cap."""
    info = doc["thong_tin"]
    lines = [f"{doc['doc_id']} | {doc.get('ten') or ''} | hieu luc: {info.get('effective_from') or '?'} | "
             f"{info.get('status') or '?'}", ""]

    def walk(n, level, depth):
        pad = "    " * depth
        body = (n.get("cau_dan", "") + " " + n.get("noi_dung", "")).strip()
        if level in ("phan", "chuong", "muc", "tieu_muc", "dieu"):
            name = {"phan": "Phần", "chuong": "Chương", "muc": "Mục", "tieu_muc": "Tiểu mục", "dieu": "Điều"}[level]
            lines.append(f"{pad}{name} {n['so']}. {n.get('ten', '')}")
            if body:
                lines.append(f"{pad}    {body}")
        else:
            lab = "(điểm nằm thẳng dưới Điều)" if (level == "khoan" and n["so"] == "0") else (
                f"{n['so']}." if level == "khoan" else f"{n['so']})")
            lines.append(f"{pad}{lab} {body}".rstrip())
        kl, ks = children(n)
        for c in ks:
            walk(c, kl, depth + 1)
    lv, tops = children(doc)
    for t in tops:
        walk(t, lv, 0)
    if info.get("phu_luc_ngoai_corpus"):
        lines += ["", "--- Phụ lục KHÔNG đưa vào corpus (xem data/phu_luc/) ---"]
        lines += [f"  {p['phu_luc']}: {p['tieu_de']} [{p['loai']} -> {p['xu_ly']}]" for p in info["phu_luc_ngoai_corpus"]]
    return "\n".join(lines) + "\n"


def load_phu_luc():
    p = pl.PHU_LUC / "phu_luc.csv"
    out = {}
    if p.exists():
        for r in csv.DictReader(open(p, encoding="utf-8-sig")):
            out.setdefault(r["doc_id"], []).append(
                {k: r[k] for k in ("phu_luc", "tieu_de", "loai", "xu_ly", "file")})
    return out


def main():
    units = pl.load_units()
    docs = json.loads(pl.DOCS_META.read_text(encoding="utf-8"))
    tree = build(units, docs, load_phu_luc())
    pl.XEM_CAY.mkdir(parents=True, exist_ok=True)
    TREE_ALL.write_text(json.dumps(tree, ensure_ascii=False, indent=2), encoding="utf-8")
    TREE_TXT.write_text(("\n" + "=" * 100 + "\n\n").join(outline(doc) for doc in tree), encoding="utf-8")
    UNITS_TXT.write_text(units_thut_le(units), encoding="utf-8")
    # kiem tra khop voi ban phang
    keys = ("id", "doc_id", "level", "number", "parent_id", "order", "heading", "lead", "text")
    flat = {r["id"]: r for r in flatten(tree)}
    lech = [u["id"] for u in units if {k: u[k] for k in keys} != flat.get(u["id"])]
    print(f"Da ghi ban xem dang cay cho {len(tree)} van ban -> {TREE_ALL.relative_to(pl.ROOT)}, {TREE_TXT.name}, "
          f"{UNITS_TXT.name}")
    print(f"Doi chieu cay <-> units.jsonl: {len(units)} don vi, lech {len(lech) + abs(len(flat) - len(units))}")
    return not lech and len(flat) == len(units)


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
