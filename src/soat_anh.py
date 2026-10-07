# -*- coding: utf-8 -*-
"""
soat_anh.py - Chuong 6: xu ly cac cho lech 'can_soat' (moi lan OCR toan trang deu lech ban text).

Buoc 1 - OCR LAI TUNG VUNG CHU: cat dung vung chu cua cho lech tren anh trang (toa do tu Tesseract), phong to x3,
         OCR lai bang 3 dong co (tessdata_fast LSTM, tessdata_best_int LSTM, legacy --oem 0), 3 bien the anh, che do 1 dong (psm 7).
         Neu mot lan doc lai ra DUNG nguyen van ban text -> ket luan 'ocr_sai' (chu in dung nhu ban text;
         lan OCR toan trang mat dau vi chu nho). Ghi vao docs/ch06/ket_luan_soat.csv, cot can_cu ghi ro ket qua.
Buoc 2 - ANH SOAT BANG MAT: cac cho con lai duoc cat thanh o anh (vung chu + nhan TEXT / OCR), ghep luoi,
         ghi docs/ch06/anh_soat/<doc>_<k>.png + <doc>_chi_muc.csv de nguoi soat xem va dien ket luan.

Chay: python src/soat_anh.py <doc_id> [--moi-anh 16] [--tessdata-best DIR]
"""
import argparse
import csv
import difflib
import io
import json
import re
import sys
from pathlib import Path

import pymupdf
import pytesseract
from PIL import Image, ImageDraw, ImageFont, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
import doi_chieu_pdf as dc  # noqa: E402
from text_norm import normalize_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
BOX = ROOT / "data" / "interim" / "ocr_box"
ANH = dc.OUT / "anh_soat"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
TESS_BEST = "/home/claude/tessdata/best"
TESS_LEGACY = "/home/claude/tessdata/fast"      # tessdata 4.0.0 (co dong co legacy, dung --oem 0)


def anh_trang(doc_id, trang, _c={}):
    """Anh trang 300 dpi, tien xu ly GIONG ocr_pdf.py (xam + tang tuong phan) de toa do khop lan OCR 1."""
    k = (doc_id, trang)
    if k not in _c:
        pix = pymupdf.open(RAW / f"{doc_id}.pdf")[trang - 1].get_pixmap(dpi=300)
        _c.clear()
        _c[k] = ImageOps.autocontrast(ImageOps.grayscale(Image.open(io.BytesIO(pix.tobytes("png")))))
    return _c[k]


def tu_co_toa_do(doc_id, trang):
    """[(tu_da_chuan_hoa, (x0, y0, x1, y1), ma_dong)] cua trang, luu dem o data/interim/ocr_box/."""
    BOX.mkdir(parents=True, exist_ok=True)
    f = BOX / f"{doc_id}_p{trang}.json"
    if f.exists():
        return [(w, tuple(b), l) for w, b, l in json.loads(f.read_text(encoding="utf-8"))]
    d = pytesseract.image_to_data(anh_trang(doc_id, trang), lang="vie", config="--psm 4",
                                  output_type=pytesseract.Output.DICT)
    out = []
    for i, w in enumerate(d["text"]):
        w = normalize_text(w)
        if w:
            out.append((w, (d["left"][i], d["top"][i], d["left"][i] + d["width"][i], d["top"][i] + d["height"][i]),
                        f"{d['block_num'][i]}-{d['par_num'][i]}-{d['line_num'][i]}"))
    f.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    return out


def bo_dau_cau(s):
    return re.sub(r"[^\w\s]", "", s).strip()


BIEN_THE = (("x3", 3, None), ("x2", 2, None), ("x3_nguong190", 3, 190))


