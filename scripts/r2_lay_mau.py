# -*- coding: utf-8 -*-
"""
r2_lay_mau.py - R2: lap ke hoach mau va sheet cham tren do thi kg-v1.0 (tai lap duoc bang seed co dinh).

Dau ra (data/danh_gia/):
  sample_precision.csv   mau cham precision theo tang (CO rule_id, tang - de R5 tinh, KHONG gui nguoi cham)
  sample_unresolved.csv  40 dong "van ban ngoai corpus" ngau nhien + toan bo "khong ton tai trong corpus"
  sample_recall.csv      100 don vi Khoan/Diem: 20 chung, 40 Minh, 40 Bac
  sampling_log.json      seed, tag, commit, kich thuoc tong the va so mau tung tang, pilot, chia recall
  sheet_cham_Minh.xlsx, sheet_cham_Bac.xlsx   sheet rieng moi nguoi: huong_dan, precision, unresolved, recall
                         (AN rule_id / tang; sheet recall KHONG co canh he thong; cum_goc to dam trong van ban nguon)
Ke hoach mau (Huong_dan_viet_paper_KG_v3/02_R2): THAM_CHIEU cung van ban lay mau 150; THAM_CHIEU lien van ban,
UY_QUYEN, QUY_DINH_CHI_TIET, DINH_NGHIA cham toan bo. Pilot R3: 20 dong chung dau sheet, 4 dong moi tang.
Chi chay tren tag kg-v1.0 voi data/ va src/ khop tag (kiem tra truoc khi ghi); --thu de chay thu khong kiem tag.
Chay: python scripts/r2_lay_mau.py
"""
import csv
import json
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORPUS, GRAPH, OUT = ROOT / "data" / "corpus", ROOT / "data" / "graph", ROOT / "data" / "danh_gia"
SEED = 20261007
TAG = "kg-v1.0"
N_CUNG_VB = 150
N_NGOAI = 40
N_PILOT_MOI_TANG = 4
N_RECALL, N_RECALL_CHUNG = 100, 20
NGUOI = ("Minh", "Bac")
TANG = ("THAM_CHIEU_cung_vb", "THAM_CHIEU_lien_vb", "UY_QUYEN", "QUY_DINH_CHI_TIET", "DINH_NGHIA")
NHAN_PRECISION = "DUNG / SAI_DICH / KHONG_PHAI"
NHAN_UNRESOLVED = "NGOAI_DUNG / TRONG_CORPUS / KHONG_TON_TAI_DUNG / KHONG_PHAI"


def doc(x):
    return x.split(".")[0]


def load_csv(p):
    return list(csv.DictReader(open(p, encoding="utf-8-sig")))


def tong_the(refs, edges, unres):
    """Chia tang theo thu tu file (on dinh). DINH_NGHIA lay tu edges.csv. Unresolved bo dong trung hoan toan."""
    t = {
        "THAM_CHIEU_cung_vb": [r for r in refs if r["loai"] == "THAM_CHIEU" and doc(r["nguon"]) == doc(r["dich"])],
        "THAM_CHIEU_lien_vb": [r for r in refs if r["loai"] == "THAM_CHIEU" and doc(r["nguon"]) != doc(r["dich"])],
        "UY_QUYEN": [r for r in refs if r["loai"] == "UY_QUYEN"],
        "QUY_DINH_CHI_TIET": [r for r in refs if r["loai"] == "QUY_DINH_CHI_TIET"],
        "DINH_NGHIA": [{**r, "cap_dich": "khai_niem", "rule_id": "(build_graph: Giai thich tu ngu)"}
                       for r in edges if r["loai"] == "DINH_NGHIA"],
    }
    seen, u = set(), []
    for r in unres:
        k = (r["nguon"], r["dich"], r["loai"], r["cum_goc"])
        if k not in seen:
            seen.add(k)
            u.append(r)
    t_un = {"ngoai_corpus": [r for r in u if r["ly_do"] == "van ban ngoai corpus"],
            "khong_ton_tai": [r for r in u if r["ly_do"] == "khong ton tai trong corpus"]}
    return t, t_un


