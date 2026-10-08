# -*- coding: utf-8 -*-
"""
kiem_tra_truoc_tag.py - CONG KIEM TRA truoc khi gan tag corpus (corpus-v1.x). Chay truoc MOI lan gan tag;
gan_tag_corpus.sh chi gan tag khi script nay bao DAT.

Kiem theo danh sach kiem tra phat hanh cua tai lieu (huong dan buoc 1.2 muc 11, Chuong 7 muc 7.12) + Chuong 6:
  A. Tu dong
   1. File goc: moi van ban co toan van (lop chinh / tuy_chon) co file trong data/raw, ma bam khop (checksum.py --verify)
   2. documents.json: inventory_to_json.py khong [LOI], quan he hai chieu (kiem_tra_ban_giao muc 7)
   3. Kiem tra tu dong: corpus_stats.md "Số lỗi: 0" va kiem_tra_ban_giao.py DAT (thu bac, thu tu, so Dieu,
      cay = phang, nguyen van, dinh dang MOT units.jsonl + documents.json, metadata)
   4. Chuong 6: moi van ban PDF khong co lop chu da doi chieu, khong con cho 'can_soat'
  B. Nguoi phai lam (script chi kiem da dien du chua)
   5. review_sheet.csv: moi dong co nguoi_kiem_tra, ket_qua (dat|loi); ket_qua = loi thi loai_loi (nghiem_trong|nhe);
      >= 10 Dieu / van ban; 0 loi nghiem_trong; loi nhe < 2%; nguoi kiem tra khac nguoi tai van ban (neu bang kiem ke
      da ghi nguoi_tai)
   6. Hieu luc xac nhan tren 2 nguon (cot xac_nhan_hieu_luc_nguon_1, _2 cua bang kiem ke) cho van ban co toan van
   7. Chuong 6: nguoi kiem tra lai (thanh vien nhom) da ky bien ban; dong sua trong data/corrections co nguoi_soat la
      thanh vien nhom
   8. CHANGELOG.md co muc cho tag sap gan
  C. Khong kiem duoc bang may (in nhac): GVHD da xem corpus_stats.md va review_sheet.csv.
Chay: python src/kiem_tra_truoc_tag.py [corpus-v1.0]  -> data/corpus/kiem_tra_truoc_tag.md ; thoat 0 neu DAT
"""
import csv
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data" / "corpus"
OUT = CORPUS / "kiem_tra_truoc_tag.md"
NGUOI_NGOAI = re.compile(r"claude|chua_xac_nhan|^\s*$", re.I)     # khong phai thanh vien nhom