def ocr_lai(img, box, tess=None, nhieu_dong=False, oem=None):
    """Doc lai mot vung chu voi vai bien the anh; sinh lan luot (bien_the, chuoi_doc_duoc)."""
    x0, y0, x1, y1 = box
    pad = 6
    c = img.crop((max(0, x0 - pad), max(0, y0 - pad), x1 + pad, y1 + pad))
    cfg = ("--psm 6" if nhieu_dong else "--psm 7") + (f" --oem {oem}" if oem is not None else "") \
        + (f" --tessdata-dir {tess}" if tess else "")
    for ten, k, nguong in BIEN_THE:
        v = c.resize((c.width * k, c.height * k), Image.LANCZOS)
        if nguong:
            v = v.point(lambda p, t=nguong: 255 if p > t else 0)
        v = ImageOps.expand(v, border=40, fill=255)
        try:
            yield ten, normalize_text(pytesseract.image_to_string(v, lang="vie", config=cfg).replace("\n", " "))
        except pytesseract.TesseractError:
            yield ten, ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("doc_id")
    ap.add_argument("--moi-anh", type=int, default=24)
    ap.add_argument("--tessdata-best", default=TESS_BEST)
    ap.add_argument("--xem-lai", action="store_true",
                    help="dung lai anh cua cac cho DA ket luan bang soat anh (de nguoi khac kiem tra lai)")
    a = ap.parse_args()
    d = a.doc_id
    rows = [r for r in csv.DictReader(open(dc.OUT / f"{d}_lech.csv", encoding="utf-8-sig"))
            if (r["can_cu"].startswith("Soát ảnh") if a.xem_lai else r["ket_luan"] == "can_soat")]
    global ANH, DUOI
    DUOI = "png"
    if a.xem_lai:                                       # bo anh luu kem bien ban: JPEG cho gon
        ANH, DUOI = ANH / "xem_lai", "jpg"
    hyp, trang_cua = dc.ban_ocr(dc.OCR1 / f"{d}__ocr.txt")
    # chi so dau tien cua moi trang trong hyp
    dau_trang = {}
    for j, t in enumerate(trang_cua):
        dau_trang.setdefault(t, j)
    ban_do = {}                                        # (trang) -> {j_trong_hyp: (box, dong)}

    def toa_do(t):
        if t not in ban_do:
            ws = tu_co_toa_do(d, t)
            js = [j for j in range(len(hyp)) if trang_cua[j] == t]
            sm = difflib.SequenceMatcher(a=[hyp[j] for j in js], b=[w for w, _, _ in ws], autojunk=False)
            m = {}
            for blk in sm.get_matching_blocks():
                for k in range(blk.size):
                    m[js[blk.a + k]] = ws[blk.b + k][1:]
            ban_do[t] = m
        return ban_do[t]

    ref = dc.ban_text(d)
    tu_dong, con_lai = [], []
    for r in rows:
        i1, i2 = map(int, r["vi_tri"].split("-"))
        j1, j2 = map(int, r["j"].split("-"))
        t = int(r["trang_pdf"])
        m = toa_do(t)
        # vung chu can doc lai va doan ban text tuong ung
        if r["loai"] == "thay":
            idx, dich = list(range(j1, j2)), ref[i1:i2]
        elif r["loai"] == "thieu_trong_ocr":             # OCR bo sot tu: doc lai vung giua 2 tu lien ke
            idx, dich = [j1 - 1, j1], ref[max(0, i1 - 1):i2 + 1]
        else:                                             # OCR thua tu: doc lai vung gom tu thua + 2 tu lien ke
            idx, dich = list(range(j1 - 1, j2 + 1)), ref[max(0, i1 - 1):i1 + 1]
        boxes = [m[j] for j in idx if j in m]
        r["_box"] = None
        if boxes and len(boxes) == len(idx):
            bs = [b for b, _ in boxes]
            r["_box"] = (min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs))
            r["_nhieu_dong"] = len({l for _, l in boxes}) > 1
        r["_doc_lai"] = ""
        if r["_box"] and dich and not a.xem_lai:
            img = anh_trang(d, t)
            doc_lai, dung = [], None
            muc = bo_dau_cau(" ".join(dich))
            for ten, tess, oem in (("legacy", TESS_LEGACY, 0), ("best", a.tessdata_best, None), ("fast", None, None)):
                for bt, s in ocr_lai(img, r["_box"], tess, r["_nhieu_dong"], oem):
                    doc_lai.append((f"{ten}/{bt}", s))
                    if bo_dau_cau(s) and bo_dau_cau(s) == muc:
                        dung = (f"{ten}/{bt}", s)
                        break
                if dung:
                    break
            if dung:
                tu_dong.append({"doc_id": d, "vi_tri": r["vi_tri"], "ket_luan": "ocr_sai",
                                "can_cu": f"OCR lại vùng chữ ({dung[0]}) đọc đúng nguyên văn bản text '{dung[1]}'"})
                continue
            r["_doc_lai"] = "; ".join(sorted({s for _, s in doc_lai}))
        con_lai.append(r)
    # ghi ket luan tu dong (giu ket luan tay da co)
    import fcntl
    with open(dc.OUT / ".khoa", "w") as khoa:          # nhieu tien trinh cung ghi 1 file
        fcntl.flock(khoa, fcntl.LOCK_EX)
        cu = []
        if dc.KL.exists():
            cu = [x for x in csv.DictReader(open(dc.KL, encoding="utf-8-sig"))]
        da_co = {(x["doc_id"], x["vi_tri"]) for x in cu}
        cu += [x for x in tu_dong if (x["doc_id"], x["vi_tri"]) not in da_co]
        with open(dc.KL, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["doc_id", "vi_tri", "ket_luan", "can_cu"])
            w.writeheader()
            w.writerows(cu)
    # anh soat cho phan con lai
    ANH.mkdir(parents=True, exist_ok=True)
    for f in ANH.glob(f"{d}_*"):
        f.unlink()
    font = ImageFont.truetype(FONT, 20)
    O_W, O_H, COT = 700, 110, 3
    trang_anh_so, chi_muc = 0, []
    for s in range(0, len(con_lai), a.moi_anh):
        nhom = con_lai[s:s + a.moi_anh]
        trang_anh_so += 1
        hang = (len(nhom) + COT - 1) // COT
        luoi = Image.new("RGB", (O_W * COT, (O_H + 64) * hang), "white")
        dr = ImageDraw.Draw(luoi)
        for n, r in enumerate(nhom):
            x, y = (n % COT) * O_W, (n // COT) * (O_H + 64)
            stt = s + n + 1
            dr.rectangle([x, y, x + O_W - 1, y + 62], fill=(255, 236, 200))
            dr.text((x + 6, y + 2), f"#{stt} tr.{r['trang_pdf']} [{r['vi_tri']}]" + (f"  KL: {r['ket_luan']}" if a.xem_lai else ""),
                    fill="black", font=font)
            dr.text((x + 6, y + 31), f"TEXT: {r['ban_text'] or '∅'}  |  OCR: {r['ban_ocr'] or '∅'}"[:60], fill=(150, 0, 0), font=font)
            t = int(r["trang_pdf"])
            img = anh_trang(d, t)
            if r["_box"]:
                bx = r["_box"]
            else:                                         # khong co toa do rieng: lay quanh tu lien truoc
                m = toa_do(t)
                j1 = int(r["j"].split("-")[0])
                near = [m[j][0] for j in (j1 - 2, j1 - 1, j1, j1 + 1) if j in m]
                bx = near[0] if near else (0, 0, img.width, 120)
            if bx[3] - bx[1] > O_H - 20 or bx[2] - bx[0] > O_W - 20:   # vung nhieu dong: thu nho ca vung vao o
                c = img.crop((max(0, bx[0] - 20), max(0, bx[1] - 10), min(img.width, bx[2] + 20), min(img.height, bx[3] + 10)))
                tl = min(O_W / c.width, O_H / c.height)
                c = c.resize((max(1, int(c.width * tl)), max(1, int(c.height * tl))))
                nen = Image.new("L", (O_W, O_H), 255)
                nen.paste(c, (0, 0))
                luoi.paste(nen.convert("RGB"), (x, y + 64))
                dr.rectangle([x, y + 64, x + c.width, y + 64 + c.height], outline=(220, 0, 0), width=2)
                dr.line([x + O_W - 1, y, x + O_W - 1, y + O_H + 63], fill=(180, 180, 180), width=2)
                chi_muc.append({"stt": stt, "vi_tri": r["vi_tri"], "anh": f"{d}_{trang_anh_so:02d}.{DUOI}",
                                "trang_pdf": r["trang_pdf"], "loai": r["loai"], "ban_text": r["ban_text"],
                                "ban_ocr": r["ban_ocr"], "ocr_lai": r["_doc_lai"], "ket_luan": r["ket_luan"] if a.xem_lai else "", "can_cu": r["can_cu"] if a.xem_lai else ""})
                continue
            cx, cy = (bx[0] + bx[2]) // 2, (bx[1] + bx[3]) // 2
            hw, hh = O_W // 2, O_H // 2
            nen = Image.new("L", (O_W, O_H), 255)
            nen.paste(img.crop((max(0, cx - hw), max(0, cy - hh), min(img.width, cx + hw), min(img.height, cy + hh))),
                      (max(0, hw - cx), max(0, hh - cy)))
            luoi.paste(nen.convert("RGB"), (x, y + 64))
            ox, oy = x + hw - cx, y + 64 + hh - cy
            dr.rectangle([ox + bx[0] - 4, oy + bx[1] - 4, ox + bx[2] + 4, oy + bx[3] + 4], outline=(220, 0, 0), width=3)
            dr.line([x + O_W - 1, y, x + O_W - 1, y + O_H + 63], fill=(180, 180, 180), width=2)
            chi_muc.append({"stt": stt, "vi_tri": r["vi_tri"], "anh": f"{d}_{trang_anh_so:02d}.{DUOI}",
                            "trang_pdf": r["trang_pdf"], "loai": r["loai"], "ban_text": r["ban_text"],
                            "ban_ocr": r["ban_ocr"], "ocr_lai": r["_doc_lai"], "ket_luan": r["ket_luan"] if a.xem_lai else "", "can_cu": r["can_cu"] if a.xem_lai else ""})
        luoi.save(ANH / f"{d}_{trang_anh_so:02d}.{DUOI}", **({"quality": 80} if DUOI == "jpg" else {}))
    with open(ANH / f"{d}_chi_muc.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(chi_muc[0].keys()) if chi_muc else ["stt"])
        w.writeheader()
        w.writerows(chi_muc)
    print(f"{d}: {len(rows)} cho can_soat -> tu dong ocr_sai {len(tu_dong)}; con {len(con_lai)} cho, "
          f"{trang_anh_so} anh trong {ANH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