def lay_mau(refs, edges, unres, units):
    """Tra ve (precision, unresolved, recall, log) - chi phu thuoc du lieu va SEED."""
    rng = random.Random(SEED)
    t, t_un = tong_the(refs, edges, unres)
    plan = {"THAM_CHIEU_cung_vb": N_CUNG_VB}
    mau = {k: rng.sample(v, min(plan.get(k, len(v)), len(v))) for k, v in t.items()}
    pilot = [r for k in TANG for r in rng.sample(mau[k], min(N_PILOT_MOI_TANG, len(mau[k])))]
    pid = {id(r) for r in pilot}
    con_lai = [dict(r, tang=k) for k in TANG for r in mau[k] if id(r) not in pid]
    rng.shuffle(con_lai)
    pilot = [dict(r, tang=next(k for k in TANG if any(r is x for x in mau[k]))) for r in pilot]
    rng.shuffle(pilot)
    precision = [dict(r, sample_id=f"P{i:03d}", dot="pilot" if i <= len(pilot) else "chinh")
                 for i, r in enumerate(pilot + con_lai, 1)]

    un = rng.sample(t_un["ngoai_corpus"], min(N_NGOAI, len(t_un["ngoai_corpus"]))) + t_un["khong_ton_tai"]
    rng.shuffle(un)
    unresolved = [dict(r, sample_id=f"U{i:03d}") for i, r in enumerate(un, 1)]

    du = [u for u in units if u["level"] in ("khoan", "diem") and (u.get("text") or "").strip()]
    chon = rng.sample(du, N_RECALL)
    n_rieng = (N_RECALL - N_RECALL_CHUNG) // len(NGUOI)
    nhom = ["chung"] * N_RECALL_CHUNG + [n for n in NGUOI for _ in range(n_rieng)]
    recall = [{"sample_id": f"R{i:03d}", "unit_id": u["id"], "nhom": g} for i, (u, g) in enumerate(zip(chon, nhom), 1)]

    log = {
        "seed": SEED,
        "tong_the": {**{k: len(v) for k, v in t.items()},
                     "unresolved_ngoai_corpus": len(t_un["ngoai_corpus"]),
                     "unresolved_khong_ton_tai": len(t_un["khong_ton_tai"]),
                     "recall_don_vi_khoan_diem_co_noi_dung": len(du)},
        "so_mau": {**{k: len(mau[k]) for k in TANG},
                   "unresolved_ngoai_corpus": min(N_NGOAI, len(t_un["ngoai_corpus"])),
                   "unresolved_khong_ton_tai": len(t_un["khong_ton_tai"]), "recall": N_RECALL},
        "cach_cham": {"THAM_CHIEU_cung_vb": "lay mau", **{k: "toan bo" for k in TANG[1:]},
                      "unresolved_ngoai_corpus": "lay mau", "unresolved_khong_ton_tai": "toan bo"},
        "precision_tong_dong": len(precision),
        "pilot": {"so_dong": len(pilot), "moi_tang": N_PILOT_MOI_TANG,
                  "sample_id": [r["sample_id"] for r in precision if r["dot"] == "pilot"]},
        "recall_chia": {"chung": N_RECALL_CHUNG, **{n: n_rieng for n in NGUOI},
                        "moi_nguoi_cham": N_RECALL_CHUNG + n_rieng},
        "nguoi_cham": list(NGUOI),
    }
    return precision, unresolved, recall, log


def git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True).stdout.strip()


def kiem_tag():
    """data/ va src/ phai khop tag; tra ve commit cua tag."""
    commit = git("rev-list", "-n", "1", TAG)
    if not commit:
        sys.exit(f"Khong tim thay tag {TAG}")
    khac = git("status", "--porcelain", "--", "data/graph", "data/corpus", "src")
    khac += git("diff", "--name-only", TAG, "HEAD", "--", "data/graph", "data/corpus", "src")
    if khac:
        sys.exit(f"data/ hoac src/ khac tag {TAG} - khong lay mau:\n{khac}")
    return commit


