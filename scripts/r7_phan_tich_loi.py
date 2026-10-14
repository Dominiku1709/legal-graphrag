# -*- coding: utf-8 -*-
"""
r7_phan_tich_loi.py - R7: phan loai loi trich xuat canh tu ket qua R5 (Huong_dan_viet_paper_KG_v3/07_R7).

Hai buoc:
  python scripts/r7_phan_tich_loi.py goi_y
      Doc data/danh_gia/labels_final.csv + recall_gold.csv (R5). Moi loi -> mot dong trong
      data/danh_gia/r7_phan_loai.csv, kem GOI Y loai loi (tu dong, theo rule_id va mau cau). Phuc dien cot
      loai_loi_chot (+ ghi_chu). Chay lai KHONG mat phan da dien.
  python scripts/r7_phan_tich_loi.py bang
      Can moi dong da co loai_loi_chot. Sinh bang loi (so luong, vi du co ma that, rule_id) va muc anh huong toi R6,
      ghi vao reports/R7_error_taxonomy.md giua hai moc <!-- R7_BANG_TU_DONG --> ... <!-- /R7_BANG_TU_DONG -->.
Loi = canh precision co nhan_cuoi SAI_DICH / KHONG_PHAI; dong unresolved TRONG_CORPUS (canh bi lo) / KHONG_PHAI;
dan chieu trong gold recall khong bat duoc.
"""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DG = ROOT / "data" / "danh_gia"
GRAPH = ROOT / "data" / "graph"
BAO_CAO = ROOT / "reports" / "R7_error_taxonomy.md"
MOC_DAU, MOC_CUOI = "<!-- R7_BANG_TU_DONG -->", "<!-- /R7_BANG_TU_DONG -->"

# Nhom loi theo de R7 (ma -> mo ta). Phuc co the dung them ma KHAC.
LOAI_LOI = {
    "PHAM_VI_SUA_DOI": "Phạm vi văn bản ở điều sửa đổi luật khác",
    "TUONG_DOI": "Phân giải tương đối (\"Điều này\", \"khoản này\")",
    "LIET_KE": "Dạng liệt kê (\"điểm a, b và c khoản 1\")",
    "SAI_CAP": "Sai cấp đích (Điều / Khoản / Điểm)",
    "NHAM_VAN_BAN": "Nhầm văn bản ở dẫn chiếu liên văn bản",
    "UY_QUYEN_NHAC_TEN": "UY_QUYEN: bắt nhầm khi cơ quan chỉ được nhắc tới",
    "UY_QUYEN_TEN_CO_QUAN": "UY_QUYEN: tên cơ quan sai / dính đuôi câu",
    "QDCT": "QUY_DINH_CHI_TIET: điều khoản đích sai hoặc chỉ được nhắc tới",
    "DINH_NGHIA_CAT": "DINH_NGHIA: tên khái niệm bị cắt / sai, hoặc chỉ dùng khái niệm",
    "BO_SOT": "Bỏ sót dẫn chiếu (mẫu câu bộ trích không bắt được)",
    "VAN_BAN_GOC": "Lỗi của văn bản gốc (bộ trích làm đúng theo chữ)",
    "KHAC": "Khác",
}
CO_QUAN_CHUAN = {"Chính phủ", "Thủ tướng Chính phủ", "Bộ trưởng Bộ Công an", "Bộ trưởng Bộ Quốc phòng"}


def ten(p):
    try:
        return p.relative_to(ROOT)
    except ValueError:
        return p


def load_csv(p):
    return list(csv.DictReader(open(p, encoding="utf-8-sig")))


def doc(x):
    return x.split(".")[0].replace("NGOAI:", "")


def cap(x):
    return "diem" if ".P" in x else "khoan" if ".K" in x else "dieu" if ".D" in x else "khac"


