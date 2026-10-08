# -*- coding: utf-8 -*-
"""
parse_legal.py (v2.2) - Chuan hoa van ban phap ly Viet Nam thanh corpus co cau truc.
Thay doi so voi v1: dung text_norm dung chung; ap dung data/corrections; chon ban lam viec
(__text_*) tu dong; ghep cau dan cap Dieu vao ngu canh; bo dau trang OCR.
v2.1: doc .docx theo dung thu tu bang; chong tieu de Chuong/Muc gia; kiem tra do phu (xem CHANGELOG).\nv2.2: them cap Phan va Tieu muc (bo cuc day du theo Luat 64/2025: Phan > Chuong > Muc > Tieu muc > Dieu > Khoan > Diem).
Du an: GraphRAG-Enhanced Fine-tuned PhoBERT for Legal QA

Cach dung:
    python src/parse_legal.py extract          # raw/  -> interim/*.txt
    python src/parse_legal.py parse            # interim/ -> corpus/units.jsonl
    python src/parse_legal.py validate         # kiem tra + corpus_stats.md
    python src/parse_legal.py all              # chay ca 3 buoc tren
    python src/parse_legal.py sample           # tao / cap nhat review_sheet.csv de kiem tra tay (GIU ket qua da dien)
Dau ra: data/corpus/units.jsonl (MOT file cho toan corpus), documents.json, corpus_stats.md, review_sheet.csv.
"""
import csv
import json
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from text_norm import normalize_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
INTERIM = ROOT / "data" / "interim"
CORPUS = ROOT / "data" / "corpus"          # CHI chua corpus chinh thuc: units.jsonl (MOT file) + documents.json
DOCS_META = CORPUS / "documents.json"
XEM_CAY = ROOT / "data" / "xem_cay"        # ban xem dang cay, sinh tu units.jsonl (khong phai dau vao cua chuong nao)
PHU_LUC = ROOT / "data" / "phu_luc"        # phu luc bi loai khoi corpus
CORR = ROOT / "data" / "corrections"

# ---------------------------------------------------------------- 1. EXTRACT
def extract_docx(path):
    """Doc doan van va bang THEO DUNG THU TU trong file (v2.1).
    v2 cu noi moi bang xuong cuoi file; voi ban .docx cua thuvienphapluat.vn, quoc hieu va khoi chu ky
    ('Noi nhan | TM. CHINH PHU') nam trong bang, nen parser khong thay diem dung va doc lan phu luc
    (test tests/test_docx_thu_tu.py). Moi hang bang -> 1 dong, cac o noi bang ' | ';
    o gop (merged) chi lay 1 lan; xuong dong trong o -> dau cach."""
    import docx
    from docx.oxml.ns import qn
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    d = docx.Document(str(path))
    lines = []
    for child in d.element.body.iterchildren():
        if child.tag == qn("w:p"):
            lines.append(Paragraph(child, d).text)
        elif child.tag == qn("w:tbl"):
            for row in Table(child, d).rows:
                seen, cells = set(), []
                for c in row.cells:
                    if id(c._tc) in seen:
                        continue
                    seen.add(id(c._tc))
                    cells.append(" ".join(c.text.split()))
                if any(cells):
                    lines.append(" | ".join(cells))
    return "\n".join(lines)


def extract_pdf(path):
    import pdfplumber
    pages = []
    with pdfplumber.open(str(path)) as pdf:
        for page in pdf.pages:
            pages.append(page.extract_text() or "")
    return "\n".join(pages)


def extract_html(path):
    from bs4 import BeautifulSoup
    html = path.read_text(encoding="utf-8", errors="ignore")
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "header", "footer"]):
        tag.decompose()
    # Uu tien khoi noi dung chinh neu biet selector; mac dinh lay body
    main = soup.find("div", class_="content1") or soup.body or soup
    return main.get_text("\n")


EXTRACTORS = {".docx": extract_docx, ".pdf": extract_pdf,
              ".html": extract_html, ".htm": extract_html}


def pick_working_files():
    """Moi doc_id chon 1 file lam viec: uu tien <doc_id>__text_*.<ext>, neu khong co thi <doc_id>.<ext>.
    Bo qua file __ocr (chi dung de doi chieu, Chuong 6)."""
    groups = {}
    for f in sorted(RAW.iterdir()):
        if not f.is_file() or f.suffix.lower() not in EXTRACTORS or "__ocr" in f.stem:
            continue
        doc_id = f.stem.split("__")[0]
        groups.setdefault(doc_id, []).append(f)
    chosen = {}
    for doc_id, fs in groups.items():
        text_versions = [f for f in fs if "__text_" in f.stem]
        chosen[doc_id] = text_versions[0] if text_versions else fs[0]
    return chosen