# ------------------------------------------------------------------ sheet
def noi_dung(uid, units, nodes):
    if uid in units:
        u = units[uid]
        parts = []
        for x in (u.get("heading"), u.get("lead"), u.get("text")):
            x = (x or "").strip()
            if x and x not in parts:
                parts.append(x)
        return " ".join(parts)
    n = nodes.get(uid)
    return f"[{n['nhan']}] {n['ten']}" if n else "(khong co trong corpus)"


def cau_dan_cha(uid, units):
    out, u = [], units.get(units.get(uid, {}).get("parent_id") or "")
    while u:
        if u.get("lead"):
            out.append(f"[{u['id']}] {u['lead']}")
        u = units.get(u.get("parent_id") or "")
    return " || ".join(reversed(out))


def to_dam(text, cum):
    """CellRichText: to dam cum_goc trong van ban nguon (khong thay thi giu nguyen van ban)."""
    from openpyxl.cell.rich_text import CellRichText, TextBlock
    from openpyxl.cell.text import InlineFont
    k = text.find(cum) if cum else -1
    if k < 0:
        return text
    return CellRichText(text[:k], TextBlock(InlineFont(b=True), cum), text[k + len(cum):])


HUONG_DAN = [
    ("Sheet cham R3 (precision, unresolved) va R4 (recall)", ""),
    ("Nguoi cham", "{nguoi}"),
    ("Do thi", "kg-v1.0 (commit {commit}); seed {seed}"),
    ("Doc truoc", "Huong_dan_viet_paper_KG_v3/03_R3_Cham_precision_canh.docx va 04_R4_Cham_recall.docx"),
    ("Cham DOC LAP", "Khong trao doi tung dong voi nguoi kia cho toi khi ca hai xong (tru buoi pilot)."),
    ("precision", "Cot 'nhan': " + NHAN_PRECISION + ". Ghi chu BAT BUOC voi moi nhan khac DUNG. "
     "20 dong dot = pilot o dau sheet cham truoc, roi hai nguoi so sanh."),
    ("precision - cach doc", "Doc cum goc (to dam) trong van ban nguon + cau dan cap cha, tu xac dinh dich dung, "
     "roi so voi cot 'dich' va 'noi_dung_dich'. Khong chac: chon phan doan tot nhat, ghi 'khong chac'."),
    ("unresolved", "Cot 'nhan': " + NHAN_UNRESOLVED + ". He thong da xep dong nay vao 'quyet_dinh_he_thong'."),
    ("recall", "60 don vi (20 chung + 40 rieng). Liet ke MOI dan chieu toi don vi cu the, MOT dong moi dich "
     "(chen them dong, chep unit_id). Dich ghi theo ma, vd L91_2025.D8.K3; ngoai corpus ghi NGOAI:<so hieu>. "
     "Khong co dan chieu: ghi 'khong co'. Khong tinh cum chung chung ('quy dinh cua phap luat')."),
    ("Ma don vi", "<VB>.D<dieu>.K<khoan>.P<diem>; diem đ viet Pdd. Vd ND330_2026.D43.K1.Pc"),
]


