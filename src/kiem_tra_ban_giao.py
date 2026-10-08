# -*- coding: utf-8 -*-
"""
kiem_tra_ban_giao.py - KIEM TRA DOC LAP truoc khi ban giao corpus.

Doc lap voi parse_legal.py: tu doc file .docx goc bang zipfile + XML (KHONG dung python-docx, KHONG dung ham
trich xuat cua parser), tu duyet ban cay data/xem_cay/corpus_cay.json, roi kiem 7 dieu:
  1. Thu bac   : moi cap con thap hon cap cha (Phan > Chuong > Muc > Tieu muc > Dieu > Khoan > Diem),
                 moi nut chi co con thuoc MOT cap.
  2. Thu tu    : so thu tu lien tuc, khong nhay, khong lap: Chuong I, II, III...; Muc 1, 2... trong tung Chuong;
                 Dieu 1..N lien tuc tren ca van ban; Khoan (0), 1, 2...; Diem a, b, c, d, đ, e, g...
  3. So Dieu   : bang expected_articles trong bang kiem ke.
  4. Cay = phang: cay va units.jsonl co cung ma, cung thu tu, cung cap, so, ten, noi dung, cha.
  5. Nguyen van: ten va noi dung CUA MOI don vi co nguyen van trong file goc (sau chuan hoa text_norm va
                 cac dong sua trong data/corrections/).
  + Ma bam file goc khop documents.json.
  6. Dinh dang : corpus chinh thuc la MOT file units.jsonl + MOT file documents.json (theo GVHD); data/corpus khong co
                 file don vi tach theo tung van ban; moi van ban co toan van deu co don vi trong units.jsonl.
  7. Metadata  : quan he thay the / huong dan khai bao HAI CHIEU, khong tro toi van ban ngoai documents.json;
                 van ban lop lich_su co trang_thai het_hieu_luc va ngay het hieu luc.
Chay truoc MOI lan gan tag corpus (src/kiem_tra_truoc_tag.py goi script nay).
Chay: python src/kiem_tra_ban_giao.py  -> in bang + ghi data/corpus/kiem_tra_ban_giao.md; loi thi thoat ma 1.
"""
import csv
import hashlib
import json
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from text_norm import normalize_text  # noqa: E402  (ham chuan hoa duy nhat cua du an)

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data" / "corpus"
RAW = ROOT / "data" / "raw"
CORR = ROOT / "data" / "corrections"
OUT = CORPUS / "kiem_tra_ban_giao.md"
TREE = ROOT / "data" / "xem_cay" / "corpus_cay.json"


def kiem_dinh_dang(docs, units):
    """(6) MOT units.jsonl + documents.json; khong co ban tach theo van ban trong data/corpus."""
    loi = []
    thua = sorted(p.name for p in CORPUS.iterdir()
                  if p.is_dir() or (p.suffix in (".jsonl", ".json") and p.name not in ("units.jsonl", "documents.json")))
    if thua:
        loi.append(f"data/corpus có file/thư mục ngoài định dạng chuẩn (chỉ units.jsonl + documents.json): {thua}")
    co_don_vi = {u["doc_id"] for u in units}
    for d, m in docs.items():
        if m.get("layer") != "lich_su" and d not in co_don_vi:
            loi.append(f"{d}: văn bản lớp {m.get('layer')} nhưng không có đơn vị nào trong units.jsonl")
        if m.get("layer") == "lich_su" and d in co_don_vi and m.get("status") != "het_hieu_luc":
            loi.append(f"{d}: lớp lịch sử có đơn vị nhưng status khác het_hieu_luc")
    la = sorted(co_don_vi - set(docs))
    if la:
        loi.append(f"units.jsonl có đơn vị của văn bản không có trong documents.json: {la}")
    return loi


