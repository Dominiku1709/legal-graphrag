# -*- coding: utf-8 -*-
"""corpus.py - Ham doc corpus dung chung cho ca nhom (huong dan buoc 1.2, muc 11.4).
Corpus chinh thuc = MOT file data/corpus/units.jsonl (moi don vi cua moi van ban) + data/corpus/documents.json.
    from corpus import load_corpus, load_tree
    docs, units = load_corpus()                 # {doc_id: van ban}, {id: don vi}; chi don vi con hieu luc
    cay = load_tree("L91_2025")                 # ban XEM dang cay cua mot van ban (data/xem_cay/corpus_cay.json)
"""
import json
from pathlib import Path

CORPUS = Path(__file__).resolve().parents[1] / "data" / "corpus"
XEM_CAY = Path(__file__).resolve().parents[1] / "data" / "xem_cay"


def load_corpus(only_in_force=True, levels=("khoan", "diem", "dieu")):
    docs = {d["doc_id"]: d for d in json.loads((CORPUS / "documents.json").read_text("utf-8"))}
    units = [json.loads(l) for l in open(CORPUS / "units.jsonl", encoding="utf-8")]
    if only_in_force:
        units = [u for u in units if u["status"] == "con_hieu_luc"]
    units = [u for u in units if u["level"] in levels]
    return docs, {u["id"]: u for u in units}


def load_tree(doc_id=None):
    tree = json.loads((XEM_CAY / "corpus_cay.json").read_text("utf-8"))
    if doc_id:
        return next(d for d in tree if d["doc_id"] == doc_id)
    return tree