def ghi_sheet(path, nguoi, precision, unresolved, recall, units, nodes, commit):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font
    wb = Workbook()
    ws = wb.active
    ws.title = "huong_dan"
    for a, b in HUONG_DAN:
        ws.append([a, b.format(nguoi=nguoi, commit=commit[:7], seed=SEED)])
    ws["A1"].font = Font(b=True, size=13)
    ws.column_dimensions["A"].width, ws.column_dimensions["B"].width = 24, 140

    def bang(title, head, rows, rong):
        s = wb.create_sheet(title)
        s.append(head)
        for c in s[1]:
            c.font = Font(b=True)
        for r in rows:
            s.append(r)
        for i, w in enumerate(rong, 1):
            s.column_dimensions[s.cell(1, i).column_letter].width = w
        for row in s.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
        s.freeze_panes = "A2"

    bang("precision",
         ["sample_id", "dot", "loai", "nguon", "cau_dan_cap_cha", "van_ban_nguon (cum goc to dam)", "cum_goc",
          "dich", "noi_dung_dich", "nhan", "ghi_chu"],
         [[r["sample_id"], r["dot"], r["loai"], r["nguon"], cau_dan_cha(r["nguon"], units),
           to_dam(noi_dung(r["nguon"], units, nodes), r["cum_goc"] or nodes.get(r["dich"], {}).get("ten", "")),
           r["cum_goc"], r["dich"], noi_dung(r["dich"], units, nodes), "", ""] for r in precision],
         [10, 7, 18, 22, 40, 70, 30, 24, 60, 12, 30])
    bang("unresolved",
         ["sample_id", "nguon", "cau_dan_cap_cha", "van_ban_nguon (cum goc to dam)", "cum_goc", "dich_he_thong",
          "quyet_dinh_he_thong", "nhan", "dich_dung_neu_TRONG_CORPUS", "ghi_chu"],
         [[r["sample_id"], r["nguon"], cau_dan_cha(r["nguon"], units),
           to_dam(noi_dung(r["nguon"], units, nodes), r["cum_goc"]), r["cum_goc"], r["dich"],
           "ngoai corpus" if r["ly_do"] == "van ban ngoai corpus" else "dich khong ton tai trong corpus",
           "", "", ""] for r in unresolved],
         [10, 22, 40, 70, 30, 26, 22, 14, 26, 30])
    rng = random.Random(f"{SEED}-{nguoi}")
    mine = [r for r in recall if r["nhom"] in ("chung", nguoi)]
    rng.shuffle(mine)
    bang("recall",
         ["sample_id", "unit_id", "cau_dan_cap_cha", "nguyen_van", "cum_dan_chieu", "dich", "ngoai_corpus (co/khong)",
          "ghi_chu"],
         [[r["sample_id"], r["unit_id"], cau_dan_cha(r["unit_id"], units), noi_dung(r["unit_id"], units, nodes),
           "", "", "", ""] for r in mine],
         [10, 24, 40, 80, 30, 26, 12, 30])
    wb.properties.creator = "r2_lay_mau.py"
    wb.save(path)


def main():
    thu = "--thu" in sys.argv
    commit = git("rev-list", "-n", "1", TAG) if thu else kiem_tag()
    units_l = [json.loads(x) for x in (CORPUS / "units.jsonl").read_text(encoding="utf-8").splitlines()]
    units = {u["id"]: u for u in units_l}
    nodes = {r["id"]: r for r in load_csv(GRAPH / "nodes.csv")}
    precision, unresolved, recall, log = lay_mau(load_csv(GRAPH / "refs.csv"), load_csv(GRAPH / "edges.csv"),
                                                load_csv(GRAPH / "unresolved.csv"), units_l)
    OUT.mkdir(parents=True, exist_ok=True)
    cot_p = ["sample_id", "dot", "tang", "nguon", "dich", "loai", "cap_dich", "cum_goc", "rule_id"]
    cot_u = ["sample_id", "nguon", "dich", "loai", "cap_dich", "cum_goc", "ly_do", "rule_id"]
    for name, rows, cols in (("sample_precision.csv", precision, cot_p), ("sample_unresolved.csv", unresolved, cot_u),
                             ("sample_recall.csv", recall, ["sample_id", "unit_id", "nhom"])):
        with open(OUT / name, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    log = {"phien_ban": TAG, "commit": commit, "chay_thu": thu, **log}
    (OUT / "sampling_log.json").write_text(json.dumps(log, ensure_ascii=False, indent=2) + "\n",
                                           encoding="utf-8", newline="\n")
    for n in NGUOI:
        ghi_sheet(OUT / f"sheet_cham_{n}.xlsx", n, precision, unresolved, recall, units, nodes, commit)
    print(json.dumps({k: log[k] for k in ("tong_the", "so_mau", "precision_tong_dong")}, ensure_ascii=False))
    print(f"-> {OUT.relative_to(ROOT)} (commit {commit[:7]}{', CHAY THU' if thu else ''})")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