def chay(*cmd):
    r = subprocess.run([sys.executable, *cmd], cwd=ROOT, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def main(tag="corpus-v1.0"):
    docs = {d["doc_id"]: d for d in json.loads((CORPUS / "documents.json").read_text(encoding="utf-8"))}
    toan_van = {d: m for d, m in docs.items() if m.get("layer") != "lich_su"}
    kq = []                                                        # (nhom, ten, dat, chi_tiet)

    rc, out = chay("src/checksum.py", "--verify")
    n_ok = sum(1 for x in out.splitlines() if x.strip().startswith("OK"))
    kq.append(("A", "1. File gốc không bị sửa (checksum.py --verify)", rc == 0, f"{n_ok} file OK" if rc == 0 else out[-200:]))
    rc, out = chay("src/inventory_to_json.py", "--out", str(ROOT / "data" / "interim" / "_documents_kiem.json"))
    loi = [x for x in out.splitlines() if x.startswith("[LOI]")]
    kq.append(("A", "2. documents.json: không [LOI], quan hệ khai báo hai chiều", rc == 0 and not loi,
               "; ".join(loi[:3]) or "0 [LOI]"))
    stats = (CORPUS / "corpus_stats.md").read_text(encoding="utf-8") if (CORPUS / "corpus_stats.md").exists() else ""
    m = re.search(r"Số lỗi: (\d+)", stats)
    rc, out = chay("src/kiem_tra_ban_giao.py")
    kq.append(("A", "3. Kiểm tra tự động: validate 0 lỗi + kiem_tra_ban_giao.py ĐẠT", bool(m and m.group(1) == "0") and rc == 0,
               f"validate: {m.group(1) if m else '?'} lỗi; kiem_tra_ban_giao: {'ĐẠT' if rc == 0 else 'LỖI'}"))
    thieu = [d for d, x in toan_van.items() if x.get("has_text_layer") in ("khong", "mot_phan")
             and not (x.get("doi_chieu_pdf") and x["doi_chieu_pdf"]["trang_thai"] == "da_doi_chieu")]
    kq.append(("A", "4. Chương 6: mọi văn bản PDF quét đã đối chiếu, không còn chỗ chưa soát", not thieu,
               f"chưa xong: {thieu}" if thieu else f"{len(toan_van)} văn bản đã đối chiếu"))

    # 5. review sheet
    rs = list(csv.DictReader(open(CORPUS / "review_sheet.csv", encoding="utf-8-sig")))
    nguoi_tai = {}
    inv = ROOT / "docs" / "inventory_hoan_chinh.csv"
    if inv.exists():
        nguoi_tai = {r["doc_id"]: r.get("nguoi_tai", "").strip() for r in csv.DictReader(open(inv, encoding="utf-8-sig"))}
    chua = [r["id"] for r in rs if not r["nguoi_kiem_tra"].strip() or r["ket_qua"].strip() not in ("dat", "loi")]
    sai_loai = [r["id"] for r in rs if r["ket_qua"] == "loi" and r["loai_loi"].strip() not in ("nghiem_trong", "nhe")]
    nang = [r["id"] for r in rs if r["loai_loi"].strip() == "nghiem_trong"]
    nhe = sum(1 for r in rs if r["loai_loi"].strip() == "nhe")
    tu_kiem = [r["id"] for r in rs if nguoi_tai.get(r["doc_id"]) and
               r["nguoi_kiem_tra"].strip().lower() == nguoi_tai[r["doc_id"]].lower()]
    so_dieu = Counter(json.loads(x)["doc_id"] for x in open(CORPUS / "units.jsonl", encoding="utf-8")
                      if '"level": "dieu"' in x)
    dem = Counter(r["doc_id"] for r in rs)
    it = [d for d in so_dieu if dem.get(d, 0) < min(10, so_dieu[d])]          # >= 10 Dieu / van ban (hoac ca van ban)
    ty_le_nhe = nhe / max(len(rs), 1)
    dat5 = not chua and not sai_loai and not nang and ty_le_nhe < 0.02 and not tu_kiem and not it
    kq.append(("B", "5. Kiểm tra thủ công chéo (review_sheet.csv): đủ, 0 lỗi nghiêm trọng, lỗi nhẹ < 2%, không tự kiểm",
               dat5, f"{len(rs) - len(chua)}/{len(rs)} dòng đã điền; nghiêm trọng {len(nang)}; nhẹ {nhe} "
                     f"({ty_le_nhe:.1%}); tự kiểm văn bản mình tải: {len(tu_kiem)}"
                     + (f"; văn bản < 10 Điều được kiểm: {it}" if it else "")
                     + (f"; ket_qua=loi thiếu loai_loi: {sai_loai[:3]}" if sai_loai else "")))
    # 6. hieu luc 2 nguon
    if inv.exists():
        rows = {r["doc_id"]: r for r in csv.DictReader(open(inv, encoding="utf-8-sig"))}
        thieu2 = [d for d in toan_van if not (rows.get(d, {}).get("xac_nhan_hieu_luc_nguon_1", "").strip()
                                             and rows.get(d, {}).get("xac_nhan_hieu_luc_nguon_2", "").strip())]
    else:
        thieu2 = list(toan_van)
    kq.append(("B", "6. Hiệu lực xác nhận trên 2 nguồn (bảng kiểm kê)", not thieu2,
               f"thiếu nguồn 2: {len(thieu2)} văn bản" if thieu2 else "đủ"))
    # 7. Chuong 6 ky + corrections
    chua_ky = []
    for d in toan_van:
        bb = ROOT / "docs" / "ch06" / f"doi_chieu_{d}.md"
        if bb.exists():
            dong = next((x for x in bb.read_text(encoding="utf-8").splitlines() if "Người kiểm tra lại (nhóm)" in x), "")
            if "……" in dong or not re.search(r":\s*\S", dong.split("Ngày")[0]):
                chua_ky.append(d)
    sua_chua_xn = []
    for f in sorted((ROOT / "data" / "corrections").glob("*.csv")):
        for r in csv.DictReader(open(f, encoding="utf-8-sig")):
            if NGUOI_NGOAI.search(r.get("nguoi_soat", "")):
                sua_chua_xn.append(f"{f.stem}: {r['thay_bang'][:30]}")
    kq.append(("B", "7. Chương 6: thành viên nhóm ký biên bản và xác nhận các dòng sửa", not chua_ky and not sua_chua_xn,
               f"biên bản chưa ký: {len(chua_ky)}; dòng sửa chưa có người nhóm xác nhận: {len(sua_chua_xn)}"))
    cl = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8") if (ROOT / "CHANGELOG.md").exists() else ""
    co_muc = bool(re.search(rf"^## {re.escape(tag)}(\s|$)", cl, re.M))     # dung tag, khong tinh '-rc'
    kq.append(("B", f"8. CHANGELOG.md có mục cho tag `{tag}`", co_muc, "có" if co_muc else "chưa có mục"))

    dat = all(x[2] for x in kq)
    md = [f"# Kiểm tra trước khi gắn tag `{tag}`", "",
          "Chạy: `python src/kiem_tra_truoc_tag.py " + tag + "` (gan_tag_corpus.sh gọi script này). "
          "Danh sách theo mục kiểm tra phát hành của tài liệu (hướng dẫn bước 1.2 mục 11, Chương 7 mục 7.12) và Chương 6.", "",
          f"**Kết luận: {'ĐỦ ĐIỀU KIỆN GẮN TAG' if dat else 'CHƯA ĐỦ ĐIỀU KIỆN GẮN TAG'}**", "",
          "| Nhóm | Hạng mục | Kết quả | Chi tiết |", "|---|---|---|---|"]
    md += [f"| {'Tự động' if g == 'A' else 'Người làm'} | {t} | {'☑ ĐẠT' if ok else '☐ CHƯA'} | {c} |" for g, t, ok, c in kq]
    md += ["", "Không kiểm được bằng máy: GVHD đã xem `corpus_stats.md` và `review_sheet.csv` (ghi vào CHANGELOG khi có).", ""]
    OUT.write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    (ROOT / "data" / "interim" / "_documents_kiem.json").unlink(missing_ok=True)
    for g, t, ok, c in kq:
        print(f"[{'DAT ' if ok else 'CHUA'}] {t} - {c}")
    print(f"\n=> {'DU DIEU KIEN gan tag ' + tag if dat else 'CHUA du dieu kien gan tag ' + tag} ({OUT.relative_to(ROOT)})")
    return dat


if __name__ == "__main__":
    sys.exit(0 if main(*(sys.argv[1:2] or ["corpus-v1.0"])) else 1)
