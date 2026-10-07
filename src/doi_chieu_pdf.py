# -*- coding: utf-8 -*-
"""
doi_chieu_pdf.py - Chuong 6: doi chieu BAN LAM VIEC (.docx) voi BAN OCR cua PDF (van ban goc, ban quet).

Cach lam (kich ban "co ban text": OCR chi de kiem tra, soat bang mat cac cho lech):
  1. Ban text  = than van ban (tu Dieu/Chuong dau den truoc "Noi nhan") cua file .docx, CHUA ap dung corrections,
                 qua clean_text()/normalize_text() nhu parser.
     Ban OCR   = data/interim/ocr/<doc>__ocr.txt (ocr_pdf.py, cau hinh 1) - bo so trang, chuan hoa.
  2. Can theo TU (difflib), cat phan dau/cuoi khong khop (quoc hieu, chu ky, phu luc) -> CER/WER tren phan than.
  3. Moi cho lech duoc phan loai so bo:
       trinh_bay  : OCR them so trang / dau trang / dong quoc hieu... (khong phai noi dung)
       ocr_sai    : it nhat MOT lan OCR khac (cau hinh/mo hinh khac: data/interim/ocr2/, ocr3/) doc DUNG nguyen
                    van ban text o cho do -> chu in ro dung nhu ban text, lan 1 nhan dang sai
                    (neu ban text sai, kho co lan OCR nao "tinh co" doc ra dung chuoi sai do)
       can_soat   : moi lan OCR deu lech ban text -> phai xem anh trang PDF (soat_anh.py) roi ghi ket luan
  4. Ghi docs/ch06/<doc>_lech.csv (cot ket_luan dien san cho 2 loai dau; can_soat de trong cho nguoi soat)
     va in tong hop. Ket luan cuoi cung nam trong docs/ch06/ket_luan_soat.csv (doc_id, vi_tri, ket_luan, can_cu).

Chay: python src/doi_chieu_pdf.py [doc_id ...]
"""
import csv
import difflib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import parse_legal as pl  # noqa: E402
from text_norm import normalize_text  # noqa: E402

try:
    from rapidfuzz.distance import Levenshtein
except ImportError:                                   # CER/WER cham hon nhung van dung
    Levenshtein = None

ROOT = Path(__file__).resolve().parents[1]
OCR1 = ROOT / "data" / "interim" / "ocr"
OCR_KHAC = [ROOT / "data" / "interim" / d for d in ("ocr2", "ocr3")]   # cac lan OCR cau hinh khac
OUT = ROOT / "docs" / "ch06"
KL = OUT / "ket_luan_soat.csv"
RE_TRANG = re.compile(r"<<<TRANG (\d+)>>>")


def edit(a, b):
    if Levenshtein:
        return Levenshtein.distance(a, b)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def ban_text(doc_id):
    """Than van ban tu .docx, KHONG ap dung corrections (de corrections cung duoc kiem)."""
    f = pl.RAW / f"{doc_id}__text_tvpl.docx"
    lines = pl.clean_text(pl.extract_docx(f)).split("\n")
    _, body, _ = pl.split_sections(lines)
    return " ".join(body).split()


def la_dong_so_trang(ln):
    """Dong chi co 1 'tu' ngan (<= 4 ky tu) co chu so hoac ky tu hay bi doc nham voi chu so (I, l, |, O, S)."""
    ws = ln.split()
    return len(ws) == 1 and len(ws[0]) <= 4 and bool(re.search(r"[0-9IlOoSs|ÌỈĨÍìỉĩí]", ws[0]))


def ban_ocr(path, dong_rieng=None):
    """Tra ve (danh sach tu, danh sach trang cua tung tu). dong_rieng (set) nhan chi so cac tu nam MOT MINH
    tren mot dong ngan - thuong la so trang."""
    words, pages, trang = [], [], 0
    for ln in path.read_text(encoding="utf-8").split("\n"):
        m = RE_TRANG.match(ln.strip())
        if m:
            trang = int(m.group(1))
            continue
        ln = normalize_text(ln)
        if not ln or any(p.match(ln) for p in pl.NOISE_PATTERNS):
            continue
        if dong_rieng is not None and la_dong_so_trang(ln):
            dong_rieng.add(len(words))
        for w in ln.split():
            words.append(w)
            pages.append(trang)
    return words, pages


def can_chinh(ref, hyp):
    """Can theo tu; cat phan dau/cuoi OCR nam ngoai than van ban."""
    sm = difflib.SequenceMatcher(a=ref, b=hyp, autojunk=False)
    ops = sm.get_opcodes()
    eq = [o for o in ops if o[0] == "equal" and o[2] - o[1] >= 5]
    j_lo, j_hi = (eq[0][3], eq[-1][4]) if eq else (0, len(hyp))
    lech = []
    for op, i1, i2, j1, j2 in ops:
        if op == "equal":
            continue
        if j2 <= j_lo and i1 == 0 and op == "insert" or (j1 >= j_hi and op == "insert"):
            continue                                   # quoc hieu truoc than / chu ky, phu luc sau than
        lech.append((op, i1, i2, max(j1, j_lo) if op == "insert" else j1, j2))
    return lech, (j_lo, j_hi)


