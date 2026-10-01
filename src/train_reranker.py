# -*- coding: utf-8 -*-
"""
train_reranker.py - Huan luyen cross-encoder (PhoBERT) cham diem cap (cau hoi, doan luat) (Chuong 16).
Du lieu: file *_hn.jsonl cua Chuong 14 -> moi mau sinh 1 cap duong (nhan 1) va cac cap am (nhan 0).
CHAY TREN COLAB. CHUA chay thu trong tai lieu.
  python src/train_reranker.py --train data/train/train_pairs_hn.jsonl --dev data/train/dev_pairs_hn.jsonl \
      --out /content/drive/MyDrive/legal-graphrag/models/rerank-s42
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import torch
from datasets import Dataset
from transformers import (AutoModelForSequenceClassification, AutoTokenizer, DataCollatorWithPadding, Trainer,
                          TrainingArguments)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from text_norm import normalize_text, segment  # noqa: E402


def to_rows(path):
    rows = []
    for x in open(path, encoding="utf-8"):
        if not x.strip():
            continue
        r = json.loads(x)
        q = segment(normalize_text(r["query"]))
        rows.append((q, segment(normalize_text(r["pos_text"])), 1.0))
        rows += [(q, segment(normalize_text(t)), 0.0) for t in r["neg_texts"]]
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="vinai/phobert-base")
    ap.add_argument("--train", required=True)
    ap.add_argument("--dev", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--lr", type=float, default=2e-5)
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    tok = AutoTokenizer.from_pretrained(a.base)
    model = AutoModelForSequenceClassification.from_pretrained(a.base, num_labels=1)   # 1 diem, loss BCE qua problem_type
    model.config.problem_type = "multi_label_classification"                           # -> BCEWithLogitsLoss

    def encode(rows):
        enc = tok([q for q, _, _ in rows], [p for _, p, _ in rows], truncation="only_second", max_length=256)
        enc["labels"] = [[y] for _, _, y in rows]
        return Dataset.from_dict(dict(enc))

    tr, dv = encode(to_rows(a.train)), encode(to_rows(a.dev))

    def metrics(p):
        pred = (p.predictions.ravel() > 0).astype(int)
        gold = p.label_ids.ravel().astype(int)
        return {"acc": float((pred == gold).mean())}

    args = TrainingArguments(output_dir=a.out, num_train_epochs=a.epochs, learning_rate=a.lr,
                             per_device_train_batch_size=16, per_device_eval_batch_size=32, warmup_ratio=0.1,
                             eval_strategy="epoch", save_strategy="epoch", save_total_limit=1,
                             load_best_model_at_end=True, metric_for_best_model="acc", seed=a.seed,
                             fp16=torch.cuda.is_available(), report_to=[])
    Trainer(model=model, args=args, train_dataset=tr, eval_dataset=dv, data_collator=DataCollatorWithPadding(tok),
            compute_metrics=metrics).train()
    model.save_pretrained(a.out)
    tok.save_pretrained(a.out)


if __name__ == "__main__":
    main()
