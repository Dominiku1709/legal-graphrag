# -*- coding: utf-8 -*-
"""ch22_quy_loi.py - Chuong 22 (muc 22.1, 22.2): quy loi ve CONG DOAN dau tien gay hong ket qua, tu file ket qua
tung cau cua Ch.21 (data/runs/e2e_<he>_<tap>.jsonl). KHONG goi mo hinh, KHONG chay lai he thong: top-50 tang 1 da
duoc ghi trong file ket qua luc chay (truong tang1_top50, chi co o P va B1).

Thu tu kiem tra (dung o loi dau tien; giong src/error_analysis.py cua tai lieu, doi sang dinh dang file Ch.21):
  ngoai_pham_vi_khong_tu_choi  cau khong co can cu (gold rong) nhung he thong van tra loi
  tu_choi_nham                 cau co can cu nhung he thong tu choi
  truy_hoi                     (he khong ghi top-50: B1v, A1-A3) can cu chinh khong vao ngu canh
  truy_hoi_tang1               co can cu chinh KHONG nam trong top-50 tang 1
  xep_hang                     can cu chinh co trong top-50 nhung khong vao ngu canh
  do_thi                       du can cu chinh, nhung thieu can cu bo tro o cau can do thi (needs_graph)
  sinh_tra_loi                 can cu chinh trong ngu canh nhung KHONG duoc trich
  trich_dan                    ban cuoi con loi E1-E8, hoac trich them can cu sai (do chinh xac trich dan < 1)
  dat_tu_dong                  qua moi kiem tra tu dong (VAN phai nguoi doc - Ch.21)

Dau ra (moi he):
  docs/ch22/loi_<he>_<tap>.csv   moi cau mot dong; 3 cot NGUOI DIEN: nguyen_nhan_goc, cach_sua, nguoi_xem_lai
                                 (cot xem_cheo = "x" danh dau 30% cau loi duoc nguoi thu hai xem lai, chon ngau nhien seed 2026)
  docs/ch22/phan_bo_loi_<tap>.md bang phan bo cong doan cua cac he, va cau doi cong doan giua P va B1
Chay:
  python finetune/ch22_quy_loi.py --tap test --he P B1
"""
import argparse
import csv
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from evaluate_retrieval import covers  # noqa: E402

RUNS = ROOT / "data" / "runs"
OUT = ROOT / "docs" / "ch22"
THU_TU = ["ngoai_pham_vi_khong_tu_choi", "tu_choi_nham", "truy_hoi", "truy_hoi_tang1", "xep_hang", "do_thi", "sinh_tra_loi",
          "trich_dan", "dat_tu_dong"]
NGUYEN_NHAN_GOI_Y = ("tu_vung_khac_tu | doan_ngan_trung_tu_khoa | can_cu_o_dieu_khac | can_cu_ngoai_corpus | "
                     "cau_nhieu_y | ngoai_pham_vi_chua_tu_chung | sinh_bo_dieu_kien_sai_so | loi_du_lieu_dap_an | khac")


def ids(xs):
    return [x["id"] if isinstance(x, dict) else x for x in xs]


def co(ds, g):
    return any(covers(c, g) for c in ds)


def phan_loai(r):
    """r: mot dong e2e. Tra ve (cong_doan, chi_tiet). He khong co tang1_top50 (khac P, B1): khong tach duoc tang 1 /
    xep hang -> 'truy_hoi' chung. B0 (khong truy hoi): bo qua cac cong doan truy hoi."""
    gold, ctx = r["gold"], ids(r["context"])
    if not gold:
        return ("dat_tu_dong", "tu choi dung") if r["refused"] else ("ngoai_pham_vi_khong_tu_choi", "")
    if r["refused"]:
        return "tu_choi_nham", ""
    if r.get("he") != "B0":
        thieu = [g for g in gold if not co(ctx, g)]
        top = r.get("tang1_top50")
        if thieu and top is None:
            return "truy_hoi", "khong vao ngu canh: " + "; ".join(thieu)
        if top is not None and [g for g in gold if not co(top, g)]:
            return "truy_hoi_tang1", "thieu trong top-50: " + "; ".join(g for g in gold if not co(top, g))
        if thieu:
            return "xep_hang", "co trong top-50, khong vao ngu canh: " + "; ".join(thieu)
        if r.get("needs_graph"):
            tb = [x for x in r.get("support", []) if not co(ctx, x)]
            if tb:
                return "do_thi", "thieu bo tro: " + "; ".join(tb)
    thieu = [g for g in gold if not co(r["cited"], g)]
    if thieu:
        return "sinh_tra_loi", "khong trich: " + "; ".join(thieu)
    if r["loi"] or (r.get("cite_p") is not None and r["cite_p"] < 1):
        return "trich_dan", ("loi " + ",".join(r["loi"])) if r["loi"] else f"do chinh xac trich dan {r['cite_p']:.2f}"
    return "dat_tu_dong", ""


