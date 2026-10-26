# -*- coding: utf-8 -*-
"""query_preprocess_v1.py - BAN CU (truoc 15/10/2026), giu lai de doi chieu trong docs/ch17/danh_gia.md. Ban dang dung: query_preprocess.py.
query_preprocess.py - Hieu cau hoi truoc khi truy hoi (Chuong 17).
analyze(question) -> dict:
  text_norm   : cau hoi da chuan hoa (text_norm) + mo rong viet tat
  refs        : ma don vi neu nguoi dung NHAC THANG dieu khoan ("khoản 1 Điều 23 Luật BVDLCN")
  doc_hint    : van ban duoc nhac toi (theo ten/viet tat/so hieu)
  entities    : thuc the (ner_rules, che do cau hoi)
  as_of       : ngay ap dung (YYYY-MM-DD) neu cau hoi co moc thoi gian; mac dinh = hom nay
  qtype       : loai cau hoi du doan (10 loai cua Chuong 8) - bang tu khoa
  no_diacritics: True neu cau hoi gan nhu khong dau (canh bao; khong tu phuc hoi dau)
"""
import datetime as dt
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ner_rules import tag  # noqa: E402
from text_norm import normalize_text  # noqa: E402

ABBR = {  # viet tat thuong gap -> day du (khop ca tu, khong phan biet hoa thuong)
    "dlcn": "dữ liệu cá nhân", "bvdlcn": "bảo vệ dữ liệu cá nhân", "anm": "an ninh mạng",
    "nđ": "nghị định", "nđ-cp": "nghị định", "cccd": "căn cước công dân", "cty": "công ty", "dn": "doanh nghiệp",
}
DOC_HINTS = [  # (bieu thuc, doc_id) - du 12 van ban cua corpus-v1.0 + van ban cu hay bi hoi (RQ4). Thu tu quan trong.
    (r"luật (bảo vệ dữ liệu cá nhân|bvdlcn)|luật (số )?91", "L91_2025"),
    (r"luật an ninh mạng (năm )?2018|luật (số )?24/2018", "L24_2018"),
    (r"luật an toàn thông tin mạng|luật (số )?86/2015", "L86_2015"),
    (r"luật an ninh mạng|luật (số )?116", "L116_2025"),
    (r"nghị định (số )?13(/2023)?\b|nđ 13\b", "ND13_2023"),
    (r"nghị định (số )?356|nđ 356", "ND356_2025"),
    (r"nghị định (số )?330|nđ 330", "ND330_2026"),
    (r"nghị định (số )?333|nđ 333", "ND333_2026"),
    (r"nghị định (số )?331|nđ 331", "ND331_2026"),
    (r"nghị định (số )?332|nđ 332", "ND332_2026"),
    (r"nghị định (số )?329|nđ 329", "ND329_2026"),
    (r"nghị định (số )?341|nđ 341", "ND341_2026"),
    (r"nghị định (số )?343|nđ 343", "ND343_2026"),
    (r"nghị định (số )?142(/2016)?\b|nđ 142\b", "ND142_2016"),
    (r"nghị định (số )?327|nđ 327", "ND327_2026"),
    (r"thông tư (số )?47|tt 47", "TT47_2026"),
]
QTYPE_RULES = [  # thu tu quan trong: luat dau tien khop se thang
    ("hieu_luc", r"hiệu lực|có còn áp dụng|bắt đầu áp dụng|từ khi nào|từ ngày nào|còn hiệu lực"),
    ("thoi_han_con_so", r"bao lâu|trong vòng|thời hạn|(mấy|bao nhiêu) (ngày|giờ|tháng|năm|lần|phần trăm)|tối thiểu|tối đa|bao nhiêu tiền"),
    ("che_tai", r"phạt|xử phạt|chế tài|bị xử lý"),
    ("so_sanh", r"khác nhau|khác gì|so với|phân biệt"),
    ("dinh_nghia", r"là gì|thế nào là|được gọi là|định nghĩa|còn là .* nữa không"),
    ("hanh_vi_cam", r"bị cấm|có được .* không|được phép .* không|có vi phạm"),
    ("dieu_kien", r"trường hợp nào|khi nào|nếu .* thì|có cần .* không|có bị coi"),
    ("quyen_nghia_vu", r"có quyền|phải làm gì|nghĩa vụ|trách nhiệm|có phải .* không|có được"),
]


def expand_abbr(s):
    def rep(m):
        return ABBR.get(m.group(0).lower(), m.group(0))
    return re.sub(r"(?i)\b(" + "|".join(re.escape(k) for k in ABBR) + r")\b", rep, s)


def explicit_refs(s, doc_default="L91_2025"):
    """'khoản 1 Điều 23' -> L91_2025.D23.K1 (van ban mac dinh neu khong noi ro)."""
    out = []
    for m in re.finditer(r"(?:điểm\s+([a-zđ])\s+)?(?:khoản\s+(\d+)\s+)?điều\s+(\d+)", s.lower()):
        p, k, d = m.groups()
        uid = f"{doc_default}.D{d}" + (f".K{k}" if k else "") + (f".P{'dd' if p == 'đ' else p}" if p and k else "")
        out.append(uid)
    return out


def as_of_date(s, today=None):
    today = today or dt.date.today()
    s = s.lower()
    m = re.search(r"(?:ngày\s+)?(\d{1,2})[/-](\d{1,2})[/-](\d{4})", s)
    if m:
        d, mo, y = map(int, m.groups())
        return dt.date(y, mo, d).isoformat()
    m = re.search(r"năm\s+(\d{4})", s)
    if m and not re.search(r"\d+\s+năm\s+\d{4}", s):
        y = int(m.group(1))
        return dt.date(y, 12, 31).isoformat() if y < today.year else today.isoformat() if y == today.year else dt.date(y, 1, 1).isoformat()
    return today.isoformat()


def no_diacritics(s):
    letters = [c for c in s if c.isalpha()]
    marked = [c for c in letters if unicodedata.normalize("NFD", c) != c or c in "đĐ"]
    return len(letters) >= 15 and len(marked) / len(letters) < 0.05


def classify(s):
    low = s.lower()
    for t, pat in QTYPE_RULES:
        if re.search(pat, low):
            return t
    return "khac"


def analyze(question, today=None, doc_default="L91_2025"):
    q = normalize_text(question)
    qx = expand_abbr(q)
    doc_hint = next((d for pat, d in DOC_HINTS if re.search(pat, qx.lower())), None)
    return {
        "question": question, "text_norm": qx,
        "refs": explicit_refs(qx, doc_hint or doc_default),
        "doc_hint": doc_hint,
        "entities": [{"label": e["label"], "text": e["text"], "canon": e["canon"]} for e in tag(qx, mode="cau_hoi")],
        "as_of": as_of_date(qx, today), "qtype": classify(qx), "no_diacritics": no_diacritics(question),
    }


if __name__ == "__main__":
    import json
    for s in sys.argv[1:]:
        print(json.dumps(analyze(s), ensure_ascii=False, indent=1))
