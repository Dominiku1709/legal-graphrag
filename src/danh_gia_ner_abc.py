# -*- coding: utf-8 -*-
"""danh_gia_ner_abc.py - Dong thuan gan doi va bang so sanh A/B/C (Chuong 11, nhiem vu 11.1 kiem tra cheo, 11.4).

  dong_thuan : python src/danh_gia_ner_abc.py dong_thuan
               phieu B nguoi 1 vs nguoi 2 (36 don vi, khong goi y) -> F1 dong thuan theo nhan (muc thuc the, khop dung
               vi tri + nhan) + phieu hoa giai docs/ch11/phieu/phieu_B_hoa_giai.xlsx (chi cac dong khac nhau).
  gop_gold   : python src/danh_gia_ner_abc.py gop_gold
               phieu A (84) + phieu B da hoa giai (36) -> data/ner/gold_van_ban.json; phieu C -> data/ner/gold_cau_hoi.json
  bang       : python src/danh_gia_ner_abc.py bang
               A = data/ner/thi_nghiem/pred_A.jsonl; B, C = finetune/ket_qua/ch11/pred_{B|C}-s{42,43,44}.jsonl
               -> docs/ch11/ket_qua_abc.{md,json}: P/R/F1 theo nhan tren gold van ban (va rieng 36 don vi khong goi y)
               va gold cau hoi; B, C bao cao trung binh +- do lech chuan qua 3 seed.
Gold chi do NGUOI gan (Bac, Minh/Phuc). Script khong tu sinh nhan gold.
"""
import json
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "docs/ch11"))
from eval_ner import find_nth, prf  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PH = ROOT / "docs/ch11/phieu"
NHAN = ["CHU_THE", "CO_QUAN", "KHAI_NIEM", "THOI_HAN", "MUC_PHAT"]
SEEDS = (42, 43, 44)


def doc_phieu(path):
    from doc_phieu import doc
    g, loi, chua = doc(path)
    if loi or chua:
        raise SystemExit(f"{path.name}: {len(loi)} loi, {len(chua)} dong chua dien -> sua phieu truoc.\n" + "\n".join(loi[:20]))
    return g


def spans(gold_ent, text):
    out = set()
    for lab, s, n in gold_ent:
        i = find_nth(text, s, n)
        out.add((i, i + len(s), lab))
    return out


def texts():
    return {json.loads(x)["id"]: json.loads(x)["text"] for x in open(ROOT / "data/ner/thi_nghiem/du_doan_vao.jsonl", encoding="utf-8")}


def dem(G, P, ids):
    s = defaultdict(lambda: [0, 0, 0])
    for u in ids:
        g, p = G[u], P.get(u, set())
        for x in g & p:
            s[x[2]][0] += 1
        for x in p - g:
            s[x[2]][1] += 1
        for x in g - p:
            s[x[2]][2] += 1
    kq = {l: dict(zip(("P", "R", "F1"), prf(*s[l])), n_gold=s[l][0] + s[l][2]) for l in NHAN}
    tong = [sum(s[l][i] for l in s) for i in range(3)]
    kq["TONG_micro"] = dict(zip(("P", "R", "F1"), prf(*tong)), n_gold=tong[0] + tong[2])
    return kq


def cmd_dong_thuan():
    from openpyxl import Workbook
    T = texts()
    a = doc_phieu(PH / "phieu_B_gan_doi_nguoi1_Bac_36_don_vi.xlsx")
    b = doc_phieu(PH / "phieu_B_gan_doi_nguoi2_36_don_vi.xlsx")
    ids = sorted(set(a) & set(b))
    A = {u: spans(a[u], T[u]) for u in ids}
    B = {u: spans(b[u], T[u]) for u in ids}
    kq = dem(A, B, ids)          # nguoi 1 lam "gold", nguoi 2 lam "du doan": F1 doi xung
    wb = Workbook()
    ws = wb.active
    ws.title = "GanNhan"
    ws.append(["id", "noi_dung", "nguoi1", "nguoi2", "gan_nhan", "ghi_chu"])
    khac = 0
    for u in ids:
        if A[u] != B[u]:
            khac += 1
            f = lambda S: "\n".join(f"{l} | {T[u][s:e]}" for s, e, l in sorted(S)) or "KHONG"  # noqa: E731
            ws.append([u, T[u], f(A[u]), f(B[u]), "", "Hai nguoi thong nhat roi ghi vao cot gan_nhan"])
    wb.save(PH / "phieu_B_hoa_giai.xlsx")
    ra = {"so_don_vi": len(ids), "don_vi_khac_nhau": khac, "F1_dong_thuan": kq}
    (ROOT / "docs/ch11/dong_thuan_gan_doi.json").write_text(json.dumps(ra, ensure_ascii=False, indent=1), encoding="utf-8")
    for l, v in kq.items():
        print(f"{l:11s} F1 {v['F1']:.3f}  (n nguoi1 {v['n_gold']})")
    print(f"{khac}/{len(ids)} don vi khac nhau -> {PH / 'phieu_B_hoa_giai.xlsx'}")


