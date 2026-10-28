# -*- coding: utf-8 -*-
"""
validate_qa.py - Kiem tra bo cau hoi-dap (Chuong 8) va xuat ra data/qa/qa.jsonl.
Chay: python src/validate_qa.py data/qa/qa_test.xlsx [--corpus data/corpus/units.jsonl] [--out data/qa/qa_test.jsonl]
"""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parent))
from text_norm import normalize_text  # noqa: E402

LOAI = {"dinh_nghia", "quyen_nghia_vu", "dieu_kien", "thoi_han_con_so", "che_tai", "hanh_vi_cam",
        "hieu_luc", "so_sanh", "tong_hop", "ngoai_pham_vi"}
CITE = re.compile(r"\[([A-Za-z0-9_]+\.[A-Za-z0-9_.]+)\]")
STOP = set("là gì có không được thì của và cho các những một này khi nào tôi bị phải trong với để thế ai bao".split())


def ids(cell):
    return [x.strip() for x in str(cell or "").split(";") if x.strip()]


def words(s):
    return {w for w in re.findall(r"\w+", normalize_text(s, lower=True)) if w not in STOP}


def overlap(q, texts):
    """Ti le tu (bo tu dung) cua cau hoi xuat hien trong can cu. Cao = cau hoi 'chep' tu luat."""
    qw = words(q)
    tw = set().union(*[words(t) for t in texts]) if texts else set()
    return len(qw & tw) / len(qw) if qw else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("xlsx")
    ap.add_argument("--corpus", default="data/corpus/units.jsonl")
    ap.add_argument("--out")
    ap.add_argument("--cho_phep_llm", metavar="LY_DO",
                    help="ha loi 'cau hoi tu LLM goi y > 30%%' thanh canh bao, kem ly do (vd tap test 12/10 duoc nguoi duyet lai)")
    a = ap.parse_args()
    units = {json.loads(x)["id"]: json.loads(x) for x in Path(a.corpus).read_text(encoding="utf-8").splitlines()}
    ws = load_workbook(a.xlsx, data_only=True)["QA"]
    rows = list(ws.iter_rows(values_only=True))
    head = [str(h) for h in rows[0]]
    items, err, warn = [], [], []
    seen_q = {}
    for r in rows[1:]:
        d = dict(zip(head, r))
        if not d.get("qid"):
            continue
        qid = d["qid"]
        it = {"qid": qid, "question": str(d["cau_hoi"] or "").strip(),   # giu NGUYEN VAN cau hoi (he thong tu chuan hoa)
               "type": d["loai"],
              "difficulty": d["do_kho"], "hops": int(d["so_buoc"] or 0), "needs_graph": d["can_do_thi"] == "co",
              "gold": ids(d["can_cu_chinh"]), "support": ids(d["can_cu_bo_tro"]),
              "answer": normalize_text(d["tra_loi"] or ""), "as_of": str(d["ngay_ap_dung"] or "")[:10],
              "author": d["nguoi_soan"], "reviewer": d["nguoi_duyet"], "status": d["trang_thai"],
              "source": d.get("nguon_cau_hoi")}
        if "can_cu_tuong_duong" in d:                     # bo bo sung (28/10): khoan trung nguyen van o van ban khac
            it["gold_equiv"] = ids(d["can_cu_tuong_duong"])
        if it["type"] not in LOAI:
            err.append(f"{qid}: loai '{it['type']}' khong hop le")
        if it["type"] != "ngoai_pham_vi" and not it["gold"]:
            err.append(f"{qid}: thieu can_cu_chinh")
        for u in it["gold"] + it["support"] + it.get("gold_equiv", []):
            if u not in units:
                err.append(f"{qid}: ma '{u}' khong co trong corpus")
        cited = set(CITE.findall(it["answer"]))
        for c in cited - set(it["gold"]) - set(it["support"]):
            err.append(f"{qid}: tra_loi trich [{c}] nhung ma nay khong nam trong can cu")
        for g in set(it["gold"]) - cited:
            warn.append(f"{qid}: can cu chinh {g} khong duoc trich trong tra_loi")
        if it["author"] and it["author"] == it["reviewer"]:
            err.append(f"{qid}: nguoi soan trung nguoi duyet")
        key = " ".join(sorted(words(it["question"])))
        if key in seen_q:
            warn.append(f"{qid}: gan nhu trung cau {seen_q[key]}")
        seen_q[key] = qid
        texts = [units[u]["text"] for u in it["gold"] if u in units]
        it["lexical_overlap"] = round(overlap(it["question"], texts), 2)
        if it["lexical_overlap"] >= 0.8 and it["type"] != "dinh_nghia":
            warn.append(f"{qid}: cau hoi trung {it['lexical_overlap']:.0%} tu voi can cu - nen dien dat lai")
        items.append(it)
    n = len(items)
    print(f"So cau: {n}")
    print("Theo loai:", dict(Counter(i["type"] for i in items)))
    print("Theo so buoc:", dict(sorted(Counter(i["hops"] for i in items).items())))
    print(f"Can do thi: {sum(i['needs_graph'] for i in items)}/{n}")
    llm = sum(i["source"] == "llm_goi_y" for i in items)
    if llm > 0.3 * n:
        (warn if a.cho_phep_llm else err).append(f"Cau hoi tu LLM goi y chiem {llm}/{n} (> 30%)"
                                                 + (f" - cho phep: {a.cho_phep_llm}" if a.cho_phep_llm else ""))
    print(f"Do trung tu TB (cau hoi vs can cu): {sum(i['lexical_overlap'] for i in items) / max(n, 1):.2f}")
    for w in warn:
        print("[CANH BAO]", w)
    for e in err:
        print("[LOI]", e)
    if a.out:
        Path(a.out).write_text("\n".join(json.dumps(i, ensure_ascii=False) for i in items) + "\n", encoding="utf-8")
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
