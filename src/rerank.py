# -*- coding: utf-8 -*-
"""rerank.py - Sap xep lai top-k cua retriever bang cross-encoder (Chuong 16). CHUA chay thu trong tai lieu."""
import sys
import time
from pathlib import Path

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

sys.path.insert(0, str(Path(__file__).resolve().parent))
from text_norm import normalize_text, segment  # noqa: E402


class Reranker:
    def __init__(self, path, device=None, batch=32):
        self.tok = AutoTokenizer.from_pretrained(path)
        self.m = AutoModelForSequenceClassification.from_pretrained(path).eval()
        self.dev = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.m.to(self.dev)
        self.batch = batch

    @torch.no_grad()
    def rerank(self, query, candidates, texts, top=10):
        """candidates: [id, ...]; texts: {id: text}. Tra ve [(id, diem)] da sap xep, va thoi gian (ms)."""
        t0 = time.perf_counter()
        q = segment(normalize_text(query))
        scores = []
        for i in range(0, len(candidates), self.batch):
            ids = candidates[i:i + self.batch]
            enc = self.tok([q] * len(ids), [segment(normalize_text(texts[c])) for c in ids], truncation="only_second",
                           max_length=256, padding=True, return_tensors="pt").to(self.dev)
            scores += self.m(**enc).logits.squeeze(-1).tolist()
        ranked = sorted(zip(candidates, scores), key=lambda x: -x[1])[:top]
        return ranked, (time.perf_counter() - t0) * 1000
