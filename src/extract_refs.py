# -*- coding: utf-8 -*-
"""
extract_refs.py - Trich xuat tham chieu va uy quyen tu units.jsonl (Chuong 10).
Dau ra: data/graph/refs.csv (moi dong mot tham chieu) va data/graph/unresolved.csv.
Chay: python src/extract_refs.py
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data" / "corpus"
OUT = ROOT / "data" / "graph"

LETTERS = "abcdđeghiklmnopqrstuvxy"
NUM_LIST = r"\d+(?:\s*,\s*\d+)*(?:\s+và\s+(?:khoản\s+)?\d+)?"
LET_LIST = r"[a-zđ](?:\s*,\s*[a-zđ])*(?:\s+và\s+(?:điểm\s+)?[a-zđ])?"
# Mot "cum tham chieu": [điểm ...] [khoản ...] Điều (này|N) [của Luật này | của <van ban khac>]
REF = re.compile(
    r"(?:điểm\s+(?P<p>" + LET_LIST + r")\s+)?"
    r"(?:(?:các\s+)?khoản\s+(?P<k>" + NUM_LIST + r")\s+)?"
    r"Điều\s+(?P<d>này|\d+[a-z]?)"
    r"(?P<scope>\s+(?:của\s+)?(?:Luật|Nghị định|Bộ luật)\s+(?:này|số\s+[\w/\-Đ]+|[^,.;]{0,60}))?")
REF_KHOAN_NAY = re.compile(r"(?:điểm\s+(?P<p>" + LET_LIST + r")\s+)?khoản\s+này\b")
REF_DOC = re.compile(r"(?:Luật|Nghị định|Thông tư|Nghị quyết)\s+số\s+(?P<num>\d+/\d{4}/[\wĐđ\-]+)")
DELEG = re.compile(r"(?P<ai>Chính phủ|Thủ tướng Chính phủ|Bộ trưởng Bộ [A-ZĐ][\w\s]{2,40}?)\s+"
                   r"(?P<viec>quy định chi tiết|quy định|ban hành|hướng dẫn)")
DANH_MUC = re.compile(r"danh mục do (?P<ai>Chính phủ|Thủ tướng Chính phủ) ban hành")
THEO_QD = re.compile(r"theo quy định của (?P<ai>Chính phủ|Thủ tướng Chính phủ)")
# Cau dan cua dieu sua doi van ban khac (vd L116_2025.D43.K2: "... của Luật Bảo vệ quyền lợi người tiêu dùng số
# 19/2023/QH15 như sau:"): moi don vi ben duoi ke thua pham vi van ban co so hieu nay.
SCOPE_DAN = re.compile(r"của\s+((?:Bộ\s+)?[Ll]uật|Nghị định|Thông tư)[^;:]*?số\s+(\d+/\d{4}/[A-ZĐ0-9\-]+)")
SO_HIEU = re.compile(r"số\s+(\d+/\d{4}/[\wĐ\-]+)")


def split_nums(s):
    return re.findall(r"\d+", s or "")


def split_lets(s):
    return re.findall(r"\b[a-zđ]\b", s or "")


def pid(letter):
    return "dd" if letter == "đ" else letter


def ctx_ids(u):
    """Tra ve (doc, dieu, khoan) cua don vi nguon, de giai 'Điều này', 'khoản này'."""
    m = re.match(r"^(?P<doc>[^.]+)(?:\.C[IVXLC]+(?:\.M\d+)?)?(?:\.D(?P<d>[\w]+))?(?:\.K(?P<k>\d+))?", u["id"])
    return m.group("doc"), m.group("d"), m.group("k")


def title_aliases(docs):
    """Ten van ban (chu thuong) -> doc_id. Them ten ngan cua LUAT (bo phan 'số ...'), vd 'luật an ninh mạng',
    vi nghi dinh thuong viet 'Điều 26 Luật Bảo vệ dữ liệu cá nhân' khong kem so hieu. Chi lay van ban lop chinh."""
    out = {}
    for d in docs:
        if not d.get("title") or d.get("layer", "chinh") != "chinh":
            continue
        out[d["title"].lower()] = d["doc_id"]
        if d.get("type") == "Luật":
            out[re.sub(r"\s+số\s+.*$", "", d["title"]).lower()] = d["doc_id"]
    return out


def resolve_scope(scope, doc, doc_by_number, doc_by_title, doc_year=None):
    """'của Luật này' -> van ban hien tai; 'Nghị định số 13/2023/NĐ-CP' -> theo so hieu;
    'Luật Bảo vệ dữ liệu cá nhân' -> theo ten; khong xac dinh duoc -> None."""
    if not scope or re.search(r"\bnày\b", scope):
        return doc
    num = re.search(r"số\s+([\w/\-Đ]+)", scope)
    if num:
        return doc_by_number.get(num.group(1))
    low = scope.lower()
    hits = [(t, d) for t, d in doc_by_title.items() if t in low]
    if not hits:
        return None
    t, d = max(hits, key=lambda h: len(h[0]))                        # ten dai nhat khop truoc
    years = set(re.findall(r"\b(19\d{2}|20\d{2})\b", low))
    if doc_year and years and doc_year.get(d) not in years:            # 'Luật An ninh mạng năm 2018' != L116_2025
        return None
    return d


def ngoai_id(scope, clause):
    """Dich ngoai corpus: NGOAI:<so hieu> neu pham vi ghi so hieu (tim trong ca menh de, vi nhom scope cua REF
    toi da 60 ky tu co the cat ngang so hieu); pham vi chi co ten van ban thi giu nguyen cum: NGOAI:<cum>."""
    m = SO_HIEU.search(clause) if re.search(r"\bsố\b", scope) else None
    return "NGOAI:" + (m.group(1) if m else scope)


def targets_from_match(m, tdoc, cur_d, ngoai):
    if tdoc is None:
        return [(ngoai, "ngoai_corpus")]
    d = m.group("d")
    dnum = cur_d if d == "này" else d
    if dnum is None:
        return []
    ks, ps = split_nums(m.group("k")), split_lets(m.group("p"))
    base = f"{tdoc}.D{dnum}"
    if not ks:
        return [(base, "dieu")]
    if not ps:
        return [(f"{base}.K{k}", "khoan") for k in ks]
    return [(f"{base}.K{k}.P{pid(p)}", "diem") for k in ks for p in ps]


def scope_sources(matches, text):
    """Chi so cum tham chieu mang pham vi (van ban) cho tung cum; None neu cum khong ghi ten van ban.
    Cum KHONG co pham vi rieng ma dung ngay truoc mot cum khac (chi cach nhau dau phay / 'và') thi dung chung
    pham vi cua cum sau: 'khoản 5 Điều 9, khoản 6 Điều 10 và Điều 12 của Luật An ninh mạng' -> ca ba thuoc
    Luat An ninh mang."""
    src = [i if (m.group("scope") or "").strip() else None for i, m in enumerate(matches)]
    for i in range(len(matches) - 2, -1, -1):
        gap = text[matches[i].end():matches[i + 1].start()]
        if src[i] is None and src[i + 1] is not None and matches[i].group("d") != "này" and \
                re.fullmatch(r"\s*(,|và|,\s*và)\s*", gap):
            src[i] = src[i + 1]
    return src


def rule_ref(m, s, i, scope):
    """rule_id cua mot cum REF khong ke thua pham vi (danh sach day du: docs/rules.md)."""
    if s is None:
        return "R_REF_DIEU_NAY" if m.group("d") == "này" else "R_REF_CUNG_VB"
    if s != i:
        return "R_REF_PHAM_VI_LAN"
    if re.search(r"\bnày\b", scope):
        return "R_REF_VB_NAY"
    return "R_REF_SO_HIEU" if re.search(r"\bsố\b", scope) else "R_REF_TEN_VB"


def pham_vi_ke_thua(units):
    """{unit_id: so hieu X}: cau dan (lead) cua chinh don vi hoac cua cap cha GAN NHAT co cum
    'của Luật/Bộ luật/Nghị định/Thông tư ... số X'. Chi doc lead, khong doc text: pham vi ghi ngay trong cau cua
    don vi da do nhom scope cua REF xu ly; doc text se day ca cau 'theo quy định của Nghị định số 13/2023...' ra
    ngoai corpus."""
    by_id = {u["id"]: u for u in units}
    out = {}
    for u in units:
        v = u
        while v:
            m = SCOPE_DAN.search(v.get("lead") or "")
            if m:
                out[u["id"]] = m.group(2)
                break
            v = by_id.get(v["parent_id"])
    return out


def extract(units, docs):
    """Tra ve (canh, chua_giai_quyet, so_tham_chieu_noi_bo). Tach rieng de viet test."""
    doc_by_number = {d.get("number"): d["doc_id"] for d in docs if d.get("number")}
    # ten van ban (chu thuong) -> doc_id; chi lay van ban lop chinh de tranh nham ban cu cung ten
    doc_by_title = title_aliases(docs)
    doc_year = {d["doc_id"]: d["doc_id"].rsplit("_", 1)[-1] for d in docs}
    ids = {u["id"] for u in units}
    parent = {u["id"]: u["parent_id"] for u in units}
    ke_thua = pham_vi_ke_thua(units)

    def ancestors(i):
        out = set()
        while i in parent and parent[i]:
            i = parent[i]
            out.add(i)
        return out

    rows, unresolved, internal = [], [], 0
    for u in units:
        if u["level"] not in ("dieu", "khoan", "diem"):
            continue
        text = u["text"]
        doc, cur_d, cur_k = ctx_ids(u)
        x = ke_thua.get(u["id"])
        ms = list(REF.finditer(text))
        for i, (m, s) in enumerate(zip(ms, scope_sources(ms, text))):
            if s is None and x and m.group("d") != "này":
                # khong ghi ten van ban -> thuoc van ban X cua cau dan gan nhat (dieu sua doi luat khac)
                tdoc, ngoai, rule = doc_by_number.get(x), "NGOAI:" + x, "R_SCOPE_INHERIT"
            else:                                                       # tu ghi ten van ban thang pham vi ke thua
                scope = ms[s].group("scope").strip() if s is not None else ""
                tdoc = resolve_scope(scope, doc, doc_by_number, doc_by_title, doc_year)
                ngoai = ngoai_id(scope, re.split(r"[;:]", text[ms[s].start("scope"):])[0]) if s is not None else ""
                rule = rule_ref(m, s, i, scope)
            for tgt, gran in targets_from_match(m, tdoc, cur_d, ngoai):
                loai = "THAM_CHIEU"
                before = re.split(r"[.;:]", text[:m.start()])[-1]      # ca menh de chua cum tham chieu
                if not tgt.startswith("NGOAI:") and not tgt.startswith(doc + ".") and \
                        re.search(r"(quy định chi tiết|hướng dẫn)", before):
                    loai = "QUY_DINH_CHI_TIET"
                row = {"nguon": u["id"], "dich": tgt, "loai": loai, "cap_dich": gran,
                       "cum_goc": m.group(0).strip(), "rule_id": rule}
                if tgt.startswith("NGOAI:"):
                    unresolved.append({**row, "ly_do": "van ban ngoai corpus"})
                elif tgt not in ids:
                    unresolved.append({**row, "ly_do": "khong ton tai trong corpus"})
                elif tgt == u["id"] or tgt in ancestors(u["id"]):
                    internal += 1          # "Điều này" tro ve chinh Dieu chua no: da co canh THUOC
                else:
                    rows.append(row)
        for m in REF_KHOAN_NAY.finditer(text):
            if cur_k and m.group("p"):
                for p in split_lets(m.group("p")):
                    tgt = f"{doc}.D{cur_d}.K{cur_k}.P{pid(p)}"
                    if tgt in ids and tgt != u["id"]:
                        rows.append({"nguon": u["id"], "dich": tgt, "loai": "THAM_CHIEU",
                                     "cap_dich": "diem", "cum_goc": m.group(0), "rule_id": "R_DIEM_KHOAN_NAY"})
            else:
                internal += 1
        for m in REF_DOC.finditer(text):
            tdoc = doc_by_number.get(m.group("num"))
            row = {"nguon": u["id"], "dich": tdoc or ("NGOAI:" + m.group("num")), "loai": "THAM_CHIEU_VB",
                   "cap_dich": "van_ban", "cum_goc": m.group(0), "rule_id": "R_VB_SO_HIEU"}
            (rows if tdoc else unresolved).append(row if tdoc else {**row, "ly_do": "van ban ngoai corpus"})
        for rule, pat in (("R_UY_QUYEN_GIAO", DELEG), ("R_UY_QUYEN_DANH_MUC", DANH_MUC),
                          ("R_UY_QUYEN_THEO_QD", THEO_QD)):
            for m in pat.finditer(text):
                rows.append({"nguon": u["id"], "dich": "CQ:" + m.group("ai"), "loai": "UY_QUYEN",
                             "cap_dich": "co_quan", "cum_goc": m.group(0), "rule_id": rule})
    seen, uniq = set(), []
    for r in rows:
        key = (r["nguon"], r["dich"], r["loai"])
        if key not in seen:
            seen.add(key)
            uniq.append(r)
    return uniq, unresolved, internal


def main():
    units = [json.loads(x) for x in (CORPUS / "units.jsonl").read_text(encoding="utf-8").splitlines()]
    docs = json.loads((CORPUS / "documents.json").read_text(encoding="utf-8"))
    uniq, unresolved, internal = extract(units, docs)
    OUT.mkdir(parents=True, exist_ok=True)
    for name, data, extra in (("refs.csv", uniq, []), ("unresolved.csv", unresolved, ["ly_do"])):
        with open(OUT / name, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["nguon", "dich", "loai", "cap_dich", "cum_goc"] + extra + ["rule_id"])
            w.writeheader()
            w.writerows(data)
    by_type = {}
    for r in uniq:
        by_type[r["loai"]] = by_type.get(r["loai"], 0) + 1
    print(f"Canh: {len(uniq)} {by_type} | tham chieu noi bo bo qua: {internal} | chua giai quyet: {len(unresolved)}")


if __name__ == "__main__":
    main()
