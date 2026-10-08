# -*- coding: utf-8 -*-
"""
r1_phieu_doc_tay.py - Sinh reports/R1_phieu_doc_tay.md: moi thu can doc de duyet 2 file doc tay cua R1.
Dau vao : reports/R1_refs_truoc_thay_doi_3.csv, reports/R1_unresolved_truoc_thay_doi_3.csv (ban luu do thi TRUOC
          Thay doi 3), data/graph/refs.csv (hien tai), data/corpus/units.jsonl,
          reports/R1_khong_ton_tai_con_lai.csv (CSV 1), reports/R1_loi_an_trong_refs.csv (CSV 2).
Chi DOC cac file tren, chi GHI phieu .md (chay lai bao nhieu lan cung duoc).
Chay: python scripts/r1_phieu_doc_tay.py
"""
import csv
import json
import os
import re
from pathlib import Path

os.chdir(Path(__file__).resolve().parents[1])
units = {}
for l in open("data/corpus/units.jsonl", encoding="utf-8"):
    u = json.loads(l); units[u["id"]] = u
refs = list(csv.DictReader(open("reports/R1_refs_truoc_thay_doi_3.csv", encoding="utf-8-sig")))
unres = list(csv.DictReader(open("reports/R1_unresolved_truoc_thay_doi_3.csv", encoding="utf-8-sig")))
a = list(csv.DictReader(open("reports/R1_khong_ton_tai_con_lai.csv", encoding="utf-8-sig")))
b = list(csv.DictReader(open("reports/R1_loi_an_trong_refs.csv", encoding="utf-8-sig")))

src = []
for r in a + b:
    if r["nguon"] not in src: src.append(r["nguon"])

def kids(uid):
    return [x.rsplit(".", 1)[1][1:].replace("dd", "đ") for x in units if units[x].get("parent_id") == uid]

L = ["# R1 – Phiếu đọc tay", "",
     "> Phiếu mô tả đồ thị **trước** Thay đổi 3. Mọi số dòng \"trước sửa\" trỏ vào `reports/R1_refs_truoc_thay_doi_3.csv` "
     "(bản lưu cố định); số dòng \"sau sửa\" trỏ vào `data/graph/refs.csv` hiện tại.", "",
     "Mỗi mục là một câu nguồn. Đọc **Câu gốc**, so với **Bộ trích sinh ra** và **Claude đề xuất**,",
     "rồi ghi kết quả vào 2 file CSV (file này chỉ để đọc, sinh bằng `python scripts/r1_phieu_doc_tay.py`):", "",
     "- CSV 1 `reports/R1_khong_ton_tai_con_lai.csv`: cột `trang_thai_duyet` → `Phúc đã duyệt` hoặc `Phúc đã sửa` (sửa cả `ly_do_doc_tay`).",
     "- CSV 2 `reports/R1_loi_an_trong_refs.csv`: cột `xac_nhan_doc_tay` → `dung` / `sai - <lý do>` / `mo_ho - <chọn gì>`.",
     "- Cột `sau_sua_luat_trich` cho biết kết quả sau Thay đổi 3.", "",
     "- **Phần 1**: 19 cạnh sai trong `refs.csv` – so nội dung đích sai với đích đúng (dùng để điền CSV 2).",
     "- **Phần 2**: từng câu nguồn – câu gốc, bộ trích sinh gì, Claude đề xuất gì (dùng để điền CSV 1).", ""]

def noi_dung(uid, n=260):
    u = units.get(uid)
    if not u: return "*(không có trong corpus)*"
    parts = []
    for x in ((u.get("heading") or ""), (u.get("lead") or ""), (u.get("text") or "")):
        x = x.strip()
        if x and x not in parts: parts.append(x)
    t = re.sub(r"\s+", " ", " ".join(parts))
    t = t[:n] + ("…" if len(t) > n else "")
    ks = kids(uid)
    if ks: t += f" *(gồm điểm {', '.join(ks)})*"
    return t

raw_lines = open("reports/R1_refs_truoc_thay_doi_3.csv", encoding="utf-8-sig").read().splitlines()
moi_lines = open("data/graph/refs.csv", encoding="utf-8-sig").read().splitlines()
def dong_moi(n, d):
    return [j + 1 for j, l in enumerate(moi_lines) if l.startswith(f"{n},{d},")]
