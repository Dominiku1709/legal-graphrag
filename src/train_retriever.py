# -*- coding: utf-8 -*-
"""
train_retriever.py - Fine-tune bi-encoder (PhoBERT hoac mo hinh co san) bang hoc tuong phan (Chuong 15).
CHAY TREN COLAB CO GPU. Ma nay CHUA duoc chay thu trong tai lieu (khong co GPU/mang toi Hugging Face).
Vi du:
  python src/train_retriever.py --base vinai/phobert-base --train data/train/train_pairs_hn.jsonl \
      --dev data/train/dev_pairs.jsonl --out /content/drive/MyDrive/legal-graphrag/models/ret-full-s42 --seed 42
  python src/train_retriever.py ... --lora 8          # LoRA hang 8 thay cho fine-tune toan bo

Ban goc: tai lieu Chuong 15 (giu nguyen mo hinh, loss, tham so, cach chon checkpoint). THICH NGHI 10/10/2026:
  [T1] Ghi 1 dong vao experiments/experiments.csv sau moi lan chay (nhiem vu 15.2: "moi lan chay co mot dong").
  [T2] train_log.json them so tham so duoc huan luyen va dung luong checkpoint (bang phu "Chi phi" muc 15.4).
  [T3] Xoa thu muc checkpoint-* trung gian sau khi luu mo hinh tot nhat (moi thu muc ~1,5 GB, Kaggle gioi han o dia).
  [T4] --nguoi: ten nguoi chay (ghi vao experiments.csv).
  [T5] Sua loi tuong thich: tu sentence-transformers v6, model[0].auto_model chi doc (property) nen dong gan
       "model[0].auto_model = get_peft_model(...)" cua ban goc bao loi; dung ham dat_hf() cho moi phien ban.
  [T6] Voi LoRA, Trainer KHONG nap lai duoc checkpoint tot nhat ("Could not load the best model", do khoa trong so cua
       mo hinh boc PEFT khac mo hinh thuong) va lang le dung epoch cuoi. Nay: giu trong so LoRA tot nhat theo
       nDCG@10 dev trong bo nho (callback), nap lai truoc khi gop -> cung quy tac chon checkpoint nhu muc 15.2.
  [T7] 11/10: --wandb: ghi duong loss va diem dev tung epoch len Weights & Biases (nhom yeu cau). Mac dinh TAT,
       khong doi cach train. Can bien moi truong WANDB_API_KEY (Kaggle Secrets), khong ghi khoa vao code.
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
ROOT = Path(__file__).resolve().parents[1]
from passages import build_passages, load_units  # noqa: E402
from text_norm import normalize_text, segment  # noqa: E402


def dat_hf(mod, m):
    """[T5] gan mo hinh HF ben trong module Transformer (v3-v5: thuoc tinh auto_model; v6+: thuoc tinh model)."""
    if isinstance(getattr(type(mod), "auto_model", None), property):
        mod.model = m
    else:
        mod.auto_model = m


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
    ap.add_argument("--nguoi", default="")
    ap.add_argument("--wandb", action="store_true", help="[T7] ghi len Weights & Biases (can WANDB_API_KEY)")
    ap.add_argument("--wandb_project", default="legal-graphrag")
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
        dat_hf(model[0], get_peft_model(model[0].auto_model, cfg))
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
        eval_strategy="epoch", save_strategy="no" if a.lora else "epoch", save_total_limit=1,
        load_best_model_at_end=not a.lora, metric_for_best_model="eval_dev_cosine_ndcg@10",
        report_to=["wandb"] if a.wandb else [], run_name=Path(a.out).name, logging_steps=20)
    loss = losses.MultipleNegativesRankingLoss(model)       # scale mac dinh 20 (Chuong 3, muc 3.6)
    callbacks = []
    best = {"ndcg": -1.0, "state": None, "epoch": None}
    if a.lora:                                               # [T6]
        from peft import get_peft_model_state_dict, set_peft_model_state_dict
        from transformers import TrainerCallback

        class GiuLoraTotNhat(TrainerCallback):
            def on_evaluate(self, args_, state, control, metrics=None, **kw):
                v = (metrics or {}).get("eval_dev_cosine_ndcg@10")
                if v is not None and v > best["ndcg"]:
                    best.update(ndcg=v, epoch=state.epoch, state={k: t.detach().clone().cpu() for k, t in
                                                                  get_peft_model_state_dict(model[0].auto_model).items()})
        callbacks.append(GiuLoraTotNhat())
    if a.wandb:                                              # [T7]
        import os
        import wandb
        if not os.environ.get("WANDB_API_KEY") and not os.environ.get("WANDB_MODE") == "offline":
            raise SystemExit("--wandb can WANDB_API_KEY (Kaggle: Add-ons > Secrets). Khong dan khoa vao code.")
        wandb.init(project=a.wandb_project, name=Path(a.out).name, group=Path(a.out).name.rsplit("-s", 1)[0],
                   job_type="train", id=os.environ.get("WANDB_RUN_ID"), resume="allow",
                   config={"base": a.base, "lora": a.lora, "seed": a.seed, "n_neg": a.n_neg, "lr": a.lr, "epochs": a.epochs,
                           "batch": a.batch, "train": Path(a.train).name, "dev": Path(a.dev).name, "nguoi": a.nguoi})
    trainer = SentenceTransformerTrainer(model=model, args=args, train_dataset=train_ds,
                                         loss=loss, evaluator=evaluator, callbacks=callbacks)
    t0 = time.time()
    if torch.cuda.is_available():
        torch.cuda.reset_peak_memory_stats()
    trainer.train()
    if a.lora and best["state"] is not None:                # [T6] nap lai LoRA cua epoch tot nhat tren dev
        set_peft_model_state_dict(model[0].auto_model, best["state"])
        print(f"LoRA: dung trong so epoch {best['epoch']} (nDCG@10 dev = {best['ndcg']:.4f})")
    n_hl = sum(p.numel() for p in model.parameters() if p.requires_grad)
    log = {"base": a.base, "lora": a.lora, "seed": a.seed, "n_train": len(rows), "n_neg": a.n_neg, "lr": a.lr,
           "epochs": a.epochs, "batch": a.batch, "train": Path(a.train).name, "phut": round((time.time() - t0) / 60, 1),
           "gpu_gb": round(torch.cuda.max_memory_allocated() / 2 ** 30, 2) if torch.cuda.is_available() else None,
           "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu",
           "tham_so_huan_luyen": n_hl, "tham_so_tong": sum(p.numel() for p in model.parameters()),
           "dev": evaluator(model)}
    if a.lora:
        dat_hf(model[0], model[0].auto_model.merge_and_unload())   # gop LoRA vao trong so goc de dung nhu mo hinh thuong
    model.save(a.out)
    import shutil
    for c in Path(a.out).glob("checkpoint-*"):
        shutil.rmtree(c, ignore_errors=True)
    log["dung_luong_mb"] = round(sum(f.stat().st_size for f in Path(a.out).rglob("*") if f.is_file()) / 2 ** 20)
    Path(a.out, "train_log.json").write_text(json.dumps(log, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print(log)
    if a.wandb:                                              # [T7] tom tat cuoi lan chay
        import wandb
        wandb.summary.update({k: v for k, v in log.items() if k != "dev"} | {f"final/{k}": v for k, v in log["dev"].items()})
        wandb.finish()
    exp = ROOT / "experiments" / "experiments.csv"
    if exp.exists():
        import csv
        from datetime import date
        nd = next((v for k, v in log["dev"].items() if k.endswith("ndcg@10")), "")
        mrr = next((v for k, v in log["dev"].items() if k.endswith("mrr@10")), "")
        with open(exp, "a", encoding="utf-8", newline="") as f:
            csv.writer(f).writerow([str(date.today()), a.nguoi, Path(a.out).name, "15", "corpus-v1.0", a.base,
                                    f"lora={a.lora} n_neg={a.n_neg} ep={a.epochs} bs={a.batch} lr={a.lr} seed={a.seed}",
                                    f"{Path(a.train).name} ({len(rows)} cap)", f"{Path(a.dev).name} (dev cap, chon checkpoint)",
                                    "", f"{mrr:.4f}" if mrr != "" else "", f"{nd:.4f}" if nd != "" else "",
                                    f"{log['phut']} phut, {log['gpu']}, {log['gpu_gb']} GB", ""])


if __name__ == "__main__":
    main()
