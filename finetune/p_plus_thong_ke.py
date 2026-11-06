# -*- coding: utf-8 -*-
"""p_plus_thong_ke.py - do do P va P+ tren bo cau hoi tu nhien (docs/p_plus/ke_hoach.md muc 6, 8).

  python finetune/p_plus_thong_ke.py --tap dev [--he P P+] [--qa data/qa_tu_nhien/qa_tu_nhien.jsonl]
  -> docs/p_plus/ket_qua_<tap>.md + .json   (chi so tong hop, khong co cau hoi / cau tra loi)

Doc data/runs/e2e_<he>_tu_nhien_<tap>.jsonl (finetune/p_plus_chay.py). Don vi chinh la Y (gold theo y trong bo cau hoi):
  do_phu_y (chinh)   y trong_luat: cau tra loi co >= 1 ma thuoc gold cua y (bang hoac con chau) / so y trong_luat
  y_ngoai_luat_dung  y trong_luat = false: cau tra loi tu choi, hoac co cau KHONG ma noi "không quy định / không có quy định /
                     không đề cập" (dinh nghia chung cho P va P+, vi so y cua P+ khong trung so y cua bo cau hoi)
  tu_choi_nham       cau K1-K5 co >= 1 y trong_luat ma bi tu choi toan bo;  tu_choi_dung: cau K6 bi tu choi
  con_loi_E          ban cuoi con loi E1-E8;  trich dan P/R so voi hop gold cua moi y;  do phu ngu canh (moi gold)
  thoi gian TB, p95; token vao/ra TB;  P+: ke hoach du phong, so lan goi LLM, bi cat max_tokens
So sanh P+ - P: do phu y theo cau, bootstrap ghep cap 2.000 lan seed 42 (so_cap cua ch21_thong_ke); tu choi nham: McNemar chinh xac.
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "finetune"))
from ch21_thong_ke import mcnemar, p95, so_cap, tb  # noqa: E402
from citation_check import citation_prf, ma_trich, sentences  # noqa: E402
from evaluate_retrieval import covers  # noqa: E402

RUNS = ROOT / "data" / "runs"
QA_MAC_DINH = ROOT / "data" / "qa_tu_nhien" / "qa_tu_nhien.jsonl"
OUT = ROOT / "docs" / "p_plus"
KHONG_QUY_DINH = re.compile(r"không (có )?quy định|không đề cập")


def phu(ids, gold):
    return any(covers(c, g) for c in ids for g in gold)


def noi_ngoai_luat(r):
    if r["refused"]:
        return True
    return any(KHONG_QUY_DINH.search(s.lower()) and not ma_trich(s) for s in sentences(r["answer"]))


def theo_cau(r):
    """Do do cua mot cau (dong ket qua co truong y tu bo cau hoi)."""
    y_in = [y for y in r["y"] if y["trong_luat"]]
    y_out = [y for y in r["y"] if not y["trong_luat"]]
    gold = sorted({g for y in r["y"] for g in y["gold"]})
    ctx = [c["id"] for c in r["context"]]
    p, rc = citation_prf(r["cited"], gold) if gold else (None, None)
    n_phu = sum(phu(r["cited"], y["gold"]) for y in y_in)
    ngoai = noi_ngoai_luat(r) if y_out else None
    return {"n_y_in": len(y_in), "n_y_phu": n_phu, "do_phu_y": n_phu / len(y_in) if y_in else None,
            "n_y_out": len(y_out), "n_y_out_dung": len(y_out) if ngoai else 0,
            "tu_choi_nham": bool(y_in) and r["kieu"] != "K6" and r["refused"],
            "tu_choi_dung": r["refused"] if r["kieu"] == "K6" else None,
            "con_loi_E": bool(r["loi"]), "cite_p": p, "cite_r": rc,
            "do_phu_ngu_canh": sum(any(covers(c, g) for c in ctx) for g in gold) / len(gold) if gold else None,
            "giay": r["ms"] / 1000, "in_tok": (r.get("usage") or {}).get("in_tok"), "out_tok": (r.get("usage") or {}).get("out_tok")}


def tom_tat(R):
    M = {q: theo_cau(r) for q, r in R.items()}
    v = list(M.values())
    n_in, n_out = sum(m["n_y_in"] for m in v), sum(m["n_y_out"] for m in v)
    k6 = [m["tu_choi_dung"] for m in v if m["tu_choi_dung"] is not None]
    pp = [r.get("p_plus") or {} for r in R.values()]
    return M, {
        "so_cau": len(v), "so_y_trong_luat": n_in, "so_y_ngoai_luat": n_out,
        "do_phu_y": round(sum(m["n_y_phu"] for m in v) / n_in, 4) if n_in else None,
        "y_ngoai_luat_dung": round(sum(m["n_y_out_dung"] for m in v) / n_out, 4) if n_out else None,
        "tu_choi_nham": sum(m["tu_choi_nham"] for m in v), "tu_choi_dung": f"{sum(k6)}/{len(k6)}",
        "con_loi_E": sum(m["con_loi_E"] for m in v),
        "trich_dan_P": tb([m["cite_p"] for m in v]), "trich_dan_R": tb([m["cite_r"] for m in v]),
        "do_phu_ngu_canh": tb([m["do_phu_ngu_canh"] for m in v]),
        "giay_tb": tb([m["giay"] for m in v]), "giay_p95": p95([m["giay"] for m in v]),
        "in_tok_tb": tb([m["in_tok"] for m in v]), "out_tok_tb": tb([m["out_tok"] for m in v]),
        "ke_hoach_du_phong": sum(bool(x.get("ke_hoach_du_phong")) for x in pp),
        "so_lan_goi_llm_tb": tb([x.get("so_lan_goi_llm") for x in pp]),
        "bi_cat_max_tokens": sum(bool(x.get("bi_cat_max_tokens")) for x in pp)}


def doc(he, tap, runs):
    p = Path(runs) / f"e2e_{he}_tu_nhien_{tap}.jsonl"
    return ({json.loads(x)["qid"]: json.loads(x) for x in open(p, encoding="utf-8") if x.strip()}, p) if p.exists() else (None, p)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--tap", choices=("dev", "test"), required=True)
    ap.add_argument("--he", nargs="+", default=["P", "P+"])
    ap.add_argument("--qa", default=str(QA_MAC_DINH))
    ap.add_argument("--runs", default=str(RUNS))
    ap.add_argument("--ra", default=None, help="duong dan khong duoi (mac dinh docs/p_plus/ket_qua_<tap>)")
    a = ap.parse_args(argv)
    qa = {q["qid"]: q for q in (json.loads(x) for x in open(a.qa, encoding="utf-8") if x.strip()) if q.get("tap") == a.tap}
    kq, M, nguon = {"tap": a.tap, "he": a.he, "so_cau_bo": len(qa), "tom_tat": {}}, {}, {}
    for h in a.he:
        R, p = doc(h, a.tap, a.runs)
        if R is None:
            sys.exit(f"DUNG: khong co {p}")
        if set(R) != set(qa):
            sys.exit(f"DUNG: {p.name} co {len(R)} cau, bo cau hoi tap {a.tap} co {len(qa)} cau (khac qid).")
        M[h], kq["tom_tat"][h] = tom_tat(R)
        nguon[h] = {"file": p.name, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
    kq["nguon"] = nguon
    if {"P", "P+"} <= set(a.he):
        qs = sorted(qa)
        kq["so_sanh"] = {"do_phu_y_theo_cau": so_cap(M["P+"], M["P"], "do_phu_y", qs)}
        b = sum(M["P+"][q]["tu_choi_nham"] and not M["P"][q]["tu_choi_nham"] for q in qs)
        c = sum(M["P"][q]["tu_choi_nham"] and not M["P+"][q]["tu_choi_nham"] for q in qs)
        kq["so_sanh"]["tu_choi_nham_mcnemar"] = {"chi_P_plus": b, "chi_P": c, "p_hai_phia": mcnemar(b, c)}
        kq["so_sanh"]["y_phu_them"] = sum(M["P+"][q]["n_y_phu"] - M["P"][q]["n_y_phu"] for q in qs)
    ra = Path(a.ra) if a.ra else OUT / f"ket_qua_{a.tap}"
    ra.parent.mkdir(parents=True, exist_ok=True)
    ra.with_suffix(".json").write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding="utf-8")
    g = lambda x: "–" if x is None else str(x).replace(".", ",")
    chi_so = list(next(iter(kq["tom_tat"].values())))
    L = [f"# Kết quả P+ – bộ câu hỏi tự nhiên, tập {a.tap} (sinh bởi finetune/p_plus_thong_ke.py)", "",
         "Nguồn: " + "; ".join(f"`{v['file']}` (sha256 {v['sha256'][:12]})" for v in nguon.values())
         + f". Bộ câu hỏi: `{Path(a.qa).name}`, {len(qa)} câu tập {a.tap}.", "",
         "| Chỉ số | " + " | ".join(a.he) + " |", "|---|" + "---|" * len(a.he)]
    L += [f"| {k} | " + " | ".join(g(kq["tom_tat"][h][k]) for h in a.he) + " |" for k in chi_so]
    if "so_sanh" in kq:
        s, m = kq["so_sanh"]["do_phu_y_theo_cau"], kq["so_sanh"]["tu_choi_nham_mcnemar"]
        L += ["", "## P+ so với P", ""]
        if s:
            L.append(f"- Độ phủ ý theo câu, P+ − P: {g(s['chenh'])}, KTC 95% {s['ktc95_chenh']}, p một phía {g(s['p_mot_phia'])}, "
                     f"thắng/thua/hòa {s['thang']}/{s['thua']}/{s['hoa']} (n = {s['n']} câu, bootstrap 2.000 lần, seed 42).")
        L.append(f"- Số ý phủ thêm (P+ − P, cộng trên mọi câu): {kq['so_sanh']['y_phu_them']}.")
        L.append(f"- Từ chối nhầm: chỉ P+ {m['chi_P_plus']}, chỉ P {m['chi_P']}; McNemar chính xác p = {g(m['p_hai_phia'])}.")
    L += ["", "Ghi chú: p một phía = tỉ lệ lần bootstrap P+ KHÔNG hơn P (như Ch.21). Cỡ mẫu nhỏ: chỉ báo KTC, không kết luận mạnh "
          "(ke_hoach.md mục 8). \"Ý ngoài luật nói đúng\": câu trả lời từ chối, hoặc có câu không kèm mã nói \"không quy định / "
          "không đề cập\"."]
    ra.with_suffix(".md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    return kq


if __name__ == "__main__":
    main()