def apply_corrections(text, doc_id):
    """Ap dung data/corrections/<doc_id>.csv. Moi chuoi 'tim' phai xuat hien DUNG 1 lan."""
    path = CORR / f"{doc_id}.csv"
    if not path.exists():
        return text, 0
    n = 0
    with open(path, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            tim, thay = normalize_text(row["tim"]), normalize_text(row["thay_bang"])
            k = text.count(tim)
            if k != 1:
                raise ValueError(f"{doc_id}: chuoi sua '{tim[:50]}' xuat hien {k} lan (phai la 1)")
            text = text.replace(tim, thay)
            n += 1
    return text, n


def run_extract():
    INTERIM.mkdir(parents=True, exist_ok=True)
    for doc_id, f in pick_working_files().items():
        is_pdf = f.suffix.lower() == ".pdf"
        text = clean_text(EXTRACTORS[f.suffix.lower()](f), from_pdf=is_pdf)
        text, n_corr = apply_corrections(text, doc_id)
        out = INTERIM / f"{doc_id}.txt"
        out.write_text(text, encoding="utf-8", newline="\n")
        print(f"[OK] {f.name} -> {out.name} ({len(text.splitlines())} dong, {n_corr} sua loi)")
    for f in sorted(RAW.iterdir()):
        if f.is_file() and f.suffix.lower() == ".doc":
            print(f"[BO QUA] {f.name}: doi .doc sang .docx truoc")


# ------------------------------------------------------------------ 2. CLEAN
# (Bang thay ky tu dac biet da chuyen sang text_norm.CHAR_MAP)

NOISE_PATTERNS = [
    re.compile(r"^\s*\d{1,3}\s*$"),                       # so trang don
    re.compile(r"^\s*Trang\s+\d+(\s*/\s*\d+)?\s*$", re.I), # "Trang 3/20"
    re.compile(r"^\s*CÔNG BÁO\s*/.*$"),                    # header cong bao
    re.compile(r"^\s*Số\s+\d+\s*\+\s*\d+.*Ngày.*$"),       # "So 45 + 46/Ngay..."
]

STRUCT_START = re.compile(r"^(Chương\s+[IVXLC]+|Mục\s+\d+|Điều\s+\d+|\d+\.\s|[a-zđ]\)\s|-\s)")


def clean_text(text, from_pdf=False):
    text = re.sub(r"<<<TRANG \d+>>>", "\n", text)       # dau trang cua ocr_pdf.py
    lines = []
    for ln in text.split("\n"):
        ln = normalize_text(ln)                            # NFC + ky tu dac biet + dat dau
        if not ln:
            continue
        if any(p.match(ln) for p in NOISE_PATTERNS):
            continue
        lines.append(ln)
    if from_pdf:
        lines = join_broken_lines(lines)
    return "\n".join(lines)


def join_broken_lines(lines):
    """PDF hay ngat dong giua cau. Noi dong i+1 vao dong i neu dong i chua ket
    thuc cau va dong i+1 khong phai mo dau mot don vi cau truc."""
    out = []
    for ln in lines:
        if out:
            prev = out[-1]
            prev_open = not re.search(r"[.:;!?\"]$", prev)
            if prev_open and not STRUCT_START.match(ln) and not prev.isupper():
                out[-1] = prev + " " + ln
                continue
        out.append(ln)
    return out


# ------------------------------------------------------------------ 3. PARSE
RE_PHAN = re.compile(r"^(?:PHẦN|Phần)\s+(?:THỨ|thứ)\s+([^\s.]+)\.?\s*(.*)$|^(?:PHẦN|Phần)\s+([IVXLC]+|\d+)\.?\s*(.*)$")
RE_CHUONG = re.compile(r"^Chương\s+([IVXLC]+)\b\.?\s*(.*)$")
RE_MUC = re.compile(r"^Mục\s+(\d+)\b\.?\s*(.*)$")
RE_TIEU_MUC = re.compile(r"^Tiểu mục\s+(\d+)(?:\.\s*(.*))?$")   # bat buoc dau cham hoac het dong
RE_DIEU = re.compile(r"^Điều\s+(\d+[a-z]?)\.\s*(.*)$")
RE_KHOAN = re.compile(r"^(\d{1,2})\.\s+(.+)$")   # 1-2 chu so: tranh bat nham "2025."
RE_DIEM = re.compile(r"^([a-zđ])\)\s+(.+)$")
RE_END = re.compile(r"^(Luật này (đã )?được Quốc hội|Nơi nhận\s*:|TM\.\s*CHÍNH PHỦ|"
                    r"CHỦ TỊCH QUỐC HỘI|KT\.\s*BỘ TRƯỞNG|BỘ TRƯỞNG$)")

RE_PREFIX = re.compile(r"^((?:PHẦN|Phần)\s+(?:(?:THỨ|thứ)\s+\S+|[IVXLC]+|\d+)\.?|Tiểu mục\s+\d+\.?|Chương\s+[IVXLC]+\.?|Mục\s+\d+\.?|Điều\s+\d+[a-z]?\.|\d{1,2}\.|[a-zđ]\))\s*")

VN_LETTERS = list("abcd") + ["đ"] + list("eghiklmnopqrstuvxy")


SO_THU_TU = {"nhất": 1, "một": 1, "hai": 2, "ba": 3, "tư": 4, "bốn": 4, "năm": 5, "sáu": 6, "bảy": 7,
             "tám": 8, "chín": 9, "mười": 10}
LA_MA = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}