refmap = {(r["nguon"], r["dich"]): r for r in refs}
L += ["# Phần 1 – 19 cạnh sai trong `refs.csv`", "",
      "Mỗi cạnh: kiểm (1) dòng refs có đúng cạnh này, (2) đọc cụm gốc, (3) đích nào khớp nghĩa câu nguồn.",
      "Đích đúng phải khớp nghĩa; với điều 'quy định chi tiết' thì đích đúng thường là câu 'Chính phủ quy định …' của luật.", ""]
k = 0
for r in b:
    if r["nhom"] == "khong_loi" or not r["dich_trong_refs"]: continue
    k += 1
    x = refmap[(r["nguon"], r["dich_trong_refs"])]
    ln = next(j + 1 for j, l in enumerate(raw_lines) if l.startswith(f"{r['nguon']},{r['dich_trong_refs']},"))
    L += [f"### Cạnh {k} · nhóm `{r['nhom']}` · trước sửa: `R1_refs_truoc_thay_doi_3.csv` dòng {ln}", "",
          f"- **Nguồn** `{r['nguon']}` — cụm gốc: *{x['cum_goc']}* (`{x['rule_id']}`)",
          f"- ❌ **Đích sai** `{r['dich_trong_refs']}`: {noi_dung(r['dich_trong_refs'])}",
          f"- ✅ **Đích đúng** `{r['dich_dung']}`: {noi_dung(r['dich_dung'].split(' ')[0])}"]
    ds = ([f"L116_2025.D5.K1.P{p}" for p in "a b c d dd e g h i k l m".split()]
          if r["dich_dung"].startswith("L116_2025.D5.K1.Pa") else [r["dich_dung"]])
    moi = [(d, dong_moi(r["nguon"], d)) for d in ds]
    con_sai = dong_moi(r["nguon"], r["dich_trong_refs"])
    L.append("- **Sau sửa** (`data/graph/refs.csv`): đích đúng ở dòng " +
             ", ".join(f"{ln[0]}" if ln else f"{d}: KHÔNG CÓ" for d, ln in moi) +
             ("; cạnh sai đã hết" if not con_sai else f"; CẠNH SAI VẪN CÒN ở dòng {con_sai}"))
    if r["ghi_chu"]: L.append(f"- Ghi chú: {r['ghi_chu']}")
    L.append("")
L += ["# Phần 2 – Từng câu nguồn", ""]
for i, n in enumerate(src, 1):
    u = units[n]; chain = []
    p = units.get(u.get("parent_id"))
    while p:
        if p.get("lead"): chain.append(f"> *[{p['id']}]* {p['lead']}")
        p = units.get(p.get("parent_id"))
    L += [f"## {i}. `{n}`", "", "**Câu gốc**", ""] + list(reversed(chain))
    L += [f"> **[{n}]** {(u.get('lead') or '')} {(u.get('text') or '')}".rstrip(), ""]
    # cac khoan duoc nhac den trong cung dieu (ND330) -> liet ke diem dang co
    m = re.match(r"(ND330_2026\.D\d+)", n)
    if m:
        art = m.group(1)
        ks = sorted({x.split(".")[2] for x in units if x.startswith(art + ".K")}, key=lambda k: int(k[1:]))
        L.append("**Điểm hiện có trong từng khoản của " + art.split(".")[1] + "** (để biết điểm nào không tồn tại): " +
                 "; ".join(f"{k}: {', '.join(kids(art + '.' + k)) or '(không có điểm)'}" for k in ks))
        L.append("")
    L += ["**Bộ trích sinh ra**", "", "| Ở đâu | Đích | Cụm gốc |", "|---|---|---|"]
    for r in refs:
        if r["nguon"] == n: L.append(f"| refs | `{r['dich']}` | {r['cum_goc'][:70]} |")
    for r in unres:
        if r["nguon"] == n: L.append(f"| unresolved ({r['ly_do']}) | `{r['dich']}` | {r['cum_goc'][:70]} |")
    L += ["", "**Claude đề xuất**", ""]
    for r in a:
        if r["nguon"] == n: L.append(f"- [CSV 1] `{r['dich']}`: {r['ly_do_doc_tay']}")
    for r in b:
        if r["nguon"] == n:
            L.append(f"- [CSV 2] `{r['dich_trong_refs'] or '(bỏ sót)'}` → `{r['dich_dung']}`" + (f" — {r['ghi_chu']}" if r["ghi_chu"] else ""))
    L += [""]
open("reports/R1_phieu_doc_tay.md", "w", encoding="utf-8", newline="\n").write("\n".join(L))
print(len(src), "cau nguon")
