# -*- coding: utf-8 -*-
"""
train_bi_encoder.py - Buoc 5 cua fine-tune (Chuong 15): huan luyen PhoBERT bi-encoder cho truy hoi van ban luat.

Y tuong: moi cau hoi va moi doan luat duoc PhoBERT bien thanh mot vector. Train de vector cau hoi GAN vector doan dung,
XA cac doan khac. Loss MultipleNegativesRankingLoss: trong mot batch, doan dung cua cau khac = doan sai (negative),
cong them doan sai kho (hard negative, lay tu BM25) neu co.
PhoBERT can dau vao DA TACH TU (pyvi) - dung cung ham segment() voi luc danh gia/chay that (src/text_norm.py).

Chay (Kaggle GPU):
  python finetune/train_bi_encoder.py --base bkai-foundation-models/vietnamese-bi-encoder --epochs 2 --batch 32 --ten ft_bkai_v1
Chay thu nhanh (CPU, vai phut): them --gioi_han 200 --epochs 1 --batch 8
-> finetune/models/<ten>/  (mo hinh sentence-transformers; nap lai bang SentenceTransformer(duong_dan))
   finetune/models/<ten>/cau_hinh_train.json, finetune/ket_qua/train_<ten>.md, 1 dong trong experiments/experiments.csv
"""
import argparse
import csv
import json
import random
import sys
import time
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from passages import build_passages, load_units  # noqa: E402
from text_norm import normalize_text, segment  # noqa: E402

PAIRS = ROOT / "finetune" / "du_lieu_train" / "train_pairs.jsonl"


