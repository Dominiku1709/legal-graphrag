# -*- coding: utf-8 -*-
"""
ner_rules.py - Gan nhan thuc the bang tu dien + bieu thuc chinh quy (Chuong 11).
5 nhan: CHU_THE, CO_QUAN, KHAI_NIEM, THOI_HAN, MUC_PHAT. Nhan phang, khong long nhau, uu tien cum dai nhat.
Chay: python src/ner_rules.py        -> data/ner/silver.jsonl (moi dong 1 don vi + danh sach thuc the)
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from text_norm import normalize_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]

# ten_chuan -> (nhan, [cac cach viet khac])
GAZETTEER = {
    "bên kiểm soát và xử lý dữ liệu cá nhân": ("CHU_THE", []),
    "bên kiểm soát dữ liệu cá nhân": ("CHU_THE", []),
    "bên xử lý dữ liệu cá nhân": ("CHU_THE", []),
    "bên thứ ba": ("CHU_THE", []),
    "chủ thể dữ liệu cá nhân": ("CHU_THE", []),
    "doanh nghiệp nhỏ": ("CHU_THE", []),
    "doanh nghiệp khởi nghiệp": ("CHU_THE", []),
    "doanh nghiệp siêu nhỏ": ("CHU_THE", []),
    "hộ kinh doanh": ("CHU_THE", []),
    "người lao động": ("CHU_THE", []),
    "trẻ em": ("CHU_THE", []),
    "cơ quan chuyên trách bảo vệ dữ liệu cá nhân": ("CO_QUAN", []),
    "chính phủ": ("CO_QUAN", []),
    "bộ công an": ("CO_QUAN", []),
    "bộ quốc phòng": ("CO_QUAN", []),
    "quốc hội": ("CO_QUAN", []),
    "cơ quan nhà nước có thẩm quyền": ("CO_QUAN", []),
    "dữ liệu cá nhân nhạy cảm": ("KHAI_NIEM", []),
    "dữ liệu cá nhân cơ bản": ("KHAI_NIEM", []),
    "khử nhận dạng dữ liệu cá nhân": ("KHAI_NIEM", ["khử nhận dạng"]),
    "đánh giá tác động xử lý dữ liệu cá nhân": ("KHAI_NIEM", []),
    "chuyển dữ liệu cá nhân xuyên biên giới": ("KHAI_NIEM", []),
    "dữ liệu sinh trắc học": ("KHAI_NIEM", []),
    "dữ liệu vị trí": ("KHAI_NIEM", []),
    "mã hóa dữ liệu cá nhân": ("KHAI_NIEM", ["mã hóa"]),
    "sự đồng ý": ("KHAI_NIEM", []),
}
# "dữ liệu cá nhân", "xử lý dữ liệu cá nhân" co mat o hau het moi khoan -> KHONG gan nhan (khong phan biet duoc gi)

REGEX = [
    ("THOI_HAN", re.compile(r"\b\d+\s+(?:giờ|ngày làm việc|ngày|tháng|năm)\b(?!\s*\d)")),
    ("MUC_PHAT", re.compile(r"\b\d+\s*tỷ đồng|\b\d+\s+lần khoản thu|\b\d+(?:[.,]\d+)?%\s*doanh thu|một phần hai")),
]


# Cach noi thuong gap trong CAU HOI nguoi dung -> ten chuan (chi dung khi mode="cau_hoi")
ALIAS_CAU_HOI = [
    ("CHU_THE", r"bên kiểm soát dữ liệu(?! cá nhân)", "bên kiểm soát dữ liệu cá nhân"),
    ("CHU_THE", r"bên xử lý dữ liệu(?! cá nhân)", "bên xử lý dữ liệu cá nhân"),
    ("CHU_THE", r"công ty khởi nghiệp|startup", "doanh nghiệp khởi nghiệp"),
    ("CHU_THE", r"công ty|doanh nghiệp|ngân hàng|mạng xã hội|nhà mạng", "tổ chức"),
    ("CHU_THE", r"(?<!thông tin )(?<!dữ liệu )\bcá nhân\b(?! dữ liệu)", "cá nhân"),
    ("CO_QUAN", r"cơ quan nhà nước", "cơ quan nhà nước"),
    ("KHAI_NIEM", r"chuyển dữ liệu(?: \w+){0,2} ra nước ngoài", "chuyển dữ liệu cá nhân xuyên biên giới"),
    ("KHAI_NIEM", r"đánh giá tác động xử lý dữ liệu(?! cá nhân)", "đánh giá tác động xử lý dữ liệu cá nhân"),
    ("KHAI_NIEM", r"(?<!sự )\bđồng ý\b|xin phép", "sự đồng ý"),
]


def _word_ok(text, s, e):
    before = text[s - 1] if s > 0 else " "
    after = text[e] if e < len(text) else " "
    return not before.isalnum() and not after.isalnum()


def tag(text, mode="van_ban"):
    """Tra ve danh sach {start, end, label, text, canon}; vi tri tinh tren chuoi da normalize_text.
    mode="cau_hoi" bat them cach noi thuong cua nguoi dung (ALIAS_CAU_HOI)."""
    low = text.lower()
    cands = []
    if mode == "cau_hoi":
        for label, pat, canon in ALIAS_CAU_HOI:
            for m in re.finditer(pat, low):
                cands.append((m.start(), m.end(), label, canon))
    for canon, (label, aliases) in GAZETTEER.items():
        for form in [canon] + aliases:
            for m in re.finditer(re.escape(form), low):
                if _word_ok(low, m.start(), m.end()):
                    cands.append((m.start(), m.end(), label, canon))
    for label, rx in REGEX:
        for m in rx.finditer(text):
            cands.append((m.start(), m.end(), label, m.group(0)))
    cands.sort(key=lambda c: (c[0], -(c[1] - c[0])))
    out, last_end = [], -1
    for s, e, label, canon in cands:          # tham lam: cum dai nhat, khong chong lan
        if s >= last_end:
            out.append({"start": s, "end": e, "label": label, "text": text[s:e], "canon": canon})
            last_end = e
    return out


def main():
    units = [json.loads(x) for x in (ROOT / "data" / "corpus" / "units.jsonl").read_text(encoding="utf-8").splitlines()]
    out_dir = ROOT / "data" / "ner"
    out_dir.mkdir(parents=True, exist_ok=True)
    cnt, n_units = Counter(), 0
    with open(out_dir / "silver.jsonl", "w", encoding="utf-8") as f:
        for u in units:
            if not u["text"]:
                continue
            text = normalize_text(u["text"])
            ents = tag(text)
            cnt.update(e["label"] for e in ents)
            n_units += bool(ents)
            f.write(json.dumps({"id": u["id"], "text": text, "entities": ents}, ensure_ascii=False) + "\n")
    print(f"Don vi co it nhat 1 thuc the: {n_units}")
    print("Theo nhan:", dict(cnt))


if __name__ == "__main__":
    main()
