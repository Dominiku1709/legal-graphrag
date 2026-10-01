# -*- coding: utf-8 -*-
"""
make_pairs.py - Sinh cap (cau hoi, doan dung) de huan luyen retriever (Chuong 14).
  --nguon mau  : sinh bang MAU CAU tu cau truc van ban (dinh nghia, cau dan + diem). Khong can API.
  --nguon llm  : nho LLM viet cau hoi kieu nguoi dung cho tung don vi (can ANTHROPIC_API_KEY). CHUA chay thu.
Dau ra: data/train/pairs_<nguon>.jsonl, moi dong {query, pos, nguon, meta}
"""
import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from passages import build_passages, load_units  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def template_pairs(units):
    by_id = {u["id"]: u for u in units}
    out = []
    for u in units:
        parent = by_id.get(u["parent_id"], {})
        # (1) Dinh nghia: "X là ..." trong Dieu "Giai thich tu ngu"
        if u["level"] == "khoan" and "Giải thích từ ngữ" in parent.get("heading", ""):
            m = re.match(r"^(.{3,80}?)\s+là\s+", u["text"])
            if m:
                t = m.group(1)
                for q in (f"{t} là gì?", f"Thế nào là {t[0].lower() + t[1:]}?"):
                    out.append({"query": q, "pos": u["id"], "nguon": "mau_dinh_nghia"})
        # (2) Cau dan cua khoan + diem: "Quyen cua chu the ... bao gom:" -> hoi, dap an la tung diem
        if u["level"] == "diem" and parent.get("lead"):
            lead = re.sub(r"\s*(bao gồm|gồm|như sau|sau đây)\s*:?\s*$", "", parent["lead"].rstrip(":").strip())
            out.append({"query": f"{lead} gồm những gì?", "pos": u["id"], "nguon": "mau_cau_dan"})
        # (3) Ten Dieu -> cac khoan cua Dieu do (Dieu ngan, khong qua 3 khoan, de tranh cau hoi qua rong)
        if u["level"] == "khoan" and parent.get("level") == "dieu":
            sib = [x for x in units if x["parent_id"] == parent["id"] and x["level"] == "khoan"]
            if len(sib) <= 3 and parent.get("heading"):
                out.append({"query": f"Pháp luật quy định thế nào về {parent['heading'][0].lower() + parent['heading'][1:]}?",
                            "pos": u["id"], "nguon": "mau_ten_dieu"})
    return out


PROMPT = """Bạn giúp tạo dữ liệu huấn luyện cho hệ thống tra cứu pháp luật.
Dưới đây là MỘT đoạn văn bản luật. Hãy viết {n} câu hỏi mà một người dân hoặc nhân viên công ty
(không biết số Điều, không dùng thuật ngữ luật) có thể hỏi, và đoạn này trả lời được.
Yêu cầu: tiếng Việt tự nhiên; mỗi câu hỏi khác nhau về cách diễn đạt; KHÔNG chép nguyên cụm dài của đoạn luật;
KHÔNG nhắc số Điều, khoản; không hỏi điều đoạn luật không nói.
Chỉ trả về JSON dạng: {{"cau_hoi": ["...", "..."]}}

ĐOẠN LUẬT:
{text}"""


def llm_pairs(passages, n=3, model="claude-haiku-4-5-20251001", mock=False, limit=None):
    out = []
    client = None
    if not mock:
        import anthropic
        client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    for p in passages[:limit]:
        if mock:
            qs = [f"[gia lap] cau hoi {i + 1} cho {p['id']}" for i in range(n)]
        else:
            msg = client.messages.create(model=model, max_tokens=500, temperature=0.8,
                                         messages=[{"role": "user", "content": PROMPT.format(n=n, text=p["text"])}])
            raw = "".join(b.text for b in msg.content if b.type == "text")
            raw = re.sub(r"```(json)?", "", raw).strip()
            try:
                qs = json.loads(raw)["cau_hoi"][:n]
            except Exception:
                print("[BO QUA] khong doc duoc JSON cho", p["id"])
                continue
            time.sleep(0.2)
        out += [{"query": q, "pos": p["id"], "nguon": "llm", "meta": {"model": "mock" if mock else model}} for q in qs]
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--nguon", choices=["mau", "llm"], required=True)
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    units = load_units()
    pairs = template_pairs(units) if a.nguon == "mau" else llm_pairs(build_passages(units), mock=a.mock, limit=a.limit)
    out = ROOT / "data" / "train" / f"pairs_{a.nguon}{'_mock' if a.mock else ''}.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(json.dumps(p, ensure_ascii=False) for p in pairs) + "\n", encoding="utf-8")
    from collections import Counter
    print(f"{len(pairs)} cap -> {out}", dict(Counter(p["nguon"] for p in pairs)))
