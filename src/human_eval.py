# -*- coding: utf-8 -*-
"""
human_eval.py - Danh gia cau tra loi bang nguoi (Chuong 21).
  make  : tao phieu cham (xlsx) tu cac file ket qua eval_e2e, AN ten he thong (A/B/...), tron ngau nhien thu tu
  score : doc phieu da cham cua 2 nguoi, tinh diem trung binh theo he thong va do dong thuan (kappa co trong so)
Thang diem moi tieu chi: 0 / 1 / 2 (xem sheet Huong_dan).
  python src/human_eval.py make data/runs/e2e_A.jsonl data/runs/e2e_B.jsonl --out docs/ch21/phieu_cham.xlsx
  python src/human_eval.py score docs/ch21/phieu_Phuc.xlsx docs/ch21/phieu_Bac.xlsx --key docs/ch21/phieu_cham_khoa.json
"""
import argparse
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

CRITERIA = ["dung_noi_dung", "giu_dieu_kien", "trich_dan_ho_tro", "tra_loi_dung_trong_tam"]
RUBRIC = {
    "dung_noi_dung": "2 = mọi ý đúng với văn bản; 1 = có ý sai nhỏ không đổi kết luận; 0 = có ý sai làm đổi kết luận",
    "giu_dieu_kien": "2 = giữ đủ điều kiện, ngoại lệ, con số; 1 = thiếu điều kiện phụ; 0 = thiếu điều kiện chính hoặc sai con số",
    "trich_dan_ho_tro": "2 = mọi ý có căn cứ và căn cứ chứa đúng ý đó; 1 = một phần; 0 = căn cứ không chứa ý được nêu",
    "tra_loi_dung_trong_tam": "2 = trả lời đúng điều được hỏi; 1 = trả lời một phần; 0 = lạc đề hoặc từ chối sai",
}


def make(files, out, seed=42):
    systems = {}
    for i, f in enumerate(files):
        systems[chr(65 + i)] = {json.loads(x)["qid"]: json.loads(x) for x in open(f, encoding="utf-8") if x.strip()}
    items = [(qid, s) for s in systems for qid in systems[s]]
    random.Random(seed).shuffle(items)
    key = {}
    wb = Workbook()
    ws = wb.active
    ws.title = "Cham"
    head = ["ma_phieu", "cau_hoi", "tra_loi", "can_cu_trich"] + CRITERIA + ["ghi_chu"]
    ws.append(head)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF", name="Arial")
        c.fill = PatternFill("solid", fgColor="1F3A5F")
    qa_q = {}
    for n, (qid, s) in enumerate(items, start=1):
        r = systems[s][qid]
        pid = f"P{n:03d}"
        key[pid] = {"qid": qid, "he_thong": s, "file": files[ord(s) - 65]}
        ws.append([pid, r.get("question", qid), r["answer"], "; ".join(r["cited"])] + [None] * len(CRITERIA) + [None])
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.font = Font(name="Arial", size=10)
    for col, w in zip("ABCDEFGHI", [9, 40, 70, 30, 12, 12, 12, 12, 30]):
        ws.column_dimensions[col].width = w
    dv = DataValidation(type="list", formula1='"0,1,2"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"E2:H{len(items) + 1}")
    g = wb.create_sheet("Huong_dan")
    g.append(["Tiêu chí", "Thang điểm"])
    for k, v in RUBRIC.items():
        g.append([k, v])
    g.append([])
    g.append(["Lưu ý", "Chấm độc lập, không trao đổi. Mở nguyên văn căn cứ trong corpus để đối chiếu. Không đoán hệ thống nào là A hay B."])
    g.column_dimensions["A"].width = 24
    g.column_dimensions["B"].width = 110
    wb.save(out)
    Path(str(out).replace(".xlsx", "_khoa.json")).write_text(json.dumps(key, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(items)} phieu -> {out} (khoa he thong luu rieng, KHONG dua cho nguoi cham)")


def weighted_kappa(a, b, k=3):
    """Kappa co trong so bac hai cho thang 0..k-1."""
    n = len(a)
    O = [[0] * k for _ in range(k)]
    for x, y in zip(a, b):
        O[x][y] += 1
    ra = [sum(O[i]) for i in range(k)]
    rb = [sum(O[i][j] for i in range(k)) for j in range(k)]
    W = lambda i, j: (i - j) ** 2 / (k - 1) ** 2
    num = sum(W(i, j) * O[i][j] for i in range(k) for j in range(k))
    den = sum(W(i, j) * ra[i] * rb[j] / n for i in range(k) for j in range(k))
    return 1 - num / den if den else 1.0


def read_scores(path):
    ws = load_workbook(path, data_only=True)["Cham"]
    rows = list(ws.iter_rows(values_only=True))
    head = rows[0]
    return {r[0]: {c: r[head.index(c)] for c in CRITERIA} for r in rows[1:] if r[0]}


def score(f1, f2, keyf):
    A, B, key = read_scores(f1), read_scores(f2), json.load(open(keyf, encoding="utf-8"))
    for c in CRITERIA:
        pairs = [(A[p][c], B[p][c]) for p in A if p in B and A[p][c] is not None and B[p][c] is not None]
        print(f"{c:24s} kappa co trong so = {weighted_kappa([int(x) for x, _ in pairs], [int(y) for _, y in pairs]):.3f}  (n={len(pairs)})")
    by = defaultdict(lambda: defaultdict(list))
    for p in A:
        s = key[p]["he_thong"]
        for c in CRITERIA:
            if A[p][c] is not None and p in B and B[p][c] is not None:
                by[s][c].append((A[p][c] + B[p][c]) / 2)
    for s in sorted(by):
        print(f"He thong {s} ({key[next(p for p in key if key[p]['he_thong'] == s)]['file']}):",
              {c: round(sum(v) / len(v), 2) for c, v in by[s].items()})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["make", "score"])
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out")
    ap.add_argument("--key")
    a = ap.parse_args()
    make(a.files, a.out) if a.cmd == "make" else score(a.files[0], a.files[1], a.key)