def seg(s, cache):
    if s not in cache:
        cache[s] = segment(normalize_text(s))
    return cache[s]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="bkai-foundation-models/vietnamese-bi-encoder",
                    help="mo hinh goc: bkai-... (PhoBERT da train truy hoi) hoac vinai/phobert-base-v2 (PhoBERT tho)")
    ap.add_argument("--pairs", default=str(PAIRS))
    ap.add_argument("--ten", required=True, help="ten lan chay, vd ft_bkai_v1")
    ap.add_argument("--epochs", type=int, default=2)
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--lr", type=float, default=2e-5)
    ap.add_argument("--warmup", type=float, default=0.1)
    ap.add_argument("--max_len", type=int, default=256)
    ap.add_argument("--loss", choices=["mnrl", "cached"], default="mnrl",
                    help="cached = CachedMNRL: batch lon ma it bo nho GPU hon (cham hon)")
    ap.add_argument("--khong_am", action="store_true", help="bo cot negative (chi dung negative trong batch)")
    ap.add_argument("--gioi_han", type=int, default=0, help="chi dung N cap dau (chay thu)")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--dev", default=str(ROOT / "data" / "qa" / "qa_dev.jsonl"))
    ap.add_argument("--out_dir", default=str(ROOT / "finetune" / "models"))
    ap.add_argument("--nguoi", default="", help="ten nguoi chay, ghi vao experiments.csv")
    a = ap.parse_args()

    import torch
    from datasets import Dataset
    from sentence_transformers import (SentenceTransformer, SentenceTransformerTrainer,
                                       SentenceTransformerTrainingArguments, losses)
    from sentence_transformers.evaluation import InformationRetrievalEvaluator
    from sentence_transformers.training_args import BatchSamplers

    random.seed(a.seed)
    torch.manual_seed(a.seed)
    gpu = torch.cuda.is_available()
    print(f"GPU: {torch.cuda.get_device_name(0) if gpu else 'KHONG CO - chay CPU, se rat cham'}", flush=True)

    rows = [json.loads(x) for x in open(a.pairs, encoding="utf-8")]
    if a.gioi_han:
        rows = rows[:a.gioi_han]
    cache = {}
    t0 = time.time()
    cols = {"anchor": [seg(r["anchor"], cache) for r in rows], "positive": [seg(r["positive"], cache) for r in rows]}
    if not a.khong_am and all("negative" in r for r in rows):
        cols["negative"] = [seg(r["negative"], cache) for r in rows]
    train_ds = Dataset.from_dict(cols)
    print(f"{len(rows)} cap train, cot {list(cols)}; tach tu {time.time() - t0:.0f}s", flush=True)

    # bo danh gia trong luc train: DEV (khong bao gio dung TEST o day)
    P = build_passages(load_units())
    corpus = {p["id"]: seg(p["text"], cache) for p in P}
    dev = [json.loads(x) for x in open(a.dev, encoding="utf-8")]
    dev = [q for q in dev if q["gold"]]
    queries = {q["qid"]: seg(q["question"], cache) for q in dev}
    rel = {q["qid"]: {pid for pid in corpus for g in q["gold"] if pid == g or pid.startswith(g + ".")} for q in dev}
    ev = InformationRetrievalEvaluator(queries, corpus, rel, name="dev", mrr_at_k=[10], ndcg_at_k=[10],
                                       accuracy_at_k=[1, 5, 10], precision_recall_at_k=[1, 5, 10],
                                       show_progress_bar=False, batch_size=64)

    model = SentenceTransformer(a.base)
    model.max_seq_length = a.max_len
    loss = (losses.CachedMultipleNegativesRankingLoss(model, mini_batch_size=16) if a.loss == "cached"
            else losses.MultipleNegativesRankingLoss(model))
    out = Path(a.out_dir) / a.ten
    import math
    buoc = math.ceil(len(rows) / a.batch) * a.epochs
    args = SentenceTransformerTrainingArguments(
        output_dir=str(out / "checkpoints"), num_train_epochs=a.epochs, per_device_train_batch_size=a.batch,
        learning_rate=a.lr, warmup_steps=int(a.warmup * buoc), fp16=gpu, seed=a.seed,
        batch_sampler=BatchSamplers.NO_DUPLICATES,      # tranh 2 cau cua cung mot doan trong mot batch
        eval_strategy="epoch", save_strategy="epoch", save_total_limit=2, logging_steps=20, report_to="none")
    print("Danh gia DEV truoc khi train:", flush=True)
    truoc = ev(model)
    trainer = SentenceTransformerTrainer(model=model, args=args, train_dataset=train_ds, loss=loss, evaluator=ev)
    t1 = time.time()
    trainer.train()
    phut = (time.time() - t1) / 60
    sau = ev(model)
    model.save(str(out))
    cfg = {**vars(a), "ngay": str(date.today()), "so_cap": len(rows), "gpu": torch.cuda.get_device_name(0) if gpu else "cpu",
           "phut_train": round(phut, 1), "dev_truoc": truoc, "dev_sau": sau}
    (out / "cau_hinh_train.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    k = lambda d, m: next((v for kk, v in d.items() if kk.endswith(m)), float("nan"))
    md = [f"# Train {a.ten}", "", f"Gốc `{a.base}`, {len(rows)} cặp, {a.epochs} epoch, batch {a.batch}, lr {a.lr}, "
          f"loss {a.loss}, {cfg['gpu']}, {phut:.1f} phút.", "",
          "| DEV (trong lúc train, chỉ để theo dõi) | R@1 | R@5 | R@10 | MRR@10 | nDCG@10 |", "|---|---|---|---|---|---|"]
    for n, d in (("trước train", truoc), ("sau train", sau)):
        md.append(f"| {n} | {k(d, 'cosine_recall@1'):.3f} | {k(d, 'cosine_recall@5'):.3f} | {k(d, 'cosine_recall@10'):.3f} | "
                  f"{k(d, 'cosine_mrr@10'):.3f} | {k(d, 'cosine_ndcg@10'):.3f} |")
    md += ["", "Số chính thức lấy từ `danh_gia_truy_hoi.py` (cùng cách tính với baseline), không lấy từ bảng này."]
    (ROOT / "finetune" / "ket_qua").mkdir(parents=True, exist_ok=True)
    (ROOT / "finetune" / "ket_qua" / f"train_{a.ten}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    exp = ROOT / "experiments" / "experiments.csv"
    if exp.exists():
        with open(exp, "a", encoding="utf-8", newline="") as f:
            csv.writer(f).writerow([str(date.today()), a.nguoi, a.ten, "15", "corpus-v1.0", a.base,
                                    f"ep={a.epochs} bs={a.batch} lr={a.lr} loss={a.loss} am={'0' if a.khong_am else '1'}",
                                    f"{Path(a.pairs).name} ({len(rows)} cap)", "qa_dev (trong luc train)",
                                    f"{k(sau, 'cosine_recall@5'):.3f}", f"{k(sau, 'cosine_mrr@10'):.3f}",
                                    f"{k(sau, 'cosine_ndcg@10'):.3f}", f"{phut:.0f} phut, {cfg['gpu']}", ""])
    print("\n".join(md))
    print(f"Mo hinh luu o: {out}")


if __name__ == "__main__":
    main()
