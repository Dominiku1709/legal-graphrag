# -*- coding: utf-8 -*-
"""
clean_pairs.py - Lam sach va chia du lieu huan luyen retriever (Chuong 14).
  1. Bo trung lap (cau hoi da chuan hoa + dap an)
  2. Chong ro ri theo CHIEN LUOC DA CHOT (Chuong 14.4, phai chot cung GVHD truoc khi huan luyen, ghi bien ban):
       A: bo cap co dap an thuoc mot Dieu trong data/qa/test_dieu.txt (ban goc cua chuong)
       B: giu cap cua Dieu trong test, nhung bo cap co cau hoi GIONG cau hoi dev/test (Jaccard tu >= NGUONG_B);
          bao cao tach "Dieu da thay / chua thay" (bang_rq1.py lam viec nay)
  3. Bo cau hoi qua ngan (< 4 tu) hoac chua ma dieu khoan ("Điều 23", "khoản 2")
  4. (chi nguon llm) bo cau hoi trung tu voi doan dung > 80% (Chuong 14.3, bang kiem soat chat luong)
  5. Chia train/dev THEO DIEU
Chay: python src/clean_pairs.py data/train/pairs_mau.jsonl [data/train/pairs_llm.jsonl ...] --chien_luoc B --ten D2

Ban goc: tai lieu Chuong 14 (giu buoc 1, 2A, 3, 5 va cach chia theo Dieu). THICH NGHI / CAI TIEN (10/10/2026):
  [T1] --chien_luoc bat buoc (A hoac B), khong co mac dinh: buoc nhom chot truoc nhu 14.4 yeu cau.
  [T2] --ten: dat ten bien the du lieu (D1, D2...) -> data/train/<ten>_train_pairs.jsonl, <ten>_dev_pairs.jsonl.
  [T3] Buoc 4 (loc trung tu > 80%) co trong bang 14.3 nhung ban goc chua lam; nay lam.
  [T4] Ghi thong ke muc 14.7 vao docs/ch14/thong_ke_<ten>.md.
  [C1] CAI TIEN: bo cau LLM hoi xin loi khuyen ("nen lam gi", "phai lam sao") - loi gap khi chay thu 20 passage.
  [C3] CAI TIEN (sau khi kiem 12.165 cap LLM ngay 10/10): bo cau LLM lan ky tu Trung Quoc (Qwen doi khi chen, vd
       "Nghị định生效"); bo cau LLM giong het nhau ma dap an o NHIEU Dieu khac nhau (vd "Khi nao nghi dinh nay bat dau
       ap dung?" sinh cho 5 nghi dinh) - cau hoi chung chung, khong co dap an xac dinh (cung y voi C2 cua make_pairs.py).
"""
import argparse
import json
import random
import re
import statistics as st
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from text_norm import normalize_text  # noqa: E402
from validate_qa import overlap, words  # noqa: E402  (cung cach do do trung tu voi validate_qa.py)

ROOT = Path(__file__).resolve().parents[1]
NGUONG_TRUNG = 0.8
NGUONG_B = 0.5
CJK = re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]")
XIN_KHUYEN = re.compile(r"nên làm gì|tôi nên|phải làm sao|nên làm thế nào|nên xử lý", re.I)


def dieu_of(uid):
    return ".".join(uid.split(".")[:2])


