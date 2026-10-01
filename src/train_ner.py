# -*- coding: utf-8 -*-
"""
train_ner.py - Fine-tune PhoBERT cho NER (Chuong 11). CHAY TREN COLAB CO GPU.
Du lieu: data/ner/train_bio.jsonl, dev_bio.jsonl (moi dong {"id","words","tags"}; words DA TACH TU).
Chay:
  python src/train_ner.py --train data/ner/train_bio.jsonl --dev data/ner/dev_bio.jsonl \
         --out /content/drive/MyDrive/legal-graphrag/models/ner-v1 --epochs 10 --lr 3e-5 --seed 42
Luu y: ma nay CHUA duoc chay thu trong tai lieu (moi truong viet tai lieu khong co GPU/mang toi Hugging Face).
"""
import argparse
import json
import random
import sys
from pathlib import Path

import numpy as np
import torch
from seqeval.metrics import classification_report, f1_score
from transformers import (AutoModelForTokenClassification, AutoTokenizer, DataCollatorForTokenClassification,
                          Trainer, TrainingArguments)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ner_bio import LABELS, align_labels  # noqa: E402


def load(path):
    return [json.loads(x) for x in open(path, encoding="utf-8")]


class NerDataset(torch.utils.data.Dataset):
    def __init__(self, rows, tok, max_len=256):
        self.items = []
        for r in rows:
            pieces, labels = align_labels(r["words"], r["tags"], tok.tokenize, max_len)
            ids = [tok.cls_token_id] + tok.convert_tokens_to_ids(pieces) + [tok.sep_token_id]
            self.items.append({"input_ids": ids, "attention_mask": [1] * len(ids), "labels": labels})

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        return self.items[i]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", required=True)
    ap.add_argument("--dev", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="vinai/phobert-base")
    ap.add_argument("--epochs", type=int, default=10)
    ap.add_argument("--lr", type=float, default=3e-5)
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    random.seed(a.seed)
    np.random.seed(a.seed)
    torch.manual_seed(a.seed)

    tok = AutoTokenizer.from_pretrained(a.model)
    model = AutoModelForTokenClassification.from_pretrained(
        a.model, num_labels=len(LABELS), id2label=dict(enumerate(LABELS)), label2id={l: i for i, l in enumerate(LABELS)})
    train, dev = NerDataset(load(a.train), tok), NerDataset(load(a.dev), tok)

    def metrics(p):
        preds = p.predictions.argmax(-1)
        y_true, y_pred = [], []
        for pr, lb in zip(preds, p.label_ids):
            t = [LABELS[l] for l in lb if l != -100]
            q = [LABELS[x] for x, l in zip(pr, lb) if l != -100]
            y_true.append(t)
            y_pred.append(q)
        print(classification_report(y_true, y_pred, digits=3))
        return {"f1": f1_score(y_true, y_pred)}

    args = TrainingArguments(
        output_dir=a.out, num_train_epochs=a.epochs, learning_rate=a.lr,
        per_device_train_batch_size=a.batch, per_device_eval_batch_size=a.batch,
        eval_strategy="epoch", save_strategy="epoch", save_total_limit=2,
        load_best_model_at_end=True, metric_for_best_model="f1", greater_is_better=True,
        warmup_ratio=0.1, weight_decay=0.01, seed=a.seed, fp16=torch.cuda.is_available(), report_to=[])
    trainer = Trainer(model=model, args=args, train_dataset=train, eval_dataset=dev,
                      data_collator=DataCollatorForTokenClassification(tok), compute_metrics=metrics)
    trainer.train()
    trainer.save_model(a.out)
    tok.save_pretrained(a.out)


if __name__ == "__main__":
    main()