def cmd_gop_gold():
    T = texts()
    a = doc_phieu(PH / "phieu_A_Bac_sua_goi_y_84_don_vi.xlsx")
    hg = doc_phieu(PH / "phieu_B_hoa_giai.xlsx")
    n1 = doc_phieu(PH / "phieu_B_gan_doi_nguoi1_Bac_36_don_vi.xlsx")
    b = {u: hg.get(u, n1[u]) for u in n1}     # don vi khong khac nhau: lay ban nguoi 1 (= nguoi 2)
    gvb = {**a, **b, "_ghi_chu": "84 don vi phieu A (co goi y quy tac) + 36 don vi phieu B (gan doi, da hoa giai)",
           "_khong_goi_y": sorted(b)}
    c = doc_phieu(PH / "phieu_C_cau_hoi_test_100_cau.xlsx")
    for g in (gvb, c):
        for u, v in g.items():
            if not u.startswith("_"):
                spans(v, T[u])               # kiem tra vi tri
    json.dump(gvb, open(ROOT / "data/ner/gold_van_ban.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(c, open(ROOT / "data/ner/gold_cau_hoi.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"gold van ban {len(a) + len(b)} don vi; gold cau hoi {len(c)} cau")


def doc_pred(path):
    return {json.loads(x)["id"]: {(e["start"], e["end"], e["label"]) for e in json.loads(x)["entities"]}
            for x in open(path, encoding="utf-8")}


def cmd_bang():
    T = texts()
    gvb = json.load(open(ROOT / "data/ner/gold_van_ban.json", encoding="utf-8"))
    gch = json.load(open(ROOT / "data/ner/gold_cau_hoi.json", encoding="utf-8"))
    tap = {"van_ban": ({u: spans(v, T[u]) for u, v in gvb.items() if not u.startswith("_")}, None),
           "van_ban_khong_goi_y": ({u: spans(gvb[u], T[u]) for u in gvb["_khong_goi_y"]}, None),
           "cau_hoi": ({u: spans(v, T[u]) for u, v in gch.items() if not u.startswith("_")}, None)}
    he = {"A": [ROOT / "data/ner/thi_nghiem/pred_A.jsonl"]}
    for c in "BC":
        he[c] = [ROOT / f"finetune/ket_qua/ch11/pred_{c}-s{s}.jsonl" for s in SEEDS]
    kq = {}
    for h, files in he.items():
        thieu = [f.name for f in files if not f.exists()]
        if thieu:
            print("Thieu", thieu, "-> bo qua cau hinh", h)
            continue
        preds = [doc_pred(f) for f in files]
        kq[h] = {}
        for t, (G, _) in tap.items():
            runs = [dem(G, P, sorted(G)) for P in preds]
            kq[h][t] = {l: {m: (st.mean(r[l][m] for r in runs), st.pstdev(r[l][m] for r in runs) if len(runs) > 1 else 0.0)
                            for m in ("P", "R", "F1")} | {"n_gold": runs[0][l]["n_gold"]} for l in NHAN + ["TONG_micro"]}
    (ROOT / "docs/ch11/ket_qua_abc.json").write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding="utf-8")
    md = ["# Kết quả NER: cấu hình A, B, C (nhiệm vụ 11.4)", "",
          "F1 mức thực thể (khớp đúng vị trí và nhãn). B, C: trung bình ± độ lệch chuẩn qua 3 seed (42, 43, 44). "
          "Sinh bởi `src/danh_gia_ner_abc.py bang`.", ""]
    for t in tap:
        md += [f"## Gold {t}", "", "| Nhãn | n gold | " + " | ".join(f"{h} F1" for h in kq) + " |",
               "|---|---|" + "---|" * len(kq)]
        for l in NHAN + ["TONG_micro"]:
            n = next(iter(kq.values()))[t][l]["n_gold"] if kq else 0
            cells = []
            for h in kq:
                m, s = kq[h][t][l]["F1"]
                cells.append("—" if n == 0 else f"{m:.3f}" if h == "A" else f"{m:.3f} ± {s:.3f}")
            md.append(f"| {l} | {n} | " + " | ".join(cells) + " |")
        md.append("")
    md += ["Ghi chú: phiếu A có gợi ý của quy tắc nên gold văn bản có thể nghiêng về cấu hình A; "
           "dòng `van_ban_khong_goi_y` (36 đơn vị gán đôi, không gợi ý) là phép kiểm tra độ vững."]
    (ROOT / "docs/ch11/ket_qua_abc.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    {"dong_thuan": cmd_dong_thuan, "gop_gold": cmd_gop_gold, "bang": cmd_bang}[sys.argv[1]]()
