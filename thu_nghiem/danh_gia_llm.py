# -*- coding: utf-8 -*-
"""
danh_gia_llm.py - Tong hop ket qua chay_llm.py thanh bang so sanh B0 / B1 / P-đồ thị / P cho tung LLM (Chuong 21).

Do (tren cau TRONG pham vi, khong tinh cau bi tu choi tru khi noi ro):
  trich_dan_P / trich_dan_R : do chinh xac / do phu ma trich dan so voi can cu dap an (khop = bang hoac con chau;
                              trich dung can cu bo tro cung tinh la dung khi do P)
  so_dung                   : ty le con so trong dap an mau (thoi han, muc phat...) xuat hien dung trong cau tra loi
  ma_bia (E1)               : ty le ma trich dan KHONG TON TAI tren tong so ma da trich
  co_loi_kiem_chung         : ty le cau tra loi co it nhat 1 loi E1-E7 (= "ao giac phat hien duoc tu dong")
  W1                        : ty le cau tra loi co cau khang dinh khong trich dan
  tu_choi_nham / tu_choi_dung : tu choi cau trong pham vi / tu choi cau ngoai pham vi
  "P (nháp đầu)"            : ban nhap dau tien cua P TRUOC kiem tra - cho thay bo kiem tra da chan bao nhieu
KTC 95% bang bootstrap theo cau (2.000 lan). McNemar (chinh xac, nhi thuc) cho cap cau hinh tren co_loi_kiem_chung.

Chay: python thu_nghiem/danh_gia_llm.py [--runs data/runs/llm] [--out thu_nghiem/ket_qua/llm_ket_qua.md]
"""
import argparse
import json
import random
import sys
from collections import defaultdict
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from citation_check import CITE, numbers  # noqa: E402

ORDER = ["B0", "B1", "P-đồ thị", "P (nháp đầu)", "P"]


def cov(a, b):
    return a == b or a.startswith(b + ".")


def row_metrics(r, use_first=False):
    ans = r["first"]["answer"] if use_first else r["answer"]
    rep = r["first"]["check"] if use_first else r["check"]
    cited = sorted(set(CITE.findall(ans)))
    inscope = bool(r["gold"])
    refused = rep.get("tu_choi", False)
    m = {"qid": r["qid"], "inscope": inscope, "refused": refused}
    if not inscope or refused:
        return m
    ok = r["gold"] + r["support"]
    m["cite_p"] = sum(any(cov(c, g) for g in ok) for c in cited) / len(cited) if cited else 0.0
    m["cite_r"] = sum(any(cov(c, g) for c in cited) for g in r["gold"]) / len(r["gold"])
    codes = [e[0] for e in rep["loi"]]
    m["n_cite"] = len(cited)
    m["n_e1"] = codes.count("E1")
    m["loi"] = float(bool(codes))
    for c in ("E1", "E2", "E4", "E5"):
        m[c] = float(c in codes)
    m["W1"] = float(any(w[0] == "W1" for w in rep["canh_bao"]))
    gnum = {v for v, _ in numbers(r["gold_answer"])}
    if gnum:
        have = {v for v, _ in numbers(ans)}
        m["so_dung"] = len(gnum & have) / len(gnum)
    return m


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def boot(vals, n=2000, seed=0):
    vals = [v for v in vals if v is not None]
    if len(vals) < 2:
        return (None, None)
    rnd = random.Random(seed)
    ms = sorted(sum(rnd.choice(vals) for _ in vals) / len(vals) for _ in range(n))
    return ms[int(0.025 * n)], ms[int(0.975 * n) - 1]


def mcnemar(a, b):
    """a, b: {qid: 0/1}. p hai phia chinh xac tren cac cap bat dong."""
    q = sorted(set(a) & set(b))
    n01 = sum(1 for k in q if a[k] == 0 and b[k] == 1)
    n10 = sum(1 for k in q if a[k] == 1 and b[k] == 0)
    n = n01 + n10
    if n == 0:
        return n01, n10, 1.0
    p = sum(comb(n, i) for i in range(0, min(n01, n10) + 1)) / 2 ** n * 2
    return n01, n10, min(1.0, p)


