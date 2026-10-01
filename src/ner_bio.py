# -*- coding: utf-8 -*-
"""
ner_bio.py - Chuyen nhan dang doan ky tu -> nhan BIO theo TU (sau tach tu), va can chinh voi subword
cua PhoBERT (Chuong 11).
Chay: python src/ner_bio.py data/ner/silver.jsonl data/ner/silver_bio.jsonl
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

LABELS = ["O", "B-CHU_THE", "I-CHU_THE", "B-CO_QUAN", "I-CO_QUAN", "B-KHAI_NIEM", "I-KHAI_NIEM",
          "B-THOI_HAN", "I-THOI_HAN", "B-MUC_PHAT", "I-MUC_PHAT"]


def word_spans(text, words):
    """Tim vi tri ky tu cua tung tu (tu co dau '_' thay cho khoang trang)."""
    spans, pos = [], 0
    for w in words:
        surface = w.replace("_", " ")
        i = text.find(surface, pos)
        if i < 0:
            raise ValueError(f"khong khop tu '{w}' tu vi tri {pos}")
        spans.append((i, i + len(surface)))
        pos = i + len(surface)
    return spans


def to_bio(text, entities, words):
    """Tra ve (nhan BIO theo tu, so thuc the bi bo tach tu 'cat ngang')."""
    spans = word_spans(text, words)
    tags = ["O"] * len(words)
    broken = 0
    for e in entities:
        idx = [i for i, (s, t) in enumerate(spans) if s < e["end"] and t > e["start"]]
        if not idx:
            continue
        s0, t1 = spans[idx[0]][0], spans[idx[-1]][1]
        if s0 != e["start"] or t1 != e["end"]:
            broken += 1       # bien thuc the nam giua mot tu (vi du tach tu gop "phạt_tiền" sai bien)
        tags[idx[0]] = "B-" + e["label"]
        for i in idx[1:]:
            tags[i] = "I-" + e["label"]
    return tags, broken


def align_labels(words, tags, tokenize, max_len=256):
    """Gan nhan cho subword: manh dau cua moi tu mang nhan cua tu, cac manh sau = -100.
    PhoBERT dung tokenizer 'cham' (khong co word_ids), nen can chinh thu cong theo tung tu."""
    label2id = {l: i for i, l in enumerate(LABELS)}
    pieces, labels = [], []
    for w, t in zip(words, tags):
        ps = tokenize(w) or [w]
        pieces += ps
        labels += [label2id[t]] + [-100] * (len(ps) - 1)
    pieces, labels = pieces[: max_len - 2], labels[: max_len - 2]
    return pieces, [-100] + labels + [-100]           # vi tri <s> va </s>


if __name__ == "__main__":
    from pyvi import ViTokenizer
    src, dst = sys.argv[1], sys.argv[2]
    n = broken = n_ent = 0
    with open(dst, "w", encoding="utf-8") as f:
        for line in open(src, encoding="utf-8"):
            d = json.loads(line)
            words = ViTokenizer.tokenize(d["text"]).split()
            tags, b = to_bio(d["text"], d["entities"], words)
            n += 1
            broken += b
            n_ent += len(d["entities"])
            f.write(json.dumps({"id": d["id"], "words": words, "tags": tags}, ensure_ascii=False) + "\n")
    print(f"{n} don vi, {n_ent} thuc the, {broken} thuc the bi tach tu cat ngang bien")