def kiem_metadata(docs):
    """(7) quan he hai chieu, khong tro ra ngoai; lop lich su het hieu luc."""
    loi = []
    for d, m in docs.items():
        for a, b in (("replaces", "replaced_by"), ("replaced_by", "replaces"), ("guides", "guided_by"),
                     ("guided_by", "guides")):
            for t in m.get(a) or []:
                if t not in docs:
                    loi.append(f"{d}.{a} → {t}: không có trong documents.json (quan hệ một chiều)")
                elif d not in (docs[t].get(b) or []):
                    loi.append(f"{d}.{a} có {t} nhưng {t}.{b} thiếu {d}")
        if m.get("layer") == "lich_su" and (m.get("status") != "het_hieu_luc" or not m.get("effective_to")):
            loi.append(f"{d}: lớp lịch sử phải có status = het_hieu_luc và effective_to")
    return loi

LEVELS = ("phan", "chuong", "muc", "tieu_muc", "dieu", "khoan", "diem")
TEN = {"phan": "Phần", "chuong": "Chương", "muc": "Mục", "tieu_muc": "Tiểu mục", "dieu": "Điều",
       "khoan": "Khoản", "diem": "Điểm"}
CHU_CAI = list("abcd") + ["đ"] + list("eghiklmnopqrstuvxy")
LA_MA = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


# ---------------------------------------------------------------- 1-2. thu bac va thu tu
def gia_tri(level, so):
    """So thu tu dang so nguyen de so sanh: Chuong 'IV' -> 4, Diem 'đ' -> 5, Dieu '12' -> 12."""
    if level == "diem":
        return CHU_CAI.index(so) + 1 if so in CHU_CAI else None
    if level == "chuong" and so and set(so) <= set(LA_MA):
        v = [LA_MA[c] for c in so]
        return sum(-a if a < b else a for a, b in zip(v, v[1:] + [0]))
    return int(so) if str(so).isdigit() else None


def kiem_cay(doc):
    """Tra ve danh sach loi thu bac / thu tu cua MOT van ban dang cay."""
    loi = []
    dieu_truoc = [0]                              # Dieu danh so lien tuc tren ca van ban

    def cap_con(n):
        return [lv for lv in LEVELS if isinstance(n.get(lv), list)]

    def walk(n, level, nid):
        caps = cap_con(n)
        if len(caps) > 1:
            loi.append(f"{nid}: có con thuộc nhiều cấp {caps} (sai thứ bậc)")
        for lv in caps:
            if level is not None and LEVELS.index(lv) <= LEVELS.index(level):
                loi.append(f"{nid}: {TEN[lv]} nằm trong {TEN[level]} (sai thứ bậc)")
            ks = n[lv]
            so = [gia_tri(lv, k.get("so")) for k in ks]
            if None in so:
                loi.append(f"{nid}: số {TEN[lv]} không đọc được {[k.get('so') for k in ks]}")
            elif lv == "dieu":
                for k, s in zip(ks, so):
                    if s != dieu_truoc[0] + 1:
                        loi.append(f"{k['id']}: Điều {k['so']} đứng sau Điều {dieu_truoc[0]} (nhảy số / sai thứ tự)")
                    dieu_truoc[0] = s
            else:
                dau = 0 if (lv == "khoan" and so[0] == 0) else 1
                if so != list(range(dau, dau + len(so))):
                    loi.append(f"{nid}: {TEN[lv]} không liên tục {[k['so'] for k in ks]}")
            for k in ks:
                walk(k, lv, k["id"])
    walk(doc, None, doc["doc_id"])
    return loi


def dem_cap(doc):
    dem = {lv: 0 for lv in LEVELS}

    def walk(n):
        for lv in LEVELS:
            for k in n.get(lv, []) if isinstance(n.get(lv), list) else []:
                dem[lv] += 1
                walk(k)
    walk(doc)
    return dem


def phang_tu_cay(doc):
    """Duyet cay theo thu tu tai lieu -> [(id, level, so, ten, noi_dung, cha)]."""
    out = []

    def walk(n, cha):
        for lv in LEVELS:
            if isinstance(n.get(lv), list):
                for k in n[lv]:
                    out.append((k["id"], lv, k["so"], k.get("ten", ""), k.get("noi_dung", ""), cha))
                    walk(k, k["id"])
    walk(doc, None)
    return out


