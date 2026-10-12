# -*- coding: utf-8 -*-
"""
gop_va_chia_bo_qa.py - Buoc 1 cua fine-tune: gop bo cau hoi danh gia va chia DEV / TEST (co dinh seed).

Nguon (227 cau):
  - Q001-Q020 : 20 cau nhom tu soan, DA CO nguoi duyet (data/qa/qa_thu.xlsx, bo cac dong T001-T029)
  - 207 cau AI: finetune/du_lieu_goc/qa_bo_sung_AI.xlsx, qa_batch2_AI.xlsx, qa_batch3_AI.xlsx
                (trang_thai = nhap, nguoi_duyet TRONG - CHUA co nguoi duyet)
Khong dung: T001-T029 (bo thu cu, LLM goi y) va bo 300 cau cu.

Chia:
  - TEST gom toan bo 20 cau da duyet + phan con lai cua cau AI  -> bao cao rieng nhom "da duyet" va "toan bo"
  - DEV  = N_DEV cau AI, chia phan tang theo loai cau hoi (seed co dinh) -> CHI dung de chon cau hinh
  Cau ngoai_pham_vi (khong co can cu) van giu trong file; danh gia truy hoi tu bo qua cau khong co gold.

KHONG tu danh dau "da duyet". Cot reviewer giu nguyen; them truong "da_duyet" (True/False) de tach khi bao cao.
Chay: python finetune/gop_va_chia_bo_qa.py
-> data/qa/qa_bo_227.xlsx, qa_bo_227.jsonl, qa_dev.jsonl, qa_test.jsonl, finetune/ket_qua/chia_bo_qa.md
"""
import json
import random
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

from openpyxl import Workbook, load_workbook

ROOT = Path(__file__).resolve().parents[1]
QA = ROOT / "data" / "qa"
GOC = ROOT / "finetune" / "du_lieu_goc"
OUT_MD = ROOT / "finetune" / "ket_qua" / "chia_bo_qa.md"
CHIA = ROOT / "finetune" / "chia_dev_test.json"   # chia mot lan roi DONG BANG: chay lai (sau khi duyet) van giu nguyen
FILES_AI = ["qa_bo_sung_AI.xlsx", "qa_batch2_AI.xlsx", "qa_batch3_AI.xlsx"]
N_DEV = 50
SEED = 2026


def doc_xlsx(p):
    ws = load_workbook(p, data_only=True)["QA"]
    rows = list(ws.iter_rows(values_only=True))
    return [str(h) for h in rows[0]], [r for r in rows[1:] if r and r[0]]


