# -*- coding: utf-8 -*-
"""
tao_cap_train.py - Buoc 4 cua fine-tune: loc cau hoi LLM sinh ra va tao bo ba (cau hoi, doan dung, doan sai kho) de train.

Loc (moi luat ghi so cau bi bo vao bao cao):
  1. rong / qua ngan (< 5 tu) / qua dai (> 60 tu)
  2. chua so Dieu / khoan / diem / so hieu van ban (nguoi dung that khong biet; cau hoi se "lo" dap an)
  3. chep tu doan luat: >= NGUONG_CHEP tu cua cau hoi (bo tu dung) co trong doan
  4. trung lap trong chinh du lieu train (sau chuan hoa)
  5. RO RI sang bo danh gia: giong cau nao trong DEV/TEST >= NGUONG_RO_RI (Jaccard tren tap tu) -> bo
  6. (tuy chon --bo_doan_test) bo moi cau sinh tu doan la can cu chinh cua TEST (kiem tra kho hon, "doan chua thay")
Doan sai kho (hard negative): top BM25 cua cau hoi, bo doan dung, to tien / con chau cua doan dung (vi chua cung noi dung).

Chay: python finetune/tao_cap_train.py [--so_am 1] [--bo_doan_test]
-> finetune/du_lieu_train/train_pairs.jsonl   {"anchor", "positive", "negative", "pid", "neg_id"} (van ban CHUA tach tu)
   finetune/ket_qua/tao_cap_train.md           thong ke + 30 cap ngau nhien de nguoi xem nhanh
"""
import argparse
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from passages import build_passages, load_units  # noqa: E402
from retrievers import BM25Retriever  # noqa: E402
from text_norm import normalize_text  # noqa: E402

IN = ROOT / "finetune" / "du_lieu_train" / "cau_hoi_sinh.jsonl"
OUT = ROOT / "finetune" / "du_lieu_train" / "train_pairs.jsonl"
MD = ROOT / "finetune" / "ket_qua" / "tao_cap_train.md"
NGUONG_CHEP = 0.85
NGUONG_RO_RI = 0.6
STOP = set("là gì có không được thì của và cho các những một này khi nào tôi bị phải trong với để thế ai bao "
           "em mình công ty chúng ta bạn hay hoặc như".split())
SO_HIEU = re.compile(r"(điều|khoản|điểm|chương|mục|phụ lục)\s+\d+|(nghị định|thông tư|luật|quyết định)\s+(số\s+)?\d+|"
                     r"\d+/\d{4}/[a-zđ\-]+", re.I)


def tu(s):
    return {w for w in re.findall(r"\w+", normalize_text(s, lower=True)) if w not in STOP}


def than_doan(t):
    """bo phan tien to ngu canh 'Luat ... > Dieu ... > Khoan n:' khi do muc chep."""
    return t.split(":", 1)[1] if ":" in t else t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inp", default=str(IN))
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--so_am", type=int, default=1, help="so doan sai kho moi cau (0 = chi dung negative trong batch)")
    ap.add_argument("--top_bm25", type=int, default=30)
    ap.add_argument("--bo_doan_test", action="store_true")
    ap.add_argument("--seed", type=int, default=2026)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    P = build_passages(load_units())
    text = {p["id"]: p["text"] for p in P}
    qa = [json.loads(x) for f in ("qa_dev.jsonl", "qa_test.jsonl") for x in open(ROOT / "data" / "qa" / f, encoding="utf-8")]
    eval_sets = [tu(q["question"]) for q in qa]
    test_gold = {g for x in open(ROOT / "data" / "qa" / "qa_test.jsonl", encoding="utf-8") for g in json.loads(x)["gold"]}
    rows = [json.loads(x) for x in open(a.inp, encoding="utf-8")]
    bo = Counter()
    giu, seen = [], set()
    for r in rows:
        q, pid = (r.get("cau_hoi") or "").strip(), r["pid"]
        n = len(q.split())
        if not q or n < 5 or n > 60:
            bo["1. rong / qua ngan / qua dai"] += 1
            continue
        if pid not in text:
            bo["0. ma doan khong co trong corpus"] += 1
            continue
        if SO_HIEU.search(q):
            bo["2. chua so Dieu/khoan/so hieu"] += 1
            continue
        qw = tu(q)
        if qw and len(qw & tu(than_doan(text[pid]))) / len(qw) >= NGUONG_CHEP:
            bo["3. chep tu doan luat"] += 1
            continue
        key = " ".join(sorted(qw))
        if key in seen:
            bo["4. trung lap"] += 1
            continue
        if any(len(qw & e) / max(1, len(qw | e)) >= NGUONG_RO_RI for e in eval_sets):
            bo["5. giong cau DEV/TEST (ro ri)"] += 1
            continue
        if a.bo_doan_test and pid in test_gold:
            bo["6. doan la can cu cua TEST (--bo_doan_test)"] += 1
            continue
        seen.add(key)
        giu.append((q, pid))
    print(f"Cau sinh: {len(rows)}, giu: {len(giu)}", flush=True)
    bm = BM25Retriever().index(P) if a.so_am else None

    def lien_quan(x, y):
        return x == y or x.startswith(y + ".") or y.startswith(x + ".")
    out = []
    for i, (q, pid) in enumerate(giu):
        negs = []
        if bm:
            for d, _ in bm.search(q, a.top_bm25):
                if not lien_quan(d, pid):
                    negs.append(d)
                if len(negs) == a.so_am:
                    break
        if a.so_am and len(negs) < a.so_am:
            bo["7. khong tim duoc doan sai kho"] += 1
            continue
        if negs:
            for n_ in negs:
                out.append({"anchor": q, "positive": text[pid], "negative": text[n_], "pid": pid, "neg_id": n_})
        else:
            out.append({"anchor": q, "positive": text[pid], "pid": pid})
        if (i + 1) % 2000 == 0:
            print(f"  hard negative {i + 1}/{len(giu)}", flush=True)
    rng.shuffle(out)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in out) + "\n", encoding="utf-8")
    phu = len({x["pid"] for x in out})
    md = ["# Tạo dữ liệu train (sinh bởi tao_cap_train.py)", "",
          f"- Câu LLM sinh: {len(rows)}; giữ lại: {len(giu)}; bộ train: {len(out)} dòng.",
          f"- Số đoạn có ít nhất một câu hỏi: {phu}/{len(P)} ({phu / len(P):.1%}).",
          f"- Đoạn sai khó mỗi câu: {a.so_am}; --bo_doan_test: {a.bo_doan_test}.", "", "## Câu bị loại", "",
          "| Luật lọc | Số câu |", "|---|---|"] + [f"| {k} | {v} |" for k, v in sorted(bo.items())] + [
          "", "## 30 cặp ngẫu nhiên để người xem nhanh", "",
          "Mỗi cặp: câu hỏi có hỏi đúng nội dung đoạn không? Ghi lại số cặp sai. Sai nhiều (> 20%) thì đổi prompt/mô hình rồi sinh lại.", ""]
    for x in rng.sample(out, min(30, len(out))):
        md += [f"- **{x['anchor']}**", f"  - đúng `{x['pid']}`: {x['positive'][:220]}",
               f"  - sai khó `{x.get('neg_id', '-')}`: {x.get('negative', '')[:160]}"]
    MD.parent.mkdir(parents=True, exist_ok=True)
    MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md[:6]))


if __name__ == "__main__":
    main()
