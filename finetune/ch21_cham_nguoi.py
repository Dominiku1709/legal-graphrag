# -*- coding: utf-8 -*-
"""ch21_cham_nguoi.py - Chuong 21 (muc 21.3): tinh ket qua CHAM NGUOI tu 2 phieu da cham doc lap.

  python finetune/ch21_cham_nguoi.py docs/ch21/phieu_Phuc.xlsx docs/ch21/phieu_Bac.xlsx --key docs/ch21/phieu_cham_khoa.json

- Kappa co trong so bac hai tung tieu chi (ham human_eval.weighted_kappa, da kiem khop sklearn o tai lieu Ch.21).
  Tieu chi nao < 0,6 -> in CANH BAO: hop thong nhat cach hieu, cham lai mau nho, chua duoc dung diem (ke hoach muc 5).
- Diem moi phieu = trung binh 2 nguoi. Diem TB theo he (ten that lay tu khoa: P, B1).
- P - B1 ghep cap theo cau (bootstrap 2.000 lan, seed 42 - nhu ch21_thong_ke): toan mau va nhom muc tieu
  (needs_graph hoac hops >= 2; lay tu data/runs/e2e_P_<tap>.jsonl).
Dau ra: docs/ch21/ket_qua_cham_nguoi.json + .md. Phieu thieu diem -> liet ke, khong tu dien.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "finetune"))
from human_eval import CRITERIA, read_scores, weighted_kappa  # noqa: E402
from ch21_thong_ke import so_cap  # noqa: E402

NGUONG_KAPPA = 0.6


def ten_he(file):
    """e2e_P_test.jsonl -> P"""
    n = Path(file).name
    return n[len("e2e_"):].rsplit("_", 1)[0] if n.startswith("e2e_") else n


def tinh(f1, f2, keyf, tap="test"):
    A, B = read_scores(f1), read_scores(f2)
    key = json.loads(Path(keyf).read_text(encoding="utf-8"))
    thieu = sorted(p for p in key if p not in A or p not in B
                   or any(A[p][c] is None or B[p][c] is None for c in CRITERIA))
    kq = {"nguoi_1": Path(f1).name, "nguoi_2": Path(f2).name, "so_phieu": len(key), "phieu_thieu_diem": thieu,
          "kappa": {}, "canh_bao": [], "diem_TB": {}, "P_tru_B1": {}, "P_tru_B1_muc_tieu": {}}
    du = [p for p in key if p not in thieu]
    for c in CRITERIA:
        k = weighted_kappa([int(A[p][c]) for p in du], [int(B[p][c]) for p in du])
        kq["kappa"][c] = {"kappa": round(k, 3), "n": len(du)}
        if k < NGUONG_KAPPA:
            kq["canh_bao"].append(f"{c}: kappa {k:.3f} < {NGUONG_KAPPA} -> hop thong nhat, cham lai mau nho truoc khi dung diem")
    D = {}                                                     # he -> qid -> {tieu chi: diem TB 2 nguoi}
    for p in du:
        h, q = ten_he(key[p]["file"]), key[p]["qid"]
        D.setdefault(h, {})[q] = {c: (int(A[p][c]) + int(B[p][c])) / 2 for c in CRITERIA}
    for h, v in sorted(D.items()):
        kq["diem_TB"][h] = {"n": len(v), **{c: round(sum(x[c] for x in v.values()) / len(v), 3) for c in CRITERIA}}
    if "P" in D and "B1" in D:
        qs = sorted(set(D["P"]) & set(D["B1"]))
        fp = ROOT / "data" / "runs" / f"e2e_P_{tap}.jsonl"
        meta = {json.loads(x)["qid"]: json.loads(x) for x in open(fp, encoding="utf-8") if x.strip()} if fp.exists() else {}
        mt = [q for q in qs if q in meta and (meta[q].get("needs_graph") or (meta[q].get("hops") or 0) >= 2)]
        for c in CRITERIA:
            kq["P_tru_B1"][c] = so_cap(D["P"], D["B1"], c, qs)
            kq["P_tru_B1_muc_tieu"][c] = so_cap(D["P"], D["B1"], c, mt) if mt else None
    return kq


def ghi(kq, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "ket_qua_cham_nguoi.json").write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding="utf-8")
    f = lambda x: f"{x:.3f}".replace(".", ",")
    L = ["# Kết quả chấm người – Ch.21 (mục 21.3)", "",
         f"Người chấm: {kq['nguoi_1']}, {kq['nguoi_2']} (độc lập). Số phiếu: {kq['so_phieu']}; thiếu điểm: {len(kq['phieu_thieu_diem'])}"
         + (f" ({', '.join(kq['phieu_thieu_diem'][:20])})" if kq["phieu_thieu_diem"] else ""), "",
         "## Đồng thuận (kappa có trọng số bậc hai)", "", "| Tiêu chí | kappa | n |", "|---|---|---|"]
    L += [f"| {c} | {f(v['kappa'])} | {v['n']} |" for c, v in kq["kappa"].items()]
    if kq["canh_bao"]:
        L += ["", "**CẢNH BÁO – chưa dùng được điểm các tiêu chí sau:**"] + [f"- {x}" for x in kq["canh_bao"]]
    L += ["", "## Điểm trung bình (thang 0–2, trung bình 2 người)", "", "| Hệ | n | " + " | ".join(CRITERIA) + " |",
          "|---|---|" + "---|" * len(CRITERIA)]
    L += [f"| {h} | {v['n']} | " + " | ".join(f(v[c]) for c in CRITERIA) + " |" for h, v in kq["diem_TB"].items()]
    for ten, k in (("toàn mẫu", "P_tru_B1"), ("nhóm mục tiêu (cần đồ thị hoặc ≥ 2 bước)", "P_tru_B1_muc_tieu")):
        if kq[k]:
            L += ["", f"## P − B1, {ten} (bootstrap ghép cặp 2.000 lần, seed 42)", "",
                  "| Tiêu chí | n | chênh | KTC 95% | p một phía | P hơn / kém / hòa |", "|---|---|---|---|---|---|"]
            for c, v in kq[k].items():
                L.append(f"| {c} | – | – | – | – | – |" if not v else
                         f"| {c} | {v['n']} | {f(v['chenh'])} | {v['ktc95_chenh']} | {v['p_mot_phia']} | {v['thang']} / {v['thua']} / {v['hoa']} |")
    (out_dir / "ket_qua_cham_nguoi.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("phieu", nargs=2)
    ap.add_argument("--key", required=True)
    ap.add_argument("--tap", default="test", choices=("dev", "test"))
    a = ap.parse_args()
    print(ghi(tinh(a.phieu[0], a.phieu[1], a.key, a.tap), ROOT / "docs" / "ch21"))


if __name__ == "__main__":
    main()