def phan_number(m):
    """'PHAN THU NHAT' -> 1; 'Phan II' -> 2; 'Phan 3' -> 3. Tra ve (so, phan_con_lai) hoac None."""
    if m[1]:
        n = SO_THU_TU.get(m[1].lower())
        return (n, m[2]) if n else None
    tok, rest = m[3], m[4]
    if tok.isdigit():
        return int(tok), rest
    v = [LA_MA[c] for c in tok]
    return sum(-a if a < b else a for a, b in zip(v, v[1:] + [0])), rest


THU_TU_CHU = {1: "nhất", 2: "hai", 3: "ba", 4: "tư", 5: "năm", 6: "sáu", 7: "bảy", 8: "tám", 9: "chín", 10: "mười"}


def letter_code(x):
    return "dd" if x == "đ" else x


def is_heading_rest(rest):
    """v2.1: phan sau 'Chuong II' / 'Muc 6' chi la tieu de khi RONG hoac VIET HOA toan bo.
    Cau van thuong nhu 'Muc 6 Chuong II Nghi dinh nay quy dinh ...' (ND330 Dieu 7) khong phai tieu de."""
    rest = rest.strip()
    return rest == "" or (any(ch.isalpha() for ch in rest) and rest == rest.upper())


class Parser:
    def __init__(self, doc_id, short_title, status):
        self.doc_id = doc_id
        self.short = short_title
        self.status = status
        self.units = []
        self.preamble = []
        self.phan = self.chuong = self.muc = self.tieu_muc = self.dieu = self.khoan = self.diem = None
        self.in_quote = False
        self.order = 0

    # --- tao don vi
    def new_unit(self, level, number, uid, parent, heading=""):
        self.order += 1
        u = {"id": uid, "doc_id": self.doc_id, "level": level, "number": number,
             "parent_id": parent["id"] if parent else None, "order": self.order,
             "heading": heading, "lead": "", "text": "", "status": self.status}
        self.units.append(u)
        return u

    def current(self):
        return (self.diem or self.khoan or self.dieu or self.tieu_muc or self.muc or self.chuong
                or self.phan)

    def append_text(self, ln):
        u = self.current()
        if u is None:
            self.preamble.append(ln)
            return
        # Phan/Chuong/Muc/Tieu muc chua co tieu de o cung dong -> dong ke tiep la tieu de
        if u["level"] in ("phan", "chuong", "muc", "tieu_muc") and not u["heading"]:
            u["heading"] = ln
            return
        u["text"] = (u["text"] + " " + ln).strip()

    # --- xu ly tung dong
    def feed(self, ln):
        if self.in_quote:                       # dang o trong doan trich dan
            self.append_text(ln)
            if ln.count('"') % 2 == 1:
                self.in_quote = False
            return
        m = RE_PHAN.match(ln)                   # v2.2: cap Phan (Luat 64/2025: Phan > Chuong > ...)
        pn = phan_number(m) if m else None
        if pn and is_heading_rest(pn[1]) and (m[1] or ln.startswith("PHẦN")):
            self.phan = self.new_unit("phan", str(pn[0]), f"{self.doc_id}.PH{pn[0]}", None, pn[1])
            self.chuong = self.muc = self.tieu_muc = self.dieu = self.khoan = self.diem = None
            return
        m = RE_CHUONG.match(ln)
        if m and is_heading_rest(m[2]):
            self.chuong = self.new_unit("chuong", m[1], f"{self.doc_id}.C{m[1]}", self.phan, m[2])
            self.muc = self.tieu_muc = self.dieu = self.khoan = self.diem = None
            return
        m = RE_MUC.match(ln)
        if m and self.chuong and is_heading_rest(m[2]):
            self.muc = self.new_unit("muc", m[1], f"{self.chuong['id']}.M{m[1]}", self.chuong, m[2])
            self.tieu_muc = self.dieu = self.khoan = self.diem = None
            return
        m = RE_TIEU_MUC.match(ln)               # v2.2: cap Tieu muc (nam trong Muc)
        if m and self.muc:
            self.tieu_muc = self.new_unit("tieu_muc", m[1], f"{self.muc['id']}.TM{m[1]}", self.muc, m[2] or "")
            self.dieu = self.khoan = self.diem = None
            return
        m = RE_DIEU.match(ln)
        if m:
            parent = self.tieu_muc or self.muc or self.chuong or self.phan
            self.dieu = self.new_unit("dieu", m[1], f"{self.doc_id}.D{m[1]}", parent, m[2])
            self.khoan = self.diem = None
            return
        if self.dieu is not None:
            m = RE_KHOAN.match(ln)
            if m:
                self.khoan = self.new_unit("khoan", m[1], f"{self.dieu['id']}.K{m[1]}", self.dieu)
                self.diem = None
                self._set_body(self.khoan, m[2])
                return
            m = RE_DIEM.match(ln)
            if m:
                if self.khoan is None:          # diem nam truc tiep duoi Dieu -> khoan ngam K0
                    self.khoan = self.new_unit("khoan", "0", f"{self.dieu['id']}.K0", self.dieu)
                    self.khoan["lead"] = self.dieu["text"]
                    self.dieu["text"] = ""
                self.diem = self.new_unit("diem", m[1],
                                          f"{self.khoan['id']}.P{letter_code(m[1])}", self.khoan)
                self._set_body(self.diem, m[2])
                return
        self.append_text(ln)
        if ln.count('"') % 2 == 1:
            self.in_quote = True

    def _set_body(self, u, body):
        u["text"] = body
        if body.count('"') % 2 == 1:
            self.in_quote = True

    # --- hau xu ly: cau dan cua khoan, context, full_text
    def finalize(self):
        by_id = {u["id"]: u for u in self.units}
        children = {}
        for u in self.units:
            children.setdefault(u["parent_id"], []).append(u)

        for u in self.units:
            kids = children.get(u["id"], [])
            # Khoan co diem: phan text cua khoan chinh la "cau dan"
            if u["level"] == "khoan" and any(c["level"] == "diem" for c in kids):
                if not u["lead"]:
                    u["lead"] = u["text"]
            # Dieu co khoan: phan text cua Dieu (neu co) la cau dan cap Dieu (vd Dieu 2, Dieu 29)
            if u["level"] == "dieu" and u["text"] and any(c["level"] == "khoan" and c["number"] != "0" for c in kids):
                u["lead"] = u["text"]
            u["path"] = self._path(u, by_id)
            u["text_with_context"] = self._context(u, by_id)
        for u in self.units:
            if u["level"] == "dieu":
                u["full_text"] = self._full(u, children)
        return self.units

    def _ancestors(self, u, by_id):
        chain = []
        p = by_id.get(u["parent_id"])
        while p:
            chain.append(p)
            p = by_id.get(p["parent_id"])
        return list(reversed(chain))

    def _label(self, u):
        if u["level"] == "phan":
            n = int(u["number"])
            return f"Phần thứ {THU_TU_CHU.get(n, n)}. {u['heading']}".strip(". ")
        if u["level"] == "tieu_muc":
            return f"Tiểu mục {u['number']}. {u['heading']}".strip(". ")
        if u["level"] == "chuong":
            return f"Chương {u['number']}. {u['heading']}".strip(". ")
        if u["level"] == "muc":
            return f"Mục {u['number']}. {u['heading']}".strip(". ")
        if u["level"] == "dieu":
            return f"Điều {u['number']}. {u['heading']}".strip(". ")
        if u["level"] == "khoan":
            return "" if u["number"] == "0" else f"Khoản {u['number']}"
        return f"Điểm {u['number']}"

    def _path(self, u, by_id):
        return [l for l in (self._label(a) for a in self._ancestors(u, by_id)) if l]

    def _context(self, u, by_id):
        parts = [self.short]
        for a in self._ancestors(u, by_id):
            if a["level"] in ("phan", "chuong", "muc", "tieu_muc"):
                continue                         # bo Phan/Chuong/Muc/Tieu muc cho gon; giu Dieu tro xuong
            lab = self._label(a)
            if a["level"] in ("khoan", "dieu") and a["lead"]:
                lab = (lab + ": " if lab else "") + a["lead"]
            if lab:
                parts.append(lab)
        own = self._label(u)
        body = u["text"] or u["lead"]
        if own and body:
            parts.append(own + ": " + body)
        else:
            parts.append(own or body)
        return " > ".join(p for p in parts if p)

    def _full(self, u, children):
        out = [f"Điều {u['number']}. {u['heading']}"]
        if u["text"]:
            out.append(u["text"])

        def walk(x):
            for c in children.get(x["id"], []):
                pre = "" if (c["level"] == "khoan" and c["number"] == "0") else (
                    f"{c['number']}. " if c["level"] == "khoan" else f"{c['number']}) ")
                out.append(pre + (c["text"] or c["lead"]))
                walk(c)
        walk(u)
        return "\n".join(o for o in out if o.strip())


