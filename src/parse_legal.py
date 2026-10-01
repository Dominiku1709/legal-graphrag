# -*- coding: utf-8 -*-
"""
parse_legal.py (v2) - Chuan hoa van ban phap ly Viet Nam thanh corpus co cau truc.
Thay doi so voi v1: dung text_norm dung chung; ap dung data/corrections; chon ban lam viec
(__text_*) tu dong; ghep cau dan cap Dieu vao ngu canh; bo dau trang OCR.
Du an: GraphRAG-Enhanced Fine-tuned PhoBERT for Legal QA

Cach dung:
    python src/parse_legal.py extract          # raw/  -> interim/*.txt
    python src/parse_legal.py parse            # interim/ -> corpus/units.jsonl
    python src/parse_legal.py validate         # kiem tra + corpus_stats.md
    python src/parse_legal.py all              # chay ca 3 buoc tren
    python src/parse_legal.py sample           # tao review_sheet.csv de kiem tra tay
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
CORPUS = ROOT / "data" / "corpus"
DOCS_META = CORPUS / "documents.json"
CORR = ROOT / "data" / "corrections"

# ---------------------------------------------------------------- 1. EXTRACT
def extract_docx(path):
    import docx
    d = docx.Document(str(path))
    lines = [p.text for p in d.paragraphs]
    # Bang trong van ban (neu co) - doc tung o, noi bang " | "
    for t in d.tables:
        for row in t.rows:
            lines.append(" | ".join(c.text.strip() for c in row.cells))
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
        out.write_text(text, encoding="utf-8")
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
RE_CHUONG = re.compile(r"^Chương\s+([IVXLC]+)\b\.?\s*(.*)$")
RE_MUC = re.compile(r"^Mục\s+(\d+)\b\.?\s*(.*)$")
RE_DIEU = re.compile(r"^Điều\s+(\d+[a-z]?)\.\s*(.*)$")
RE_KHOAN = re.compile(r"^(\d{1,2})\.\s+(.+)$")   # 1-2 chu so: tranh bat nham "2025."
RE_DIEM = re.compile(r"^([a-zđ])\)\s+(.+)$")
RE_END = re.compile(r"^(Luật này (đã )?được Quốc hội|Nơi nhận\s*:|TM\.\s*CHÍNH PHỦ|"
                    r"CHỦ TỊCH QUỐC HỘI|KT\.\s*BỘ TRƯỞNG|BỘ TRƯỞNG$)")

VN_LETTERS = list("abcd") + ["đ"] + list("eghiklmnopqrstuvxy")


def letter_code(x):
    return "dd" if x == "đ" else x


class Parser:
    def __init__(self, doc_id, short_title, status):
        self.doc_id = doc_id
        self.short = short_title
        self.status = status
        self.units = []
        self.preamble = []
        self.chuong = self.muc = self.dieu = self.khoan = self.diem = None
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
        return self.diem or self.khoan or self.dieu or self.muc or self.chuong

    def append_text(self, ln):
        u = self.current()
        if u is None:
            self.preamble.append(ln)
            return
        # Chuong/Muc chua co tieu de o cung dong -> dong ke tiep la tieu de
        if u["level"] in ("chuong", "muc") and not u["heading"]:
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
        m = RE_CHUONG.match(ln)
        if m:
            self.chuong = self.new_unit("chuong", m[1], f"{self.doc_id}.C{m[1]}", None, m[2])
            self.muc = self.dieu = self.khoan = self.diem = None
            return
        m = RE_MUC.match(ln)
        if m and self.chuong:
            self.muc = self.new_unit("muc", m[1], f"{self.chuong['id']}.M{m[1]}", self.chuong, m[2])
            self.dieu = self.khoan = self.diem = None
            return
        m = RE_DIEU.match(ln)
        if m:
            parent = self.muc or self.chuong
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
            if a["level"] in ("chuong", "muc"):
                continue                         # bo Chuong/Muc cho gon; giu Dieu tro xuong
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
                  if RE_CHUONG.match(l) or RE_DIEU.match(l)), 0)
    end = next((i for i, l in enumerate(lines) if i > start and RE_END.match(l)), len(lines))
    return lines[:start], lines[start:end], lines[end:]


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
        m["closing"] = tail[:5]
        p = Parser(doc_id, m["short_title"], m["status"])
        for ln in body:
            p.feed(ln)
        units = p.finalize()
        all_units.extend(units)
        print(f"[OK] {doc_id}: {len(units)} don vi")
    CORPUS.mkdir(parents=True, exist_ok=True)
    with open(CORPUS / "units.jsonl", "w", encoding="utf-8") as f:
        for u in all_units:
            f.write(json.dumps(u, ensure_ascii=False) + "\n")
    DOCS_META.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")


# --------------------------------------------------------------- 4. VALIDATE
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
            errors.append(f"{doc_id}: khong co don vi nao (chua parse?)")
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
        n = lambda lv: sum(1 for u in du if u["level"] == lv)
        lens = [len(u["text_with_context"].split()) for u in du if u["level"] in ("khoan", "diem")]
        stats.append((doc_id, n("chuong"), n("dieu"), n("khoan"), n("diem"),
                      round(sum(lens) / max(len(lens), 1), 1), max(lens or [0])))

    rep = ["# Thong ke corpus", "",
           "| Van ban | Chuong | Dieu | Khoan | Diem | TB so tu/doan | Max so tu |",
           "|---|---|---|---|---|---|---|"]
    rep += [f"| {' | '.join(map(str, s))} |" for s in stats]
    rep += ["", f"Tong so don vi: {len(units)}", f"So loi: {len(errors)}", ""]
    rep += [f"- {e}" for e in errors]
    (CORPUS / "corpus_stats.md").write_text("\n".join(rep), encoding="utf-8")
    print("\n".join(rep))
    return len(errors) == 0


# ------------------------------------------------ 5. MAU KIEM TRA THU CONG
def run_sample(k=10, seed=42):
    """Chon ngau nhien k Dieu moi van ban, xuat review_sheet.csv de doi chieu tay."""
    import csv
    import random
    units = load_units()
    rnd = random.Random(seed)
    rows = []
    for doc_id in sorted({u["doc_id"] for u in units}):
        dieu = [u for u in units if u["doc_id"] == doc_id and u["level"] == "dieu"]
        for d in sorted(rnd.sample(dieu, min(k, len(dieu))), key=lambda x: x["order"]):
            rows.append({"doc_id": doc_id, "id": d["id"], "dieu": d["number"],
                         "full_text": d["full_text"], "nguoi_kiem_tra": "",
                         "ket_qua": "", "loai_loi": "", "ghi_chu": ""})
    with open(CORPUS / "review_sheet.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"Da tao review_sheet.csv voi {len(rows)} Dieu")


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