def chay(he, tap, seed=2026):
    f = RUNS / f"e2e_{he}_{tap}.jsonl"
    rows = [json.loads(x) for x in open(f, encoding="utf-8") if x.strip()]
    out = []
    for r in rows:
        cd, gc = phan_loai(r)
        out.append({"qid": r["qid"], "he": he, "loai_cau": r.get("type"), "so_buoc": r.get("hops"),
                    "can_do_thi": r.get("needs_graph"), "cong_doan_loi": cd, "chi_tiet_tu_dong": gc,
                    "trang_thai": r.get("trang_thai"), "loi_E": ",".join(r.get("loi", [])),
                    "can_cu_chinh": "; ".join(r["gold"]), "can_cu_bo_tro": "; ".join(r.get("support", [])),
                    "ngu_canh": "; ".join(ids(r["context"])), "trich": "; ".join(r["cited"]),
                    "cau_hoi": r["question"], "tra_loi": r["answer"],
                    "nguyen_nhan_goc (nguoi dien)": "", "cach_sua (nguoi dien)": "", "nguoi_doc (nguoi dien)": "",
                    "xem_cheo": "", "ket_qua_xem_cheo (nguoi dien)": ""})
    loi = [o for o in out if o["cong_doan_loi"] != "dat_tu_dong"]
    chon = set(random.Random(seed).sample([o["qid"] for o in loi], round(0.3 * len(loi)))) if loi else set()
    for o in out:
        o["xem_cheo"] = "x" if o["qid"] in chon else ""
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"loi_{he}_{tap}.csv"
    with open(p, "w", encoding="utf-8-sig", newline="") as fo:
        w = csv.DictWriter(fo, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    return out, p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tap", choices=("dev", "test"), required=True)
    ap.add_argument("--he", nargs="+", default=["P", "B1"])
    a = ap.parse_args()
    kq = {}
    for h in a.he:
        out, p = chay(h, a.tap)
        kq[h] = {o["qid"]: o for o in out}
        print(f"{h}: {len(out)} cau -> {p.relative_to(ROOT)}")
    L = [f"# Phân bố công đoạn lỗi – tập {a.tap} (Ch.22, mục 22.1)", "",
         "Quy về công đoạn ĐẦU TIÊN làm hỏng kết quả (`finetune/ch22_quy_loi.py`). \"Đạt tự động\" vẫn phải người đọc.", "",
         "| Công đoạn | " + " | ".join(a.he) + " |", "|---|" + "---|" * len(a.he)]
    for cd in THU_TU:
        o = []
        for h in a.he:
            c = Counter(x["cong_doan_loi"] for x in kq[h].values())
            n = len(kq[h])
            o.append(f"{c[cd]} ({c[cd] / n:.0%})".replace(".", ","))
        L.append(f"| {cd} | " + " | ".join(o) + " |")
    L.append("| **Tổng** | " + " | ".join(str(len(kq[h])) for h in a.he) + " |")
    if "P" in kq and "B1" in kq:
        doi = [(q, kq["B1"][q]["cong_doan_loi"], kq["P"][q]["cong_doan_loi"]) for q in kq["P"]
               if q in kq["B1"] and kq["P"][q]["cong_doan_loi"] != kq["B1"][q]["cong_doan_loi"]]
        L += ["", f"## Câu đổi công đoạn giữa B1 (không đồ thị) và P (có đồ thị): {len(doi)} câu", "",
              "| qid | B1 | P |", "|---|---|---|"] + [f"| {q} | {b} | {p} |" for q, b, p in sorted(doi)]
    L += ["", "Cột người điền trong `loi_<hệ>_<tập>.csv`: nguyên nhân gốc (gợi ý: " + NGUYEN_NHAN_GOI_Y + "), cách sửa, "
          "người đọc; câu có `xem_cheo = x` (30% câu lỗi, seed 2026) do người thứ hai xem lại.",
          "Nếu thấy đáp án sai (hệ thống đúng): ghi `loi_du_lieu_dap_an`, KHÔNG sửa tập test (Ch.22, mục 22.2)."]
    (OUT / f"phan_bo_loi_{a.tap}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[4:4 + len(THU_TU) + 3]))


if __name__ == "__main__":
    main()