# ---------------------------------------------------------------- 5. nguyen van trong file goc
def _chu(el):
    parts = []
    for x in el.iter():
        if x.tag == W + "t" and x.text:
            parts.append(x.text)
        elif x.tag in (W + "tab", W + "br", W + "cr"):
            parts.append(" ")
    return "".join(parts)


def doc_docx(f):
    """Doc .docx bang zipfile + XML: doan van va hang bang THEO DUNG THU TU trong tai lieu.
    Tra ve chuoi da chuan hoa, cac doan noi bang 1 dau cach (mot don vi co the gom nhieu doan)."""
    with zipfile.ZipFile(f) as z:
        body = ET.fromstring(z.read("word/document.xml")).find(W + "body")
    doan = []

    def duyet(el):
        for c in el:
            if c.tag == W + "p":
                doan.append(_chu(c))
            elif c.tag == W + "tbl":
                for tr in c.iter(W + "tr"):
                    doan.append(" | ".join(_chu(tc) for tc in tr.findall(W + "tc")))
            elif c.tag == W + "sdt":
                duyet(c.find(W + "sdtContent") if c.find(W + "sdtContent") is not None else c)
    duyet(body)
    doan = [normalize_text(d) for d in doan]
    return " ".join(d for d in doan if d)


def ap_dung_sua(goc, doc_id):
    p = CORR / f"{doc_id}.csv"
    n = 0
    if p.exists():
        for r in csv.DictReader(open(p, encoding="utf-8-sig")):
            tim, thay = normalize_text(r["tim"]), normalize_text(r["thay_bang"])
            if goc.count(tim) == 1:
                goc, n = goc.replace(tim, thay), n + 1
    return goc, n


def co_nguyen_van(s, goc):
    s = normalize_text(s)
    return not s or s in goc