def goi_y(r):
    """Goi y loai loi (tu dong, chi de Phuc chot)."""
    loai, rule, cum, nguon, dich, dung = r["loai"], r["rule_id"], r["cum_goc"], r["nguon"], r["dich"], r["dich_dung"]
    if loai == "UY_QUYEN":
        return "UY_QUYEN_TEN_CO_QUAN" if dich.replace("CQ:", "") not in CO_QUAN_CHUAN else "UY_QUYEN_NHAC_TEN"
    if loai == "DINH_NGHIA":
        return "DINH_NGHIA_CAT"
    if nguon.startswith("L116_2025.D43") or rule.startswith("R_SCOPE_INHERIT"):
        return "PHAM_VI_SUA_DOI"
    if r["nguon_loi"] == "recall":
        return "BO_SOT"
    if dung and doc(dung) != doc(dich):
        return "NHAM_VAN_BAN"
    if dung and doc(dung) == doc(dich) and dung.split(".")[:2] == dich.split(".")[:2] and cap(dung) != cap(dich):
        return "SAI_CAP"
    if re.search(r"(,|\bvà\b).*(khoản|điểm)|(khoản|điểm)[^,]*,", cum) or rule == "R_REF_PHAM_VI_LAN":
        return "LIET_KE"
    if loai == "QUY_DINH_CHI_TIET":
        return "QDCT"
    if re.search(r"\bnày\b", cum) or rule in ("R_REF_DIEU_NAY", "R_DIEM_KHOAN_NAY", "R_REF_VB_NAY"):
        return "TUONG_DOI"
    if doc(nguon) != doc(dich):
        return "NHAM_VAN_BAN"
    return "KHAC"


def thu_loi():
    """Moi loi tu ket qua R5 -> dong co khoa (nguon_loi, sample_id/unit_id, dich)."""
    labels = load_csv(DG / "labels_final.csv")
    gold = load_csv(DG / "recall_gold.csv")
    refs = load_csv(GRAPH / "refs.csv")
    rule_cua = {(r["nguon"], r["dich"]): r["rule_id"] for r in refs}
    cum_cua = {(r["nguon"], r["dich"]): r["cum_goc"] for r in refs}
    rows = []
    for x in labels:
        if x["bang"] == "precision" and x["nhan_cuoi"] in ("SAI_DICH", "KHONG_PHAI"):
            rows.append({"nguon_loi": "precision", "khoa": x["sample_id"], "nhan": x["nhan_cuoi"], "loai": x["loai"],
                         "nguon": x["nguon"], "dich": x["dich"], "dich_dung": "", "rule_id": x["rule_id"],
                         "cum_goc": cum_cua.get((x["nguon"], x["dich"]), "")})
        elif x["bang"] == "unresolved" and x["nhan_cuoi"] in ("TRONG_CORPUS", "KHONG_PHAI"):
            rows.append({"nguon_loi": "unresolved", "khoa": x["sample_id"], "nhan": x["nhan_cuoi"], "loai": x["loai"],
                         "nguon": x["nguon"], "dich": x["dich"], "dich_dung": x.get("dich_dung", ""),
                         "rule_id": x["rule_id"], "cum_goc": ""})
    for g in gold:
        if not g["bat_duoc"]:
            # canh he thong cung nguon (neu co) de goi y sai cap / nham van ban
            gan = [d for (n, d) in rule_cua if n == g["unit_id"] and d.split(".")[:2] == g["dich"].split(".")[:2]]
            rows.append({"nguon_loi": "recall", "khoa": g["unit_id"], "nhan": "BO_SOT", "loai": "THAM_CHIEU",
                         "nguon": g["unit_id"], "dich": gan[0] if gan else "", "dich_dung": g["dich"],
                         "rule_id": rule_cua.get((g["unit_id"], gan[0]), "") if gan else "", "cum_goc": ""})
    for r in rows:
        r["goi_y"] = goi_y(r) if not (r["nguon_loi"] == "recall" and r["dich"]) else "SAI_CAP"
    return rows


COT = ["nguon_loi", "khoa", "nhan", "loai", "nguon", "dich", "dich_dung", "cum_goc", "rule_id", "goi_y",
       "loai_loi_chot", "ghi_chu"]


def buoc_goi_y():
    rows = thu_loi()
    path = DG / "r7_phan_loai.csv"
    cu = {}
    if path.exists():
        cu = {(r["nguon_loi"], r["khoa"], r["dich"], r["dich_dung"]): r for r in load_csv(path)}
    for r in rows:
        o = cu.get((r["nguon_loi"], r["khoa"], r["dich"], r["dich_dung"]), {})
        r["loai_loi_chot"], r["ghi_chu"] = o.get("loai_loi_chot", ""), o.get("ghi_chu", "")
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COT, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} loi -> {ten(path)} | goi y: {dict(Counter(r['goi_y'] for r in rows))}")
    print(f"Chua chot: {sum(1 for r in rows if not r['loai_loi_chot'])}. Ma hop le: {', '.join(LOAI_LOI)}")


