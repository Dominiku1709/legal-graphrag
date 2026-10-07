# -*- coding: utf-8 -*-
"""
bien_ban_doi_chieu.py - Sinh bien ban doi chieu Chuong 6 (muc 6.7.4) cho tung van ban va bang tong hop.
  docs/ch06/doi_chieu_<doc_id>.md   hai file da so (ten, ma bam), cau hinh OCR, CER/WER, so cho lech theo ket luan,
                                    so dong sua, nguoi soat, nguoi kiem tra lai
  docs/ch06/TONG_HOP.md             bang 12 van ban
Chay sau doi_chieu_pdf.py: python src/bien_ban_doi_chieu.py
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_pdf  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CH06 = ROOT / "docs" / "ch06"
RAW = ROOT / "data" / "raw"
CORR = ROOT / "data" / "corrections"
NGUON = json.loads((ROOT / "docs" / "nguon_pdf.json").read_text(encoding="utf-8"))

CAU_HINH = [
    "**Lần 1** (`data/interim/ocr/`): `ocr_pdf.py --dpi 300 --psm 4`, Tesseract 5, mô hình `vie` tessdata_fast (gói hệ thống).",
    "**Lần 2** (`data/interim/ocr2/`): `ocr_pdf.py --dpi 300 --psm 4 --denoise --tessdata <tessdata_best_int>`.",
    "**Đọc lại từng vùng chữ** (`soat_anh.py`): cắt đúng vùng chữ lệch, phóng to ×2/×3 (có/không nhị phân hoá), "
    "`--psm 7`, 3 động cơ: legacy `--oem 0`, LSTM best_int, LSTM fast.",
    "Mọi trang được dựng ở 300 dpi. Độ phân giải ảnh quét gốc của từng văn bản ghi ở bảng dưới/biên bản: "
    "bản quét 110–130 dpi (ND329, ND330, TT47) chữ nhỏ dễ mất dấu nên OCR lệch nhiều hơn, vì vậy mọi chỗ lệch đều được "
    "đọc lại hoặc soát ảnh, không kết luận chỉ dựa trên một lần OCR.",
]


def dpi_quet(pdf):
    """Do phan giai (dpi) trung vi cua anh quet lon nhat moi trang."""
    import statistics
    import pymupdf
    doc = pymupdf.open(str(pdf))
    ds = []
    for pg in doc:
        ims = pg.get_images(full=True)
        if ims:
            ds.append(max(i[2] for i in ims) / (pg.rect.width / 72))
    return round(statistics.median(ds)) if ds else 0
GIAI_THICH = {
    "ocr_sai": "OCR đọc sai; chữ in trên PDF giống bản text → không làm gì",
    "trinh_bay": "Không phải nội dung (số trang, dấu lề, nhiễu) hoặc chỉ khác chữ hoa/thường → không sửa",
    "text_sai": "Bản text khác chữ in trên PDF → ghi `data/corrections/<doc_id>.csv`",
    "khong_ro": "Ảnh không đọc rõ → báo GVHD",
    "can_soat": "Chưa kết luận",
}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def nguon_kl(can_cu):
    if can_cu.startswith("Soát ảnh"):
        return "soát ảnh"
    if can_cu.startswith("OCR lại vùng chữ"):
        return "đọc lại vùng chữ"
    if can_cu.startswith("Lần OCR khác"):
        return "OCR lần 2"
    if can_cu.startswith("Chỉ khác chữ hoa"):
        return "tự động (hoa/thường)"
    return "tự động (số trang, ký hiệu lề)"


def main():
    tong = {r["doc_id"]: r for r in json.loads((CH06 / "tong_hop.json").read_text(encoding="utf-8"))}
    dong_tong = []
    for d, t in tong.items():
        rows = list(csv.DictReader(open(CH06 / f"{d}_lech.csv", encoding="utf-8-sig")))
        pdf, docx = RAW / f"{d}.pdf", RAW / f"{d}__text_tvpl.docx"
        verdict, n_trang, *_ = check_pdf.inspect(str(pdf))
        dpi = dpi_quet(pdf)
        corr = list(csv.DictReader(open(CORR / f"{d}.csv", encoding="utf-8-sig"))) if (CORR / f"{d}.csv").exists() else []
        dem = {k: sum(r["ket_luan"] == k for r in rows) for k in GIAI_THICH}
        cach = {}
        for r in rows:
            k = (r["ket_luan"], nguon_kl(r["can_cu"]))
            cach[k] = cach.get(k, 0) + 1
        ts = [r for r in rows if r["ket_luan"] == "text_sai"]
        md = [f"# Biên bản đối chiếu – {d}", "",
              "## 1. Hai file đã so", "",
              "| Vai trò | File | SHA-256 | Ghi chú |", "|---|---|---|---|",
              f"| Bản làm việc (bản text) | `data/raw/{docx.name}` | `{sha(docx)[:16]}…` | .docx thuvienphapluat.vn, bộ file nhóm gửi 30/09/2026 |",
              f"| Bản tham chiếu (bản gốc) | `data/raw/{pdf.name}` | `{sha(pdf)[:16]}…` | {NGUON[d]['mo_ta']}; {n_trang} trang; ảnh quét ~{dpi} dpi; lớp chữ: `{verdict}` |",
              "", "## 2. Cấu hình OCR", ""] + [f"- {x}" for x in CAU_HINH] + [
              "", "## 3. Kết quả so (phần thân văn bản: từ Chương/Điều đầu đến trước \"Nơi nhận\")", "",
              f"- So {t['so_tu_text']:,} từ của bản text với {t['so_tu_ocr']:,} từ OCR lần 1.".replace(",", "."),
              f"- **CER = {t['cer']:.4f}**, **WER = {t['wer']:.4f}** (OCR lần 1 so với bản text, đã qua `normalize_text`).",
              f"- Số chỗ lệch: **{t['so_lech']}**.", "",
              "| Kết luận | Số chỗ | Ý nghĩa |", "|---|---|---|"] + [
              f"| `{k}` | {dem[k]} | {v} |" for k, v in GIAI_THICH.items() if dem[k] or k in ("text_sai", "can_soat")] + [
              "", "Kết luận được đưa ra bằng cách nào:", "",
              "| Kết luận | Cách | Số chỗ |", "|---|---|---|"] + [
              f"| `{k[0]}` | {k[1]} | {v} |" for k, v in sorted(cach.items())] + [
              "", "## 4. Chỗ bản text sai so với bản gốc", ""]
        if ts:
            md += ["| Vị trí | Trang PDF | Bản text | OCR đọc được | Kết luận soát ảnh |", "|---|---|---|---|---|"]
            md += [f"| {r['vi_tri']} | {r['trang_pdf']} | {r['ban_text']} | {r['ban_ocr']} | {r['can_cu']} |" for r in ts]
        else:
            md += ["Không có."]
        gl = [r for r in rows if "LỖI ĐÁNH MÁY CỦA BẢN GỐC" in r["can_cu"]]
        if gl:
            md += ["", "### Lỗi đánh máy của chính bản gốc (báo GVHD, không sửa corpus)", ""]
            md += [f"- Trang {r['trang_pdf']}: {r['can_cu']}" for r in gl]
        md += ["", f"## 5. Dòng sửa trong `data/corrections/{d}.csv`: {len(corr)}", ""]
        md += [f"- `{c['tim']}` → `{c['thay_bang']}` – {c['ly_do']} ({c['nguoi_soat']}, {c['ngay']})" for c in corr] or ["Không có."]
        md += ["", "## 6. Người soát", "",
               "- Người soát: Claude (so tự động, đọc lại vùng chữ, soát ảnh từng chỗ còn lại). Căn cứ từng chỗ ở cột `can_cu` "
               f"của `docs/ch06/{d}_lech.csv`; ảnh soát dựng lại bằng `python src/soat_anh.py {d} --xem-lai`.",
               "- Người kiểm tra lại (nhóm): ………………  Ngày: ………………", ""]
        (CH06 / f"doi_chieu_{d}.md").write_text("\n".join(md), encoding="utf-8")
        dong_tong.append((d, n_trang, verdict, t, dem, len(corr), dpi))
    md = ["# Chương 6 – Tổng hợp đối chiếu bản text với bản gốc (PDF)", "",
          "| Văn bản | Trang PDF | Ảnh quét (dpi) | Lớp chữ | CER | WER | Chỗ lệch | ocr_sai | trinh_bay | text_sai | khong_ro | Chưa KL | Dòng sửa |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for d, n, v, t, dem, nc, dpi in dong_tong:
        md.append(f"| [{d}](doi_chieu_{d}.md) | {n} | {dpi} | {v} | {t['cer']:.4f} | {t['wer']:.4f} | {t['so_lech']} | {dem['ocr_sai']} | "
                  f"{dem['trinh_bay']} | {dem['text_sai']} | {dem['khong_ro']} | {dem['can_soat']} | {nc} |")
    s = lambda k: sum(x[4][k] for x in dong_tong)  # noqa: E731
    md.append(f"| **Tổng** | {sum(x[1] for x in dong_tong)} | | | | | {sum(x[3]['so_lech'] for x in dong_tong)} | {s('ocr_sai')} | "
              f"{s('trinh_bay')} | {s('text_sai')} | {s('khong_ro')} | {s('can_soat')} | {sum(x[5] for x in dong_tong)} |")
    gl = []
    for d in tong:
        gl += [(d, r) for r in csv.DictReader(open(CH06 / f"{d}_lech.csv", encoding="utf-8-sig"))
               if "LỖI ĐÁNH MÁY CỦA BẢN GỐC" in r["can_cu"]]
    ts = []
    for d in tong:
        ts += [(d, r) for r in csv.DictReader(open(CH06 / f"{d}_lech.csv", encoding="utf-8-sig")) if r["ket_luan"] == "text_sai"]
    md += ["", "## Bản text sai so với bản gốc (đã sửa qua `data/corrections/`)", ""]
    md += [f"- **{d}**, trang PDF {r['trang_pdf']}: bản text `{r['ban_text']}` – {r['can_cu'].split(': ', 1)[-1]}" for d, r in ts]
    if gl:
        md += ["", "## Lỗi đánh máy của chính bản gốc (báo GVHD, corpus giữ theo bản text)", ""]
        md += [f"- **{d}**, trang PDF {r['trang_pdf']}: {r['can_cu'].split(': ', 1)[-1]}" for d, r in gl]
    md += ["", "Cấu hình OCR:", ""] + [f"- {x}" for x in CAU_HINH] + [
        "", "Quy tắc kết luận (theo Chương 6):", "",
        "- `ocr_sai` khi **ít nhất một** lần OCR khác (toàn trang lần 2, hoặc đọc lại riêng vùng chữ) đọc ra **đúng nguyên văn** "
        "bản text ở chỗ đó: chữ in rõ đúng như bản text. Nếu bản text sai thì khó có lần OCR nào tình cờ đọc ra đúng chuỗi sai đó.",
        "- Mọi chỗ còn lại được **soát bằng mắt** trên ảnh cắt từ PDF (`soat_anh.py`), ghi kết luận vào `ket_luan_soat.csv`.",
        "- Chỉ khác chữ hoa/thường: `trinh_bay`, không sửa (không đổi nội dung). Số trang, ký hiệu lề: `trinh_bay`.", ""]
    (CH06 / "TONG_HOP.md").write_text("\n".join(md), encoding="utf-8")
    print(f"Da ghi {len(dong_tong)} bien ban + TONG_HOP.md")


if __name__ == "__main__":
    main()
