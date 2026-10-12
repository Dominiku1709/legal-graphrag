# -*- coding: utf-8 -*-
"""ghi_sources.py - Sinh data/raw/SOURCES.md tu docs/inventory_hoan_chinh.csv + docs/nguon_file_raw.json
(Chuong 5 muc 5.8), roi chay lai checksum. Chay: python src/ghi_sources.py && python src/checksum.py"""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"


def main():
    inv = list(csv.DictReader(open(ROOT / "docs" / "inventory_hoan_chinh.csv", encoding="utf-8-sig")))
    src = json.loads((ROOT / "docs" / "nguon_file_raw.json").read_text(encoding="utf-8"))
    out = ["# SOURCES – nguồn của từng file trong data/raw/", "",
           "Quy ước Chương 5: `<doc_id>__text_<nguon>.docx` là **BẢN LÀM VIỆC** (bản text từ nguồn tra cứu), "
           "`<doc_id>.pdf` là **BẢN THAM CHIẾU** (bản quét văn bản gốc) dùng để đối chiếu ở Chương 6 (`docs/ch06/`). "
           "PDF nặng nên không nằm trong gói zip: chạy `python src/nap_pdf.py <thư mục PDF>` để đưa vào và kiểm mã băm.", ""]
    pdfs = json.loads((ROOT / "docs" / "nguon_pdf.json").read_text(encoding="utf-8"))
    for r in inv:
        d, f = r["doc_id"], RAW / f"{r['doc_id']}__text_tvpl.docx"
        out += [f"## {f.name}", f"- Văn bản: {r['ten_day_du']}",
                "- Vai trò: BẢN LÀM VIỆC (bản text từ thuvienphapluat.vn, định dạng .docx)",
                f"- Lấy từ: bộ file .docx nhóm gửi ngày {src[d]['dot_gui']}, `{src[d]['file_nhom_gui']}` "
                "(bản nhóm lưu trên Drive, link ở cột ghi_chu của bảng kiểm kê)",
                f"- So với file dùng ở bản rc3 (`{src[d]['file_goc_trong_kho_cu']}`, "
                f"SHA-256 `{src[d]['sha256_rc3'][:16]}…`): {src[d]['so_voi_rc3']}",
                f"- URL bản text: {r['nguon_ban_text_url'] or '(nhóm chưa điền)'}",
                f"- SHA-256 bản text: `{hashlib.sha256(f.read_bytes()).hexdigest()}`",
                f"- Bản tham chiếu: `{d}.pdf` – {pdfs[d]['mo_ta']}. File nhóm gửi: `{pdfs[d]['file_nhom_gui']}`, "
                f"SHA-256 `{pdfs[d]['sha256']}`",
                f"- URL PDF ký số trên Cổng TTĐT Chính phủ (theo bảng kiểm kê, chưa tải được): {r['nguon_chinh_thuc_url'] or '(chưa có)'}",
                f"- Người tải / ngày: {r['nguoi_tai'] or '(nhóm điền)'} / {r['ngay_tai'] or '(nhóm điền)'}",
                f"- Đối chiếu với bản tham chiếu: ĐÃ (Chương 6) – biên bản `docs/ch06/doi_chieu_{d}.md`", ""]
    (RAW / "SOURCES.md").write_text("\n".join(out), encoding="utf-8")
    print(f"Da ghi SOURCES.md cho {len(inv)} file")


if __name__ == "__main__":
    main()