def split_sections(lines):
    """Tach: phan mo dau (quoc hieu, can cu) | than van ban | phan ket."""
    start = next((i for i, l in enumerate(lines)
                  if RE_PHAN.match(l) or RE_CHUONG.match(l) or RE_DIEU.match(l)), 0)
    end = next((i for i, l in enumerate(lines) if i > start and RE_END.match(l)), len(lines))
    return lines[:start], lines[start:end], lines[end:]


RE_SO_HIEU = re.compile(r"\b\d+/\d{4}/[A-ZĐ0-9-]+")


def can_cu(bases, meta):
    """Van ban trong documents.json duoc neu lam CAN CU ban hanh: so hieu DAU TIEN cua moi dong 'Căn cứ ...'
    (bo qua cac luat sua doi liet ke sau 'được sửa đổi, bổ sung bởi')."""
    so = {m["number"]: m["doc_id"] for m in meta if m.get("number")}
    out = []
    for b in bases:
        m = RE_SO_HIEU.search(b)
        if m and m.group(0) in so and so[m.group(0)] not in out:
            out.append(so[m.group(0)])
    return out


def run_parse():
    meta = json.loads(DOCS_META.read_text(encoding="utf-8"))
    meta_by_id = {m["doc_id"]: m for m in meta}
    all_units = []
    for txt in sorted(INTERIM.glob("*.txt")):
        doc_id = txt.stem
        if doc_id not in meta_by_id:
            print(f"[CANH BAO] {doc_id} chua co trong documents.json -> bo qua")
            continue
        m = meta_by_id[doc_id]
        lines = txt.read_text(encoding="utf-8").split("\n")
        head, body, tail = split_sections(lines)
        m["preamble_bases"] = [l for l in head if l.startswith("Căn cứ")]
        m["can_cu"] = can_cu(m["preamble_bases"], meta)
        m["closing"] = tail[:5]
        p = Parser(doc_id, m["short_title"], m["status"])
        for ln in body:
            p.feed(ln)
        units = p.finalize()
        all_units.extend(units)
        print(f"[OK] {doc_id}: {len(units)} don vi")
    CORPUS.mkdir(parents=True, exist_ok=True)
    with open(CORPUS / "units.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for u in all_units:
            f.write(json.dumps(u, ensure_ascii=False) + "\n")
    DOCS_META.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")


# --------------------------------------------------------------- 4. VALIDATE
def doan_dai(units, nguong=(256, 320)):
    """Muc 'doan dai' cua corpus_stats.md: do dai text_with_context (= chuoi dua vao mo hinh truy hoi) cua Khoan/Diem,
    tach phan NOI DUNG va phan TIEN TO ngu canh (ten van ban > Dieu > cau dan). 'tu' = am tiet tach theo dau cach."""
    import statistics as st
    by = {}
    for u in units:
        if u["level"] in ("khoan", "diem"):
            tw, t = len(u["text_with_context"].split()), len(u["text"].split())
            by.setdefault(u["doc_id"], []).append((tw, t, tw - t, u["id"]))
    rep = ["## Đoạn dài so với giới hạn PhoBERT (256 token)", "",
           "Tính trên `text_with_context` của Khoản/Điểm, là chuỗi đưa vào mô hình truy hồi. \"Từ\" = âm tiết (tách theo dấu cách); "
           "số token PhoBERT sau tách từ thường ít hơn số âm tiết, nhưng dấu câu và từ hiếm làm tăng lại "
           "(ước lượng chi tiết: `thu_nghiem/ket_qua/token.md`). **Chưa sửa corpus**; xử lý ở Chương 15.", "",
           f"| Văn bản | Số đoạn | TB từ | TB từ nội dung | TB từ tiền tố ngữ cảnh | Max | > {nguong[0]} từ | > {nguong[1]} từ |",
           "|---|---|---|---|---|---|---|---|"]
    dai = []
    for d, v in by.items():
        rep.append(f"| {d} | {len(v)} | {st.mean(x[0] for x in v):.1f} | {st.mean(x[1] for x in v):.1f} | "
                   f"{st.mean(x[2] for x in v):.1f} | {max(x[0] for x in v)} | {sum(x[0] > nguong[0] for x in v)} | "
                   f"{sum(x[0] > nguong[1] for x in v)} |")
        dai += [x for x in v if x[0] > nguong[1]]
    rep += ["", f"Đơn vị > {nguong[1]} từ ({len(dai)}): " + "; ".join(
        f"`{i}` {tw} từ (nội dung {t}, tiền tố {p})" for tw, t, p, i in sorted(dai, reverse=True)) + ".", "",
        f"Nhận xét: ở {sum(1 for x in dai if x[2] > x[1])}/{len(dai)} đơn vị trên, **tiền tố ngữ cảnh dài hơn chính nội dung** "
        "(NĐ 327 Điều 7: tên Điều và câu dẫn cấp Điều đều dài, lặp lại ở mọi Khoản/Điểm của Điều đó); các đơn vị còn lại dài do nội dung. "
        "Vì tiền tố đứng trước, nếu mã hoá rồi cắt phần đuôi thì mất chính nội dung đơn vị. Chương 15 nên: (a) rút gọn tiền tố "
        "(giữ tên văn bản + số Điều + tên Điều, cắt câu dẫn dài) hoặc đặt nội dung lên trước; hoặc (b) cửa sổ trượt 256 token, "
        "chồng 64 token, điểm đoạn = max các cửa sổ.", ""]
    return rep



def load_units():
    with open(CORPUS / "units.jsonl", encoding="utf-8") as f:
        return [json.loads(l) for l in f]


def check_sequence(nums, kind):
    """Tra ve danh sach loi neu day so / chu cai khong lien tuc."""
    errs = []
    if kind == "num":
        vals = [int(re.match(r"\d+", n)[0]) for n in nums if not re.search(r"[a-z]$", n)]
        vals = [v for v in vals if v != 0]
        for a, b in zip(vals, vals[1:]):
            if b != a + 1:
                errs.append(f"{a} -> {b}")
        if vals and vals[0] != 1:
            errs.append(f"bat dau tu {vals[0]}")
    else:
        idx = [VN_LETTERS.index(x) if x in VN_LETTERS else -1 for x in nums]
        if -1 in idx:
            errs.append(f"chu cai la: {nums}")
        for a, b in zip(idx, idx[1:]):
            if b != a + 1:
                errs.append(f"{VN_LETTERS[a]} -> {VN_LETTERS[b]}")
        if idx and idx[0] != 0:
            errs.append(f"bat dau tu {nums[0]}")
    return errs


def run_validate():
    units = load_units()
    meta = {m["doc_id"]: m for m in json.loads(DOCS_META.read_text(encoding="utf-8"))}
    ids = [u["id"] for u in units]
    id_set = set(ids)
    errors = []

    dup = {i for i in ids if ids.count(i) > 1}
    errors += [f"ID trung: {d}" for d in sorted(dup)]
    for u in units:
        if u["parent_id"] and u["parent_id"] not in id_set:
            errors.append(f"{u['id']}: parent_id khong ton tai")
        empty = not (u["text"] or u["lead"]).strip()
        if u["level"] == "diem" and empty:
            errors.append(f"{u['id']}: noi dung rong")
        if u["level"] == "khoan" and empty and u["number"] != "0":
            errors.append(f"{u['id']}: noi dung rong")
        if u["level"] == "dieu" and not u["heading"]:
            errors.append(f"{u['id']}: Dieu thieu ten")
        if unicodedata.normalize("NFC", u["text"]) != u["text"]:
            errors.append(f"{u['id']}: chua chuan hoa NFC")

    children = {}
    for u in units:
        children.setdefault(u["parent_id"], []).append(u)

    stats = []
    for doc_id, m in meta.items():
        du = [u for u in units if u["doc_id"] == doc_id]
        if not du:
            has_raw = any(f.stem.split("__")[0] == doc_id for f in RAW.iterdir() if f.is_file()) if RAW.exists() else False
            if has_raw:
                errors.append(f"{doc_id}: khong co don vi nao (chua parse?)")
            else:
                print(f"[CANH BAO] {doc_id}: chua co file goc trong data/raw (moi co metadata) -> bo qua")
            continue
        dieu = [u for u in du if u["level"] == "dieu"]
        errors += [f"{doc_id} Dieu: {e}" for e in check_sequence([d["number"] for d in dieu], "num")]
        exp = m.get("expected_articles")
        if exp and exp != len(dieu):
            errors.append(f"{doc_id}: co {len(dieu)} Dieu, ky vong {exp}")
        for d in dieu:
            ks = [c for c in children.get(d["id"], []) if c["level"] == "khoan"]
            errors += [f"{d['id']} Khoan: {e}" for e in check_sequence([k["number"] for k in ks], "num")]
            for k in ks:
                ps = [c["number"] for c in children.get(k["id"], []) if c["level"] == "diem"]
                errors += [f"{k['id']} Diem: {e}" for e in check_sequence(ps, "letter")]
        # v2.1 - do phu: moi dong cua than van ban phai nam nguyen van trong mot don vi
        # (bat loi 'nuot noi dung' ma kiem tra lien tuc khong thay, vd Muc gia o ND330 Dieu 7)
        itxt = INTERIM / f"{doc_id}.txt"
        if itxt.exists():
            _, body, _ = split_sections(itxt.read_text(encoding="utf-8").split("\n"))
            blob = "\n".join(f"{u['heading']}\n{u['text']}\n{u['lead']}" for u in du)
            for ln in body:
                core = RE_PREFIX.sub("", ln).strip()
                if core and core not in blob:
                    errors.append(f"{doc_id}: dong khong co trong corpus: {ln[:60]}")
        for u in du:
            if u["level"] in ("phan", "chuong", "muc") and u["heading"] != u["heading"].upper():
                errors.append(f"{u['id']}: ten Chuong/Muc khong viet hoa (nghi tieu de gia)")
        n = lambda lv: sum(1 for u in du if u["level"] == lv)
        lens = [len(u["text_with_context"].split()) for u in du if u["level"] in ("khoan", "diem")]
        stats.append((doc_id, m.get("layer") or "", n("chuong"), n("muc"), n("dieu"), n("khoan"), n("diem"),
                      round(sum(lens) / max(len(lens), 1), 1), max(lens or [0])))

    chi_meta = [m for d, m in meta.items() if not any(u["doc_id"] == d for u in units)]
    rep = ["# Thống kê corpus", "",
           "Corpus chính thức = **một** file `data/corpus/units.jsonl` (mỗi dòng một đơn vị, của mọi văn bản) "
           "+ `data/corpus/documents.json` (mỗi văn bản một mục).", "",
           "| Văn bản | Lớp | Chương | Mục | Điều | Khoản | Điểm | TB số từ/đoạn | Max số từ |",
           "|---|---|---|---|---|---|---|---|---|"]
    rep += [f"| {' | '.join(map(str, s))} |" for s in stats]
    rep += ["", f"Tổng số đơn vị: {len(units)} (của {len(stats)} văn bản có toàn văn)", f"Số lỗi: {len(errors)}", ""]
    if chi_meta:
        rep += [f"Văn bản chỉ có metadata trong documents.json (không có đơn vị): "
                + ", ".join(f"{m['doc_id']} ({m.get('layer')}, {m.get('status')})" for m in chi_meta), ""]
    rep += doan_dai(units)
    rep += ["## Lỗi", ""] + ([f"- {e}" for e in errors] or ["Không có lỗi."])
    (CORPUS / "corpus_stats.md").write_text("\n".join(rep), encoding="utf-8", newline="\n")
    print("\n".join(rep))
    return len(errors) == 0


# ------------------------------------------------ 5. MAU KIEM TRA THU CONG
REVIEW_COLS = ["doc_id", "id", "dieu", "ly_do_chon", "trang_pdf", "doi_chieu_tu_dong", "full_text",
               "nguoi_kiem_tra", "ket_qua", "loai_loi", "ghi_chu"]
REVIEW_NGUOI = ["nguoi_kiem_tra", "ket_qua", "loai_loi", "ghi_chu"]     # cot NGUOI dien - khong bao gio bi ghi de


def chon_kho(dieu, units):
    """3 truong hop kho nhat moi van ban (huong dan buoc 1.2 muc 10.2): Dieu giai thich tu ngu; mot Dieu co diem
    nam thang duoi Dieu (khoan ngam K0); mot Dieu co doan trich dan sua doi van ban khac (neu co)."""
    k0 = {u["parent_id"] for u in units if u["level"] == "khoan" and u["number"] == "0"}
    out = {}
    for d in dieu:
        if "giải thích từ ngữ" in d["heading"].lower() and "giai_thich_tu_ngu" not in out.values():
            out[d["id"]] = "giai_thich_tu_ngu"
    for d in dieu:
        if d["id"] in k0 and d["id"] not in out and "diem_duoi_dieu" not in out.values():
            out[d["id"]] = "diem_duoi_dieu"
    for d in dieu:
        if ("sửa đổi" in d["full_text"].lower() and '"' in d["full_text"] and d["id"] not in out
                and "trich_dan_sua_doi" not in out.values()):
            out[d["id"]] = "trich_dan_sua_doi"
    return out


def run_sample(k=10, seed=42):
    """Phieu kiem tra thu cong review_sheet.csv: k Dieu ngau nhien moi van ban (seed co dinh) + 3 truong hop kho.
    Chay lai KHONG xoa ket qua da dien (gop theo id); neu noi dung Dieu doi sau khi da kiem, ghi canh bao vao ghi_chu.
    Cot trang_pdf / doi_chieu_tu_dong tinh san bang review_ho_tro.py (giup mo dung trang PDF, khong thay nguoi kiem)."""
    import csv
    import random
    units = load_units()
    rnd = random.Random(seed)
    path = CORPUS / "review_sheet.csv"
    cu = {}
    if path.exists():
        for r in csv.DictReader(open(path, encoding="utf-8-sig")):
            cu[r["id"]] = r
    rows = []
    for doc_id in sorted({u["doc_id"] for u in units}):
        dieu = sorted([u for u in units if u["doc_id"] == doc_id and u["level"] == "dieu"], key=lambda x: x["order"])
        mau = {d["id"] for d in rnd.sample(dieu, min(k, len(dieu)))}
        kho = chon_kho(dieu, units)
        chon = [d for d in dieu if d["id"] in mau or d["id"] in kho]
        try:
            from review_ho_tro import ho_tro
            ht = ho_tro(doc_id, [d["number"] for d in chon])
        except Exception as e:                      # thieu OCR / bien ban Chuong 6 -> de trong
            print(f"[CANH BAO] {doc_id}: khong tinh duoc trang PDF ({e})")
            ht = {}
        for d in chon:
            ly_do = "; ".join(x for x in ("ngau_nhien" if d["id"] in mau else "", kho.get(d["id"], "")) if x)
            r = {"doc_id": doc_id, "id": d["id"], "dieu": d["number"], "ly_do_chon": ly_do,
                 "trang_pdf": ht.get(d["number"], ("", ""))[0], "doi_chieu_tu_dong": ht.get(d["number"], ("", ""))[1],
                 "full_text": d["full_text"], **{c: "" for c in REVIEW_NGUOI}}
            old = cu.get(d["id"])
            if old:
                for c in REVIEW_NGUOI:
                    r[c] = old.get(c, "")
                if old.get("full_text") and old["full_text"] != d["full_text"] and old.get("ket_qua"):
                    r["ghi_chu"] = ("[NỘI DUNG ĐÃ ĐỔI SAU KHI KIỂM - kiểm lại] " + r["ghi_chu"]).strip()
            rows.append(r)
    bo = [i for i, r in cu.items() if r.get("ket_qua") and i not in {x["id"] for x in rows}]
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=REVIEW_COLS)
        w.writeheader()
        w.writerows(rows)
    da = sum(1 for r in rows if r["ket_qua"])
    kho_n = sum(r["ly_do_chon"] != "ngau_nhien" for r in rows)
    print(f"review_sheet.csv: {len(rows)} Dieu ({sum('ngau_nhien' in r['ly_do_chon'] for r in rows)} ngau nhien + "
          f"{kho_n} truong hop kho, {sum(';' in r['ly_do_chon'] for r in rows)} trung nhau); da kiem {da}/{len(rows)}")
    if bo:
        print(f"[CANH BAO] {len(bo)} dong da kiem khong con trong mau: {bo[:5]}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    if cmd in ("extract", "all"):
        run_extract()
    if cmd in ("parse", "all"):
        run_parse()
    if cmd == "sample":
        run_sample()
    if cmd in ("validate", "all"):
        ok = run_validate()
        sys.exit(0 if ok else 1)
