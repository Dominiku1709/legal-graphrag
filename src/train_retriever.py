# -*- coding: utf-8 -*-
"""
train_retriever.py - Fine-tune bi-encoder (PhoBERT hoac mo hinh co san) bang hoc tuong phan (Chuong 15).
CHAY TREN COLAB CO GPU. Ma nay CHUA duoc chay thu trong tai lieu (khong co GPU/mang toi Hugging Face).
Vi du:
  python src/train_retriever.py --base vinai/phobert-base --train data/train/train_pairs_hn.jsonl \
      --dev data/train/dev_pairs.jsonl --out /content/drive/MyDrive/legal-graphrag/models/ret-full-s42 --seed 42
  python src/train_retriever.py ... --lora 8          # LoRA hang 8 thay cho fine-tune toan bo
"""
import argparse
import json
import random
import sys
import time
from pathlib import Path

import numpy as np
import torch
from datasets import Dataset
from sentence_transformers import (SentenceTransformer, SentenceTransformerTrainer,
                                   SentenceTransformerTrainingArguments, losses, models)
from sentence_transformers.evaluation import InformationRetrievalEvaluator
from sentence_transformers.training_args import BatchSamplers

sys.path.insert(0, str(Path(__file__).resolve().parent))
from passages import build_passages, load_units  # noqa: E402
from text_norm import normalize_text, segment  # noqa: E402


def prep(s, seg):
    s = normalize_text(s)
    return segment(s) if seg else s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="vinai/phobert-base")
    ap.add_argument("--train", required=True)
    ap.add_argument("--dev", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--lr", type=float, default=2e-5)
    ap.add_argument("--n_neg", type=int, default=1, help="so hard negative moi mau (0 = chi in-batch)")
    ap.add_argument("--lora", type=int, default=0, help="hang LoRA; 0 = fine-tune toan bo")
    ap.add_argument("--no_segment", action="store_true", help="dung cho mo hinh KHONG phai PhoBERT")
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    random.seed(a.seed)
    np.random.seed(a.seed)
    torch.manual_seed(a.seed)
    seg = not a.no_segment

    if "phobert" in a.base:                      # PhoBERT goc: tu gan lop mean pooling
        word = models.Transformer(a.base, max_seq_length=256)
        model = SentenceTransformer(modules=[word, models.Pooling(word.get_word_embedding_dimension(), "mean")])
    else:
        model = SentenceTransformer(a.base)
        model.max_seq_length = 256
    if a.lora:
        from peft import LoraConfig, get_peft_model
        cfg = LoraConfig(r=a.lora, lora_alpha=2 * a.lora, lora_dropout=0.1, target_modules=["query", "value"])
        model[0].auto_model = get_peft_model(model[0].auto_model, cfg)
        model[0].auto_model.print_trainable_parameters()

    rows = [json.loads(x) for x in open(a.train, encoding="utf-8") if x.strip()]
    data = {"anchor": [prep(r["query"], seg) for r in rows], "positive": [prep(r["pos_text"], seg) for r in rows]}
    for i in range(a.n_neg):
        data[f"negative_{i + 1}"] = [prep(r["neg_texts"][i], seg) for r in rows]
    train_ds = Dataset.from_dict(data)

    # Bo danh gia tren dev (khop CHINH XAC ma; bo danh gia day du dung evaluate_retrieval.py sau khi huan luyen)
    P = {p["id"]: prep(p["text"], seg) for p in build_passages(load_units())}
    dev = [json.loads(x) for x in open(a.dev, encoding="utf-8") if x.strip()]
    queries = {f"q{i}": prep(r["query"], seg) for i, r in enumerate(dev)}
    rel = {f"q{i}": {r["pos"]} for i, r in enumerate(dev)}
    evaluator = InformationRetrievalEvaluator(queries, P, rel, name="dev", ndcg_at_k=[10], mrr_at_k=[10])

    args = SentenceTransformerTrainingArguments(
        output_dir=a.out, num_train_epochs=a.epochs, per_device_train_batch_size=a.batch,
        learning_rate=a.lr, warmup_ratio=0.1, fp16=torch.cuda.is_available(), seed=a.seed,
        batch_sampler=BatchSamplers.NO_DUPLICATES,          # tranh 2 mau trung van ban trong cung batch (am gia)
        eval_strategy="epoch", save_strategy="epoch", save_total_limit=1,
        load_best_model_at_end=True, metric_for_best_model="eval_dev_cosine_ndcg@10", report_to=[])
    loss = losses.MultipleNegativesRankingLoss(model)       # scale mac dinh 20 (Chuong 3, muc 3.6)
    trainer = SentenceTransformerTrainer(model=model, args=args, train_dataset=train_ds,
                                         loss=loss, evaluator=evaluator)
    t0 = time.time()
    if torch.cuda.is_available():
        torch.cuda.reset_peak_memory_stats()
    trainer.train()
    log = {"base": a.base, "lora": a.lora, "seed": a.seed, "n_train": len(rows), "phut": round((time.time() - t0) / 60, 1),
           "gpu_gb": round(torch.cuda.max_memory_allocated() / 2 ** 30, 2) if torch.cuda.is_available() else None,
           "dev": evaluator(model)}
    if a.lora:
        model[0].auto_model = model[0].auto_model.merge_and_unload()   # gop LoRA vao trong so goc de dung nhu mo hinh thuong
    model.save(a.out)
    Path(a.out, "train_log.json").write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")
    print(log)


if __name__ == "__main__":
    main()