# ---------------------------------------------------------------- chay
def main():
    tree = json.loads(TREE.read_text(encoding="utf-8"))
    docs = {d["doc_id"]: d for d in json.loads((CORPUS / "documents.json").read_text(encoding="utf-8"))}
    units = [json.loads(line) for line in open(CORPUS / "units.jsonl", encoding="utf-8")]
    hang, chi_tiet, tong_loi = [], [], 0
    for doc in tree:
        d = doc["doc_id"]
        meta = docs[d]
        loi = kiem_cay(doc)                                                    # 1-2
        dem = dem_cap(doc)
        mong = meta.get("expected_articles")
        if mong not in (None, "") and int(mong) != dem["dieu"]:                # 3
            loi.append(f"{d}: có {dem['dieu']} Điều, bảng kiểm kê ghi {mong}")
        cay = phang_tu_cay(doc)                                                # 4
        phang = [(u["id"], u["level"], u["number"], u["heading"], u["text"], u["parent_id"])
                 for u in sorted((u for u in units if u["doc_id"] == d), key=lambda u: u["order"])]
        lech = sum(1 for a, b in zip(cay, phang) if a != b) + abs(len(cay) - len(phang))
        if lech:
            loi.append(f"{d}: cây và units.jsonl lệch {lech} đơn vị")
        f = RAW / f"{d}__text_tvpl.docx"                                       # 5
        bam_ok = hashlib.sha256(f.read_bytes()).hexdigest() == meta.get("sha256")
        if not bam_ok:
            loi.append(f"{d}: mã băm file gốc khác documents.json")
        goc, n_sua = ap_dung_sua(doc_docx(f), d)
        truong = [(uid, x) for uid, _, _, ten, nd, _ in cay for x in (ten, nd) if x]
        thieu = [uid for uid, x in truong if not co_nguyen_van(x, goc)]
        loi += [f"{uid}: nội dung không tìm thấy nguyên văn trong file gốc" for uid in thieu]
        tong_loi += len(loi)
        chi_tiet += loi
        hang.append([d, dem["phan"], dem["chuong"], dem["muc"], dem["tieu_muc"], dem["dieu"], mong or "-",
                     dem["khoan"], dem["diem"], len(cay), f"{len(truong) - len(thieu)}/{len(truong)}",
                     n_sua, "OK" if bam_ok else "LỆCH", "ĐẠT" if not loi else f"{len(loi)} LỖI"])
    loi_67 = kiem_dinh_dang(docs, units) + kiem_metadata(docs)                # 6-7
    tong_loi += len(loi_67)
    chi_tiet += loi_67
    tong = [sum(h[i] for h in hang) for i in (1, 2, 3, 4, 5)]
    tong_dv = sum(h[9] for h in hang)
    tim_thay = [sum(int(h[10].split("/")[k]) for h in hang) for k in (0, 1)]

    head = ["Văn bản", "Phần", "Chương", "Mục", "Tiểu mục", "Điều", "Điều (kiểm kê)", "Khoản", "Điểm",
            "Tổng đơn vị", "Nguyên văn", "Dòng sửa", "Mã băm", "Kết quả"]
    md = ["# Kiểm tra bàn giao corpus (độc lập với parse_legal.py)", "",
          "Chạy: `python src/kiem_tra_ban_giao.py`. Đọc file .docx gốc bằng zipfile + XML (không dùng bộ trích xuất "
          "của parser), tự duyệt bản xem dạng cây `data/xem_cay/corpus_cay.json`.", "",
          "- **Thứ bậc**: Phần > Chương > Mục > Tiểu mục > Điều > Khoản > Điểm; cấp con luôn thấp hơn cấp cha.",
          "- **Thứ tự**: số liên tục, không nhảy, không lặp (Điều 1..N trên cả văn bản; Điểm a, b, c, d, đ, e…).",
          "- **Số Điều** bằng `expected_articles` trong bảng kiểm kê.",
          "- **Cây = phẳng**: bản xem `corpus_cay.json` và `units.jsonl` cùng mã, thứ tự, cấp, số, tên, nội dung, cha.",
          "- **Nguyên văn**: tên và nội dung của mọi đơn vị có nguyên văn trong file gốc "
          "(sau chuẩn hoá `text_norm` và các dòng sửa trong `data/corrections/`).",
          "- **Định dạng** (theo GVHD): corpus chính thức là **một** `units.jsonl` + **một** `documents.json`; "
          "`data/corpus` không có file tách theo từng văn bản; văn bản nào có toàn văn thì có đơn vị trong `units.jsonl`.",
          "- **Metadata**: quan hệ thay thế/hướng dẫn khai báo hai chiều, không trỏ ra ngoài `documents.json`; "
          f"văn bản lớp lịch sử có `status = het_hieu_luc` và ngày hết hiệu lực. Kết quả 6–7: "
          f"{'ĐẠT' if not loi_67 else f'{len(loi_67)} LỖI'} ({len(docs)} văn bản trong documents.json, "
          f"{sum(1 for m in docs.values() if m.get('layer') == 'lich_su')} văn bản lịch sử chỉ có metadata).", "",
          "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    md += ["| " + " | ".join(str(x) for x in h) + " |" for h in hang]
    md += [f"| **Tổng** | {tong[0]} | {tong[1]} | {tong[2]} | {tong[3]} | {tong[4]} | | "
           f"{sum(h[7] for h in hang)} | {sum(h[8] for h in hang)} | {tong_dv} | {tim_thay[0]}/{tim_thay[1]} | "
           f"{sum(h[11] for h in hang)} | | {'ĐẠT' if not tong_loi else f'{tong_loi} LỖI'} |", ""]
    md += ["## Lỗi", ""] + ([f"- {x}" for x in chi_tiet] or ["Không có lỗi."])
    OUT.write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    for h in hang:
        print(f"{h[0]:<12} Chuong {h[2]:>2}  Muc {h[3]:>2}  Dieu {h[5]:>3}/{h[6]:<3} Khoan {h[7]:>4}  Diem {h[8]:>4}  "
              f"nguyen van {h[10]:>9}  {h[13]}")
    print(f"Tong: {tong_dv} don vi, nguyen van {tim_thay[0]}/{tim_thay[1]} truong. So loi: {tong_loi} "
          f"-> {OUT.relative_to(ROOT)}")
    for x in chi_tiet[:30]:
        print("  ", x)
    return tong_loi == 0


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