def fmt(x, ci=None, pct=True):
    if x is None:
        return "—"
    s = f"{x:.1%}" if pct else f"{x:.3f}"
    if ci and ci[0] is not None:
        s += f" [{ci[0]:.0%}; {ci[1]:.0%}]" if pct else f" [{ci[0]:.2f}; {ci[1]:.2f}]"
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default=str(ROOT / "data" / "runs" / "llm"))
    ap.add_argument("--out", default=str(ROOT / "thu_nghiem" / "ket_qua" / "llm_ket_qua.md"))
    ap.add_argument("--tieu-de", default="Kết quả đầu–cuối: 2 baseline và hệ đề xuất")
    a = ap.parse_args()
    data = defaultdict(list)
    for f in sorted(Path(a.runs).glob("*.jsonl")):
        for line in f.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            data[(r["model"], r["cau_hinh"])].append(r)
    models = sorted({m for m, _ in data})
    md = [f"# {a.tieu_de}", "", f"Nguồn: `{Path(a.runs).relative_to(ROOT) if Path(a.runs).is_relative_to(ROOT) else a.runs}`. "
          "Khoảng tin cậy 95% bootstrap theo câu. Các độ đo tính trên câu trong phạm vi và không bị từ chối, trừ hai cột từ chối.", ""]
    per = {}
    for model in models:
        md += [f"## Mô hình: `{model}`", "",
               "| Cấu hình | Số câu | Trích dẫn P | Trích dẫn R | Con số đúng | Mã bịa (E1)/mã | Có lỗi kiểm chứng (E1–E7) | "
               "Câu không trích (W1) | Từ chối nhầm | Từ chối đúng | Token vào/ra TB | Sinh lại / dự phòng |",
               "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for cfg in ORDER:
            src = data.get((model, "P" if cfg == "P (nháp đầu)" else cfg))
            if not src:
                continue
            ms = [row_metrics(r, use_first=(cfg == "P (nháp đầu)")) for r in src]
            per[(model, cfg)] = {m["qid"]: m for m in ms}
            ins = [m for m in ms if m["inscope"] and not m["refused"]]
            e1 = sum(m["n_e1"] for m in ins) / max(1, sum(m["n_cite"] for m in ins))
            tin = mean([r["in_tok"] for r in src])
            tout = mean([r["out_tok"] for r in src])
            regen = mean([float(r["tries"] > 1) for r in src])
            fb = mean([float(r["fallback"]) for r in src])
            md.append(
                f"| {cfg} | {len(src)} | {fmt(mean([m['cite_p'] for m in ins]), boot([m['cite_p'] for m in ins]), False)} | "
                f"{fmt(mean([m['cite_r'] for m in ins]), boot([m['cite_r'] for m in ins]), False)} | "
                f"{fmt(mean([m.get('so_dung') for m in ins]))} | {fmt(e1)} | "
                f"{fmt(mean([m['loi'] for m in ins]), boot([m['loi'] for m in ins]))} | {fmt(mean([m['W1'] for m in ins]))} | "
                f"{fmt(mean([float(m['refused']) for m in ms if m['inscope']]))} | "
                f"{fmt(mean([float(m['refused']) for m in ms if not m['inscope']]))} | "
                f"{tin:,.0f} / {tout:,.0f} | {fmt(regen)} / {fmt(fb)} |" if cfg != "P (nháp đầu)" else
                f"| {cfg} | {len(src)} | {fmt(mean([m['cite_p'] for m in ins]), None, False)} | "
                f"{fmt(mean([m['cite_r'] for m in ins]), None, False)} | {fmt(mean([m.get('so_dung') for m in ins]))} | "
                f"{fmt(e1)} | {fmt(mean([m['loi'] for m in ins]), boot([m['loi'] for m in ins]))} | "
                f"{fmt(mean([m['W1'] for m in ins]))} | — | — | — | — |")
        pairs = [("B1", "B0"), ("P", "B1"), ("P", "P-đồ thị"), ("P", "P (nháp đầu)")]
        lines = []
        for x, y in pairs:
            if (model, x) in per and (model, y) in per:
                A = {k: v["loi"] for k, v in per[(model, x)].items() if "loi" in v}
                B = {k: v["loi"] for k, v in per[(model, y)].items() if "loi" in v}
                n01, n10, p = mcnemar(A, B)
                lines.append(f"| {x} so với {y} | {n10} | {n01} | {p:.3f} |")
        if lines:
            md += ["", "McNemar trên \"có lỗi kiểm chứng\" (cặp câu cùng được trả lời):", "",
                   "| So sánh | Chỉ vế trái có lỗi | Chỉ vế phải có lỗi | p (hai phía) |", "|---|---|---|---|"] + lines
        md.append("")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
