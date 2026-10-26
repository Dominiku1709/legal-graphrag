# -*- coding: utf-8 -*-
"""
mine_negatives.py - Them "hard negative" cho moi cap (cau hoi, dap an) bang BM25 (Chuong 14).
Loai khoi ung vien am cac don vi co the la "am gia" (thuc ra cung dung):
  - chinh dap an, to tien va con chau cua no
  - don vi co canh THAM_CHIEU toi/tu dap an (thuong cung noi dung)
  - dap an khac cua CUNG cau hoi
Chay: python src/mine_negatives.py data/train/train_pairs.jsonl --n 3 --top 30

Ban goc: tai lieu Chuong 14 (giu nguyen thuat toan). THICH NGHI 10/10/2026:
  [T1] In 20 mau ngau nhien ra docs/ch14/mau_hard_negative_<ten file>.md (nhiem vu 14.4: "in 20 mau hard negative
       de ca nhom doc", tieu chi "khong co am gia trong 20 mau").
"""
import argparse
import csv
import json
import sys
import warnings
from collections import Counter, defaultdict
from pathlib import Path

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from passages import build_passages, load_units  # noqa: E402
from retrievers import BM25Retriever  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def related(a, b):
    return a == b or a.startswith(b + ".") or b.startswith(a + ".")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pairs")
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--top", type=int, default=30)
    a = ap.parse_args()
    P = build_passages(load_units())
    text = {p["id"]: p["text"] for p in P}
    bm = BM25Retriever().index(P)
    refs = defaultdict(set)
    for e in csv.DictReader(open(ROOT / "data" / "graph" / "edges.csv", encoding="utf-8-sig")):
        if e["loai"] == "THAM_CHIEU":
            refs[e["nguon"]].add(e["dich"])
            refs[e["dich"]].add(e["nguon"])
    pairs = [json.loads(x) for x in open(a.pairs, encoding="utf-8") if x.strip()]
    pos_of = defaultdict(set)
    for p in pairs:
        pos_of[p["query"]].add(p["pos"])
    why, out = Counter(), []
    for p in pairs:
        negs = []
        for cand, _ in bm.search(p["query"], a.top):
            if related(cand, p["pos"]):
                why["dap_an_hoac_to_tien_con_chau"] += 1
            elif any(related(cand, g) for g in pos_of[p["query"]]):
                why["dap_an_khac_cung_cau_hoi"] += 1       # ke ca con chau cua dap an khac (loi da gap o ban dau)
            elif any(related(cand, r) for r in refs[p["pos"]]) or p["pos"] in refs[cand]:
                why["lien_ket_tham_chieu"] += 1
            else:
                negs.append(cand)
            if len(negs) == a.n:
                break
        out.append({**p, "pos_text": text[p["pos"]], "negs": negs, "neg_texts": [text[n] for n in negs]})
    dst = Path(a.pairs).with_name(Path(a.pairs).stem + "_hn.jsonl")
    dst.write_text("\n".join(json.dumps(o, ensure_ascii=False) for o in out) + "\n", encoding="utf-8")
    print(f"{len(out)} cap -> {dst} | ung vien bi loai: {dict(why)}")
    import random
    mau = random.Random(42).sample(out, min(20, len(out)))
    md = [f"# 20 mẫu hard negative ({Path(a.pairs).name}) – nhiệm vụ 14.4", "",
          "Đọc từng mẫu: đoạn 'sai' có thật sự KHÔNG trả lời câu hỏi không? Nếu có đoạn trả lời được (âm giả), ghi lại.", ""]
    for i, o in enumerate(mau, 1):
        md += [f"## {i}. {o['query']}", f"- ĐÚNG `{o['pos']}`: {o['pos_text'][:300]}"]
        md += [f"- SAI `{n}`: {t[:300]}" for n, t in zip(o["negs"], o["neg_texts"])] + [""]
    d = ROOT / "docs" / "ch14"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"mau_hard_negative_{Path(a.pairs).stem}.md").write_text("\n".join(md) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
