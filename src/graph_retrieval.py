# -*- coding: utf-8 -*-
"""
graph_retrieval.py - Truy hoi co mo rong theo do thi (GraphRAG) (Chuong 18).
  1. Hat giong: top-k cua truy hoi tang 1 (BM25 / bi-encoder / RRF) + don vi nguoi dung nhac thang (Ch.17)
  2. Mo rong: tu moi hat giong trong top-s, di theo THAM_CHIEU (va QUY_DINH_CHI_TIET) 1 buoc;
     neu dich la Dieu khong co noi dung rieng (vd "Điều 19") thi lay cac Khoan cua no
  3. Hop nhat: RRF(danh sach tang 1, danh sach mo rong) - don vi mo rong xep theo hang cua hat giong sinh ra no
  4. Loc hieu luc
Moi don vi mo rong mang "ly_do" (hat giong nao, di qua canh nao, cum chu goc) de Chuong 19 giai thich.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from retrievers import rrf  # noqa: E402

DEFAULT = {"k_first": 50, "n_seed": 5, "loai": ("THAM_CHIEU", "QUY_DINH_CHI_TIET"), "chieu_vao": False,
           "rrf_k": 60, "top": 50, "only_valid": True}


def expand(seeds, g, passage_ids, cfg):
    """Tra ve list (id, ly_do) theo thu tu hat giong."""
    out, seen = [], set(seeds)
    for s in seeds:
        targets = [(t, "ra") for t in g.refs(s, "out", cfg["loai"])]
        if cfg["chieu_vao"]:
            targets += [(t, "vao") for t in g.refs(s, "in", cfg["loai"])]
        for t, chieu in targets:
            units = [t] if t in passage_ids else sorted(u for u in passage_ids if u.startswith(t + ".") and u.count(".") == t.count(".") + 1)
            for u in units:
                if u not in seen:
                    seen.add(u)
                    out.append((u, {"hat_giong": s, "chieu": chieu, "qua": t}))
    return out


def graph_retrieve(question, first_stage, g, passage_ids, status=None, refs=(), cfg=None):
    """first_stage: ham q -> [(id, diem)]; g: graph_api (NxGraph/Neo4jGraph); passage_ids: set ma passage.
    status: {id: trang_thai} de loc hieu luc; refs: ma nguoi dung nhac thang (Chuong 17)."""
    cfg = {**DEFAULT, **(cfg or {})}
    first = [(d, s) for d, s in first_stage(question, cfg["k_first"])]
    direct = [r for r in refs if r in passage_ids]
    seeds = direct + [d for d, _ in first if d not in direct][: cfg["n_seed"]]
    ex = expand(seeds, g, passage_ids, cfg)
    lists = [first, [(u, 0.0) for u, _ in ex]]
    if direct:
        lists.insert(0, [(r, 1.0) for r in direct])
    fused = rrf(lists, k=cfg["rrf_k"], top=cfg["top"] * 2)
    why = {u: r for u, r in ex}
    out = []
    for d, sc in fused:
        if cfg["only_valid"] and status and status.get(d) == "het_hieu_luc":
            continue
        out.append({"id": d, "diem": sc, "ly_do": why.get(d)})
        if len(out) == cfg["top"]:
            break
    return out


def build_context(question, first_stage, g, passage_ids, status=None, refs=(), m=5, e=3, n_seed=3, cfg=None):
    """Che do 'dinh kem' (khuyen nghi): GIU NGUYEN thu hang tang 1 cho m passage dau, roi DINH KEM toi da e
    passage mo rong tu n_seed hat giong dau. Tong ngan sach ngu canh = m + e passage.
    Tra ve list {id, nguon: 'tang1'|'do_thi', ly_do}."""
    cfg = {**DEFAULT, **(cfg or {})}
    first = [d for d, _ in first_stage(question, cfg["k_first"])
             if not (status and cfg["only_valid"] and status.get(d) == "het_hieu_luc")]
    direct = [r for r in refs if r in passage_ids]
    top = (direct + [d for d in first if d not in direct])[:m]
    ex = [(u, r) for u, r in expand(top[:n_seed], g, passage_ids, cfg)
          if u not in top and not (status and cfg["only_valid"] and status.get(u) == "het_hieu_luc")][:e]
    return [{"id": d, "nguon": "tang1", "ly_do": None} for d in top] + \
           [{"id": u, "nguon": "do_thi", "ly_do": r} for u, r in ex]