def anh_huong_r6(rows):
    """Canh UY_QUYEN / QUY_DINH_CHI_TIET bi cham sai -> diem uy quyen R6 co the bi anh huong."""
    out = []
    for r in rows:
        if r["nguon_loi"] != "precision":
            continue
        if r["loai"] == "UY_QUYEN":
            out.append(f"- `{r['nguon']}` → `{r['dich']}` ({r['nhan']}): điểm uỷ quyền này "
                       f"{'không có thật' if r['nhan'] == 'KHONG_PHAI' else 'có thể giao cho cơ quan khác'} "
                       f"→ bảng uỷ quyền R6 phải bỏ hoặc sửa dòng `{r['nguon']}`.")
        elif r["loai"] == "QUY_DINH_CHI_TIET":
            out.append(f"- `{r['nguon']}` → `{r['dich']}` ({r['nhan']}): nếu `{r['dich']}` (hoặc cấp con) là điểm uỷ "
                       f"quyền, trạng thái tự động của nó ở R6 có thể bị đếm thừa.")
    return out


def buoc_bang():
    path = DG / "r7_phan_loai.csv"
    rows = load_csv(path)
    thieu = [r for r in rows if r["loai_loi_chot"].strip() not in LOAI_LOI]
    if thieu:
        print(f"CHUA CHOT {len(thieu)} dong (loai_loi_chot phai la mot trong: {', '.join(LOAI_LOI)}):")
        for r in thieu[:20]:
            print(f"  {r['nguon_loi']} {r['khoa']} {r['nguon']} -> {r['dich'] or r['dich_dung']}")
        sys.exit(1)
    L = [MOC_DAU, "", "*Phần này sinh tự động bằng `python scripts/r7_phan_tich_loi.py bang` từ "
         "`data/danh_gia/r7_phan_loai.csv` (Phúc chốt loại lỗi). Không sửa tay.*", "",
         f"Tổng số lỗi trong mẫu: **{len(rows)}** "
         f"(precision {sum(r['nguon_loi'] == 'precision' for r in rows)}, "
         f"unresolved {sum(r['nguon_loi'] == 'unresolved' for r in rows)}, "
         f"recall bỏ sót {sum(r['nguon_loi'] == 'recall' for r in rows)}).", "",
         "| Loại lỗi | Số lượng | Nguồn (precision / unresolved / recall) | rule_id | Ví dụ (mã thật) |", "|---|---|---|---|---|"]
    for ma, mo_ta in LOAI_LOI.items():
        g = [r for r in rows if r["loai_loi_chot"] == ma]
        if not g:
            continue
        nguon = "/".join(str(sum(r["nguon_loi"] == k for r in g)) for k in ("precision", "unresolved", "recall"))
        rule = ", ".join(f"`{k}` ({v})" for k, v in Counter(r["rule_id"] or "(không có cạnh)" for r in g).most_common())
        vd = "; ".join(f"`{r['nguon']}` → `{r['dich'] or '∅'}`" + (f" (đúng: `{r['dich_dung']}`)" if r["dich_dung"] else "")
                       for r in g[:2])
        L.append(f"| {mo_ta} | {len(g)} | {nguon} | {rule} | {vd} |")
    L += ["", "**Lỗi theo `rule_id`:** " + ", ".join(f"`{k}` {v}" for k, v in
                                                    Counter(r["rule_id"] or "(bỏ sót, không có cạnh)" for r in rows).most_common()), ""]
    ah = anh_huong_r6(rows)
    L += ["**Ảnh hưởng tới R6 (từ nhãn R5):**", ""] + (ah or ["- Không có cạnh UY_QUYEN / QUY_DINH_CHI_TIET nào bị chấm sai: "
                                                           "kết quả độ phủ uỷ quyền của R6 không đổi do lỗi trong mẫu."])
    L += ["", MOC_CUOI]
    khoi = "\n".join(L)
    s = BAO_CAO.read_text(encoding="utf-8")
    if MOC_DAU not in s or MOC_CUOI not in s:
        sys.exit(f"{BAO_CAO.name} thieu moc {MOC_DAU} ... {MOC_CUOI}")
    s = s[:s.index(MOC_DAU)] + khoi + s[s.index(MOC_CUOI) + len(MOC_CUOI):]
    BAO_CAO.write_text(s, encoding="utf-8", newline="\n")
    print(f"Da ghi bang loi vao {ten(BAO_CAO)}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    b = sys.argv[1] if len(sys.argv) > 1 else ""
    if b == "goi_y":
        buoc_goi_y()
    elif b == "bang":
        buoc_bang()
    else:
        sys.exit("Dung: python scripts/r7_phan_tich_loi.py goi_y | bang")
