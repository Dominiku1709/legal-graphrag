# -*- coding: utf-8 -*-
"""
citation_check.py - Kiem tra cau tra loi co trich dan (Chuong 19, RQ3).
Voi moi cau (cau van) cua cau tra loi:
  E1 ma khong ton tai trong do thi          (nghiem trong)
  E2 ma khong nam trong ngu canh da dua LLM  (nghiem trong: LLM "nho" ra ma)
  E3 ma thuoc van ban het hieu luc           (nghiem trong)
  E4 con so (thoi han, muc phat) trong cau khong co trong doan duoc trich (nghiem trong)
  W1 cau khang dinh khong co trich dan       (canh bao)
  W2 do ho tro tu vung thap (< 0.5)          (canh bao)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from answer_gen import DISCLAIMER, REFUSAL  # noqa: E402
from ner_rules import REGEX  # noqa: E402
from text_norm import normalize_text  # noqa: E402

CITE = re.compile(r"\[([A-Za-z0-9_]+(?:\.[A-Za-z0-9]+)+)\]")
STOP = set("là và của các có được thì cho theo trong không những một này khi đối với tại hoặc từ phải bị đã sẽ".split())


def sentences(text):
    parts = re.split(r"(?<=[.!?])\s+(?=[A-ZĐÀ-Ỹ])", text.strip())
    return [p for p in parts if p.strip()]


def numbers(s):
    out = []
    for _, rx in REGEX:
        out += [normalize_text(m.group(0), lower=True) for m in rx.finditer(s)]
    return out


def support(sent, cited_texts):
    w = {x for x in re.findall(r"\w+", normalize_text(CITE.sub("", sent), lower=True)) if x not in STOP and len(x) > 1}
    t = set(re.findall(r"\w+", normalize_text(" ".join(cited_texts), lower=True)))
    return len(w & t) / len(w) if w else 1.0


def check(answer, context_ids, g, texts):
    """g: graph_api; texts: {id: text} cua moi don vi (de doi chieu noi dung)."""
    if REFUSAL in answer:
        return {"tu_choi": True, "loi": [], "canh_bao": [], "trich_dan": [], "dat": True}
    errs, warns, cited_all = [], [], []
    for i, s in enumerate(sentences(answer), start=1):
        ids = CITE.findall(s)
        cited_all += ids
        if not ids:
            if DISCLAIMER not in s and not s.lower().startswith(("theo các quy định", "tóm lại")):
                warns.append(("W1", i, "cau khong co trich dan", s[:60]))
            continue
        valid_texts = []
        for cid in ids:
            info = g.check_citation(cid)
            if not info["ton_tai"]:
                errs.append(("E1", i, cid, "ma khong ton tai"))
                continue
            if cid not in context_ids:
                errs.append(("E2", i, cid, "ma khong co trong ngu canh"))
            if info["status"] == "het_hieu_luc":
                errs.append(("E3", i, cid, "van ban het hieu luc"))
            valid_texts.append(texts.get(cid, ""))
        if valid_texts:
            cited_norm = normalize_text(" ".join(valid_texts), lower=True)
            for num in numbers(s):
                if num not in cited_norm:
                    errs.append(("E4", i, num, "con so khong co trong doan duoc trich"))
            sp = support(s, valid_texts)
            if sp < 0.5:
                warns.append(("W2", i, round(sp, 2), "ho tro tu vung thap"))
    return {"tu_choi": False, "loi": errs, "canh_bao": warns, "trich_dan": sorted(set(cited_all)), "dat": not errs}


def citation_prf(cited, gold):
    """Do chinh xac trich dan so voi can cu dap an (trung = bang hoac con chau)."""
    cov = lambda a, b: a == b or a.startswith(b + ".")
    tp_p = sum(any(cov(c, g) for g in gold) for c in cited)
    tp_r = sum(any(cov(c, g) for c in cited) for g in gold)
    p = tp_p / len(cited) if cited else 0.0
    r = tp_r / len(gold) if gold else 0.0
    return p, r