def nhom_trung(x):
    return "thap (<0,4)" if x < 0.4 else ("cao (>0,7)" if x > 0.7 else "trung binh")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--chien_luoc", choices=["A", "B"], required=True)
    ap.add_argument("--ten", default="", help="ten bien the, vd D1 / D2")
    ap.add_argument("--dev", type=float, default=0.15)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--test_dieu", default=str(ROOT / "data" / "qa" / "test_dieu.txt"))
    a = ap.parse_args()
    test_dieu = set(Path(a.test_dieu).read_text(encoding="utf-8").split())
    units = {json.loads(x)["id"]: json.loads(x) for x in open(ROOT / "data" / "corpus" / "units.jsonl", encoding="utf-8")}
    qa_eval = [json.loads(x) for f in ("qa_dev.jsonl", "qa_test.jsonl") for x in open(ROOT / "data" / "qa" / f, encoding="utf-8")]
    eval_words = [words(q["question"]) for q in qa_eval]
    pairs = [json.loads(x) for f in a.files for x in open(f, encoding="utf-8") if x.strip()]
    dieu_cua_cau = {}
    for p in pairs:
        if p["nguon"] == "llm":
            dieu_cua_cau.setdefault(normalize_text(p["query"], lower=True), set()).add(dieu_of(p["pos"]))
    drop, seen, kept = Counter(), set(), []
    for p in pairs:
        key = (normalize_text(p["query"], lower=True), p["pos"])
        if key in seen:
            drop["trung_lap"] += 1
            continue
        seen.add(key)
        if a.chien_luoc == "A" and dieu_of(p["pos"]) in test_dieu:
            drop["ro_ri_test (A: Dieu trong test)"] += 1
            continue
        if len(p["query"].split()) < 4 or re.search(r"\b(Điều|khoản)\s+\d", p["query"]):
            drop["cau_hoi_khong_hop_le"] += 1
            continue
        if p["nguon"] == "llm":
            if CJK.search(p["query"]):
                drop["llm_lan_chu_nuoc_ngoai (C3)"] += 1
                continue
            if len(dieu_cua_cau[normalize_text(p["query"], lower=True)]) > 1:
                drop["llm_cau_chung_nhieu_Dieu (C3)"] += 1
                continue
            if XIN_KHUYEN.search(p["query"]):
                drop["llm_xin_loi_khuyen (C1)"] += 1
                continue
            if overlap(p["query"], [units[p["pos"]]["text"]]) > NGUONG_TRUNG:
                drop["llm_trung_tu_doan_dung > 80%"] += 1
                continue
        if a.chien_luoc == "B":
            qw = words(p["query"])
            if any(len(qw & e) / max(1, len(qw | e)) >= NGUONG_B for e in eval_words):
                drop["ro_ri_cau_hoi (B: giong cau dev/test)"] += 1
                continue
        kept.append(p)
    dieus = sorted({dieu_of(p["pos"]) for p in kept})
    random.Random(a.seed).shuffle(dieus)
    dev_d = set(dieus[:round(len(dieus) * a.dev)])
    out = {"train": [], "dev": []}
    for p in kept:
        out["dev" if dieu_of(p["pos"]) in dev_d else "train"].append(p)
    pre = f"{a.ten}_" if a.ten else ""
    (ROOT / "data" / "train").mkdir(parents=True, exist_ok=True)
    for k, rows in out.items():
        (ROOT / "data" / "train" / f"{pre}{k}_pairs.jsonl").write_text(
            "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    print(f"Dau vao {len(pairs)} | bo: {dict(drop)} | giu {len(kept)}")
    print(f"train {len(out['train'])} cap ({len(dieus) - len(dev_d)} Dieu) | dev {len(out['dev'])} cap ({len(dev_d)} Dieu)")

    # Thong ke muc 14.7
    ov_tr = [overlap(p["query"], [units[p["pos"]]["text"]]) for p in out["train"]]
    ov_te = [q["lexical_overlap"] for q in qa_eval if q["gold"]]
    md = [f"# Thống kê dữ liệu huấn luyện {a.ten or ''} (Chương 14, mục 14.7)", "",
          f"Chiến lược chống rò rỉ: **{a.chien_luoc}**. File vào: {', '.join(Path(f).name for f in a.files)}.", "",
          f"- Đầu vào {len(pairs)} cặp; giữ {len(kept)}; train {len(out['train'])} cặp ({len(dieus) - len(dev_d)} Điều), "
          f"dev {len(out['dev'])} cặp ({len(dev_d)} Điều).",
          f"- Train có đáp án thuộc Điều của test: {sum(dieu_of(p['pos']) in test_dieu for p in out['train'])} cặp.", "",
          "| Lý do bỏ | Số cặp |", "|---|---|"] + [f"| {k} | {v} |" for k, v in sorted(drop.items())] + [
          "", "| Nguồn (train) | Số cặp |", "|---|---|"] + [
          f"| {k} | {v} |" for k, v in sorted(Counter(p["nguon"] for p in out["train"]).items())] + [
          "", "| Độ trùng từ câu hỏi–đáp án | Train | Dev+test QA |", "|---|---|---|",
          f"| Trung bình | {st.mean(ov_tr):.2f} | {st.mean(ov_te):.2f} |"]
    ctr, cte = Counter(map(nhom_trung, ov_tr)), Counter(map(nhom_trung, ov_te))
    for g in ("thap (<0,4)", "trung binh", "cao (>0,7)"):
        md.append(f"| {g} | {ctr[g] / len(ov_tr):.0%} | {cte[g] / len(ov_te):.0%} |")
    d = ROOT / "docs" / "ch14"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"thong_ke_{a.ten or 'du_lieu'}.md").write_text("\n".join(md) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
