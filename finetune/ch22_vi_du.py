# -*- coding: utf-8 -*-
"""ch22_vi_du.py - Chuong 22 (muc 22.4): xuat day du cac truong cua mot so cau de NGUOI viet vi du phan tich sau.

  python finetune/ch22_vi_du.py --tap test --qid Q005 Q012 ... [--he P B1]

Moi cau: cau hoi; can cu dung (nguyen van day du: Dieu, cau dan khoan cha, noi dung, muc con); ngu canh moi he lay
duoc (danh dau nguon tang1 / do_thi va can cu dung nao co mat); cau tra loi; can cu trich; loi E; cong doan loi tu
docs/ch22/loi_<he>_<tap>.csv (neu da chay ch22_quy_loi.py) va 2 cot NGUOI DIEN (nguyen nhan goc, cach sua).
Dau ra: docs/ch22/vi_du_<tap>.md. Script KHONG chon cau va KHONG viet nhan xet - nhom chon (2-3 cau tot nho mot thanh
phan, 2-3 cau that bai dien hinh, 1 cau tu choi; khong chi cau dep) va tu viet phan dien giai.
"""
import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from chatbot import can_cu_day_du  # noqa: E402
from evaluate_retrieval import covers  # noqa: E402

RUNS = ROOT / "data" / "runs"
CH22 = ROOT / "docs" / "ch22"


def doc_jsonl(p):
    return {json.loads(x)["qid"]: json.loads(x) for x in open(p, encoding="utf-8") if x.strip()} if p.exists() else {}


def doc_loi(he, tap):
    p = CH22 / f"loi_{he}_{tap}.csv"
    if not p.exists():
        return {}
    with open(p, encoding="utf-8-sig") as f:
        return {r["qid"]: r for r in csv.DictReader(f)}


def nguyen_van(uid):
    d = can_cu_day_du(uid)
    s = [f"**{uid}** – {d['dieu']}"] + [f"> {x}" for x in d["cau_dan"]] + [f"> {d['noi_dung']}"]
    s += [f"> {x}" for x in d["muc_con"]]
    return "\n".join(s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tap", choices=("dev", "test"), required=True)
    ap.add_argument("--qid", nargs="+", required=True)
    ap.add_argument("--he", nargs="+", default=["P", "B1"])
    a = ap.parse_args()
    R = {h: doc_jsonl(RUNS / f"e2e_{h}_{a.tap}.jsonl") for h in a.he}
    E = {h: doc_loi(h, a.tap) for h in a.he}
    L = [f"# Ví dụ phân tích – tập {a.tap} (Ch.22, mục 22.4)", "",
         "Phần dữ liệu do `finetune/ch22_vi_du.py` xuất từ file kết quả; phần **Nhận xét** do nhóm viết.", ""]
    for q in a.qid:
        r0 = next((R[h][q] for h in a.he if q in R[h]), None)
        if r0 is None:
            L += [f"## {q}: KHÔNG có trong file kết quả", ""]
            continue
        dung = r0["gold"] + r0.get("support", [])
        L += [f"## {q} – {r0['question']}", "",
              f"Loại: {r0.get('type')} · số bước: {r0.get('hops')} · cần đồ thị: {r0.get('needs_graph')}", "",
              "### Căn cứ đúng", ""]
        L += ([nguyen_van(g) + ("" if g in r0["gold"] else "  *(bổ trợ)*") + "\n" for g in dung] or ["(ngoài phạm vi – không có căn cứ)", ""])
        for h in a.he:
            r = R[h].get(q)
            if not r:
                continue
            e = E[h].get(q, {})
            ctx = [f"{c['id']} ({c.get('nguon')})" + (" ✔" if any(covers(c["id"], g) for g in dung) else "") for c in r["context"]]
            L += [f"### Hệ {h}", "",
                  f"- Ngữ cảnh ({len(ctx)} đoạn; ✔ = chứa căn cứ đúng): " + ("; ".join(ctx) or "–"),
                  f"- Trạng thái: {r['trang_thai']} · số lần sinh: {r['tries']} · dự phòng: {r['fallback']} · lỗi E (bản cuối): {r['loi'] or '–'} · lỗi E (bản nháp): {r['first']['loi'] or '–'}",
                  f"- Căn cứ trích: {'; '.join(r['cited']) or '–'}",
                  f"- Công đoạn lỗi (tự động): {e.get('cong_doan_loi', '(chưa chạy ch22_quy_loi.py)')} {e.get('chi_tiet_tu_dong', '')}",
                  f"- Nguyên nhân gốc (người điền): {e.get('nguyen_nhan_goc (nguoi dien)', '') or '…'}",
                  f"- Cách sửa (người điền): {e.get('cach_sua (nguoi dien)', '') or '…'}", "",
                  "Câu trả lời:", "", "> " + r["answer"].replace("\n", "\n> "), ""]
        L += ["### Nhận xét (nhóm viết)", "", "…", "", "---", ""]
    CH22.mkdir(parents=True, exist_ok=True)
    p = CH22 / f"vi_du_{a.tap}.md"
    p.write_text("\n".join(L), encoding="utf-8")
    print(f"{len(a.qid)} cau -> {p.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