def main():
    head, team = doc_xlsx(QA / "qa_thu.xlsx")
    team = [r for r in team if str(r[0]).startswith("Q")]
    ai = []
    for f in FILES_AI:
        h2, rr = doc_xlsx(GOC / f)
        assert h2 == head, f"cot cua {f} khac qa_thu.xlsx"
        ai += rr
    i_tt = head.index("trang_thai")
    bo = [r[0] for r in ai if str(r[i_tt] or "") == "bo"]
    allr = team + [r for r in ai if r[0] not in bo]
    ids = [r[0] for r in allr]
    assert len(ids) == len(set(ids)), "trung qid"
    # 1) gop thanh mot xlsx, roi dung CHINH validate_qa.py cua nhom de kiem va xuat jsonl
    wb = Workbook()
    ws = wb.active
    ws.title = "QA"
    ws.append(head)
    for r in allr:
        ws.append(list(r))
    xlsx = QA / "qa_bo_227.xlsx"
    wb.save(xlsx)
    out = QA / "qa_bo_227.jsonl"
    p = subprocess.run([sys.executable, str(ROOT / "src" / "validate_qa.py"), str(xlsx), "--corpus",
                        str(ROOT / "data" / "corpus" / "units.jsonl"), "--out", str(out)],
                       capture_output=True, text=True, cwd=ROOT)
    loi = [x for x in p.stdout.splitlines() if x.startswith("[LOI]")]
    # loi duy nhat duoc chap nhan: ty le cau LLM > 30% (da biet, ghi trong nhat ky ra soat)
    loi_khac = [x for x in loi if "LLM goi y" not in x]
    if loi_khac:
        print("\n".join(loi_khac))
        raise SystemExit("validate_qa.py bao loi - dung lai")
    items = [json.loads(x) for x in out.read_text(encoding="utf-8").splitlines()]
    for it in items:
        it["da_duyet"] = bool(it.get("reviewer"))
    out.write_text("\n".join(json.dumps(i, ensure_ascii=False) for i in items) + "\n", encoding="utf-8")

    # 2) chia DEV phan tang theo loai, chi lay tu cau AI. Neu da co chia_dev_test.json thi dung lai (dong bang).
    if CHIA.exists():
        dev = set(json.loads(CHIA.read_text(encoding="utf-8"))["dev"])
    else:
        dev = chia_moi(items)
        CHIA.write_text(json.dumps({"seed": SEED, "n_dev": N_DEV, "dev": sorted(dev)}, ensure_ascii=False, indent=1),
                        encoding="utf-8")
    d_items = [i for i in items if i["qid"] in dev]
    t_items = [i for i in items if i["qid"] not in dev]
    for name, L in (("qa_dev.jsonl", d_items), ("qa_test.jsonl", t_items)):
        (QA / name).write_text("\n".join(json.dumps(i, ensure_ascii=False) for i in L) + "\n", encoding="utf-8")
    bao_cao(items, d_items, t_items, p.stdout, bo)


def chia_moi(items):
    rng = random.Random(SEED)
    pool = defaultdict(list)
    for it in items:
        if not it["da_duyet"]:
            pool[it["type"]].append(it["qid"])
    n_ai = sum(len(v) for v in pool.values())
    dev = []
    quota = {k: N_DEV * len(v) / n_ai for k, v in pool.items()}
    so = {k: int(q) for k, q in quota.items()}
    for k in sorted(quota, key=lambda k: -(quota[k] - so[k]))[:N_DEV - sum(so.values())]:
        so[k] += 1
    for k in sorted(pool):
        v = sorted(pool[k])
        dev += rng.sample(v, so[k])
    return set(dev)


def bao_cao(items, d_items, t_items, stdout, bo):
    def bang(L):
        c = Counter(i["type"] for i in L)
        return ", ".join(f"{k} {c[k]}" for k in sorted(c))
    co_gold = lambda L: sum(1 for i in L if i["gold"])
    md = ["# Chia bộ câu hỏi đánh giá (sinh bởi gop_va_chia_bo_qa.py)", "",
          f"Seed {SEED}. Tổng {len(items)} câu: {sum(i['da_duyet'] for i in items)} câu đã có người duyệt "
          f"(20 câu nhóm tự soạn Q001–Q020 + câu AI đã duyệt qua phiếu), "
          f"{sum(not i['da_duyet'] for i in items)} câu **chưa có người duyệt**.", "",
          "| Tập | Số câu | Có căn cứ (dùng cho truy hồi) | Đã duyệt | Theo loại |", "|---|---|---|---|---|",
          f"| DEV | {len(d_items)} | {co_gold(d_items)} | {sum(i['da_duyet'] for i in d_items)} | {bang(d_items)} |",
          f"| TEST | {len(t_items)} | {co_gold(t_items)} | {sum(i['da_duyet'] for i in t_items)} | {bang(t_items)} |", "",
          "Quy tắc: DEV dùng để chọn cấu hình; TEST chỉ chạy **một lần** ở cuối. Khi báo cáo, tách số của "
          "nhóm câu đã duyệt và của toàn bộ TEST. Câu AI chưa duyệt phải ghi rõ là chưa duyệt.", "",
          f"Câu bị loại khi duyệt (trang_thai = bo): {', '.join(bo) or 'chưa có'}.", "",
          "validate_qa.py:", "```", stdout.strip()[-3000:], "```"]
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md[:9]))


if __name__ == "__main__":
    main()