LA_TRINH_BAY = re.compile(r"^(\d{1,3}|[-–—_.,;:|/\\'\"`~*•]+|CÔNG|BÁO|Trang)$")


def phan_loai(op, rt, ht):
    """Loai so bo khong can OCR lan 2."""
    if op == "insert" and all(LA_TRINH_BAY.match(w) for w in ht.split()):
        return "trinh_bay", "OCR thêm số trang / ký hiệu lề trang, không phải nội dung"
    return None, ""


def cac_lan_ocr_khac(ref, doc_id):
    """Voi moi lan OCR khac (ocr2, ocr3...): tap tu va khe (gap) cua ban text bi lech."""
    out = []
    for d in OCR_KHAC:
        p = d / f"{doc_id}__ocr.txt"
        if not p.exists():
            continue
        hyp, _ = ban_ocr(p)
        lech, _ = can_chinh(ref, hyp)
        tu, khe = set(), set()
        for _, i1, i2, _, _ in lech:
            if i1 < i2:
                tu.update(range(i1, i2))
            else:
                khe.add(i1)
        out.append((d.name, tu, khe))
    return out


def khop_o_lan(i1, i2, tu, khe):
    """Lan OCR nay doc DUNG nguyen van ban text o doan [i1, i2) (hoac khe i1 neu i1 == i2)?"""
    if i1 < i2:
        return not any(i in tu for i in range(i1, i2)) and not any(i1 < g < i2 for g in khe)
    return i1 not in khe and (i1 - 1) not in tu and i1 not in tu


def doi_chieu(doc_id, ket_luan_cu):
    ref = ban_text(doc_id)
    dong_rieng = set()
    hyp, trang = ban_ocr(OCR1 / f"{doc_id}__ocr.txt", dong_rieng)
    lech, (j_lo, j_hi) = can_chinh(ref, hyp)
    body_hyp = hyp[j_lo:j_hi]
    rs, hs = " ".join(ref), " ".join(body_hyp)
    cer = edit(rs, hs) / max(len(rs), 1)
    wer = edit(ref, body_hyp) / max(len(ref), 1)
    khac = cac_lan_ocr_khac(ref, doc_id)
    rows = []
    for op, i1, i2, j1, j2 in lech:
        rt, ht = " ".join(ref[i1:i2]), " ".join(hyp[j1:j2])
        kl, cc = phan_loai(op, rt, ht)
        if kl is None and op == "insert" and all(j in dong_rieng for j in range(j1, j2)):
            kl, cc = "trinh_bay", "OCR thêm một dòng ngắn đứng riêng (số trang bị đọc sai), không phải nội dung"
        if kl is None:
            dung = [ten for ten, tu, khe in khac if khop_o_lan(i1, i2, tu, khe)]
            if dung:
                kl, cc = "ocr_sai", f"Lần OCR khác ({', '.join(dung)}) đọc đúng nguyên văn bản text ở chỗ này"
            elif rt and rt.lower() == ht.lower():
                kl, cc = "trinh_bay", "Chỉ khác chữ hoa/thường (không đổi nội dung) – không sửa"
        vi_tri = f"{i1}-{i2}"
        if (doc_id, vi_tri) in ket_luan_cu:
            kl, cc = ket_luan_cu[(doc_id, vi_tri)]
        rows.append({
            "vi_tri": vi_tri, "trang_pdf": trang[j1] if j1 < len(trang) else (trang[-1] if trang else ""),
            "loai": {"replace": "thay", "delete": "thieu_trong_ocr", "insert": "thua_trong_ocr"}[op],
            "ban_text": rt, "ban_ocr": ht,
            "ngu_canh": " ".join(ref[max(0, i1 - 6):i1]) + " [...] " + " ".join(ref[i2:i2 + 6]),
            "j": f"{j1}-{j2}", "ket_luan": kl or "can_soat", "can_cu": cc})
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / f"{doc_id}_lech.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["vi_tri"])
        w.writeheader()
        w.writerows(rows)
    return {"doc_id": doc_id, "so_tu_text": len(ref), "so_tu_ocr": len(body_hyp), "cer": cer, "wer": wer,
            "so_lech": len(rows), "trang_ocr": max(trang) if trang else 0,
            "dem": {k: sum(r["ket_luan"] == k for r in rows)
                    for k in ("trinh_bay", "ocr_sai", "text_sai", "khong_ro", "can_soat")},
            "so_lan_ocr": 1 + len(khac)}


def doc_ket_luan():
    out = {}
    if KL.exists():
        for r in csv.DictReader(open(KL, encoding="utf-8-sig")):
            out[(r["doc_id"], r["vi_tri"])] = (r["ket_luan"], r["can_cu"])
    return out


def main(ids):
    kl = doc_ket_luan()
    ids = ids or sorted(p.name.split("__")[0] for p in OCR1.glob("*__ocr.txt"))
    tong = []
    for d in ids:
        r = doi_chieu(d, kl)
        tong.append(r)
        print(f"{d:<11} CER {r['cer']:.4f}  WER {r['wer']:.4f}  lech {r['so_lech']:>4}  "
              + "  ".join(f"{k} {v}" for k, v in r["dem"].items()) + f"  ({r['so_lan_ocr']} lan OCR)")
    (OUT / "tong_hop.json").write_text(json.dumps(tong, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
