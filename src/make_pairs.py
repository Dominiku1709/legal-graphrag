# -*- coding: utf-8 -*-
"""
make_pairs.py - Sinh cap (cau hoi, doan dung) de huan luyen retriever (Chuong 14).
  --nguon mau  : sinh bang MAU CAU tu cau truc van ban (dinh nghia, cau dan + diem). Khong can API.
  --nguon llm  : nho LLM viet cau hoi kieu nguoi dung cho tung don vi.
Dau ra: data/train/pairs_<nguon>.jsonl, moi dong {query, pos, nguon, meta}

Ban goc: tai lieu Chuong 14 (giu nguyen template_pairs, PROMPT, dinh dang dau ra). THICH NGHI cho du an (09-10/10/2026):
  [T1] --backend: anthropic (mac dinh cua chuong, can ANTHROPIC_API_KEY) | transformers (LLM mo, chay GPU Kaggle,
       mac dinh Qwen/Qwen3-4B-Instruct-2507) | mock (gia lap, nhu --mock cua chuong). Chuong 14.3 cho phep doi mo hinh,
       "mien ghi ro trong bao cao" -> meta.model ghi ten mo hinh.
  [T2] Chay tiep duoc: ghi tung lo vao file, passage da xong thi bo qua (sinh 4.056 passage mat vai gio).
  [C1] CAI TIEN prompt (--prompt goc de dung nguyen prompt cua chuong): them 2 cau cam hoi xin loi khuyen / hoi xu phat
       khi doan khong noi, va cach hoi doan dinh nghia. Ly do: chay thu 20 passage ngay 10/10 co 3/10 cau loi kieu nay.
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
            # [T3] Nhiem vu 14.2 cua chuong: "sua cac mau cho cau sai ngu phap". Them 10/10/2026:
            #   cau dan muc phat ("Phat tien tu X dong den Y dong doi voi hanh vi sau") -> "Nhung hanh vi nao bi phat tien tu X den Y?"
            #   bo duoi "(cac/mot trong cac ...) sau"; bo cau dan dai hon 35 tu (khong giong nguoi hoi).
            mp = re.match(r"Phạt tiền (từ [\d.]+ đồng đến [\d.]+ đồng)", lead)
            if mp:
                q = f"Những hành vi nào bị phạt tiền {mp.group(1)}?"
            elif lead.startswith("Phạt cảnh cáo"):
                q = "Những hành vi nào bị phạt cảnh cáo?"
            else:
                lead = re.sub(r"\s+(sau|sau đây)$", "", lead).rstrip(" ,;")
                q = None if len(lead.split()) > 35 else f"{lead} gồm những gì?"
            if q:
                out.append({"query": q, "pos": u["id"], "nguon": "mau_cau_dan"})
        # (3) Ten Dieu -> cac khoan cua Dieu do (Dieu ngan, khong qua 3 khoan, de tranh cau hoi qua rong)
        if u["level"] == "khoan" and parent.get("level") == "dieu":
            sib = [x for x in units if x["parent_id"] == parent["id"] and x["level"] == "khoan"]
            if len(sib) <= 3 and parent.get("heading"):
                out.append({"query": f"Pháp luật quy định thế nào về {parent['heading'][0].lower() + parent['heading'][1:]}?",
                            "pos": u["id"], "nguon": "mau_ten_dieu"})
    # [C2] CAI TIEN 10/10/2026: bo cau hoi mau co dap an nam o NHIEU Dieu khac nhau (vd "Bien phap khac phuc hau qua
    # gom nhung gi?" khop 163 diem o hang chuc Dieu cua ND 330): cau hoi qua chung, khong co dap an xac dinh.
    dieu = {}
    for p in out:
        dieu.setdefault(p["query"], set()).add(".".join(p["pos"].split(".")[:2]))
    return [p for p in out if len(dieu[p["query"]]) == 1]


PROMPT = """Bạn giúp tạo dữ liệu huấn luyện cho hệ thống tra cứu pháp luật.
Dưới đây là MỘT đoạn văn bản luật. Hãy viết {n} câu hỏi mà một người dân hoặc nhân viên công ty
(không biết số Điều, không dùng thuật ngữ luật) có thể hỏi, và đoạn này trả lời được.
Yêu cầu: tiếng Việt tự nhiên; mỗi câu hỏi khác nhau về cách diễn đạt; KHÔNG chép nguyên cụm dài của đoạn luật;
KHÔNG nhắc số Điều, khoản; không hỏi điều đoạn luật không nói.{them}
Chỉ trả về JSON dạng: {{"cau_hoi": ["...", "..."]}}

ĐOẠN LUẬT:
{text}"""
THEM_C1 = ("\nKhông hỏi xin lời khuyên (\"nên làm gì\", \"phải làm sao\"); không hỏi về xử phạt, trách nhiệm hay hậu quả "
           "nếu đoạn luật không nói tới. Nếu đoạn luật là một định nghĩa (\"X là ...\"), hỏi kiểu \"X là gì\" hoặc "
           "\"tình huống cụ thể này có được coi là X không\".")


def doc_json(raw, n):
    raw = re.sub(r"<think>.*?</think>", "", raw or "", flags=re.S)
    raw = re.sub(r"```(json)?", "", raw).strip()
    m = re.search(r"\{.*\}", raw, flags=re.S)
    return [str(q).strip() for q in json.loads(m.group(0) if m else raw)["cau_hoi"] if str(q).strip()][:n]


class Anthropic:
    def __init__(self, model):
        import anthropic
        self.name, self.c = model, anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    def __call__(self, prompts):
        out = []
        for pr in prompts:
            msg = self.c.messages.create(model=self.name, max_tokens=500, temperature=0.8,
                                         messages=[{"role": "user", "content": pr}])
            out.append("".join(b.text for b in msg.content if b.type == "text"))
            time.sleep(0.2)
        return out


class HF:
    def __init__(self, model, dtype="float16"):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        self.name, self.torch = model, torch
        self.tok = AutoTokenizer.from_pretrained(model)
        self.tok.padding_side = "left"
        if self.tok.pad_token is None:
            self.tok.pad_token = self.tok.eos_token
        self.m = AutoModelForCausalLM.from_pretrained(model, torch_dtype=getattr(torch, dtype), device_map="auto").eval()

    def __call__(self, prompts):
        texts = []
        for pr in prompts:
            msg = [{"role": "user", "content": pr}]
            try:
                texts.append(self.tok.apply_chat_template(msg, tokenize=False, add_generation_prompt=True, enable_thinking=False))
            except TypeError:
                texts.append(self.tok.apply_chat_template(msg, tokenize=False, add_generation_prompt=True))
        enc = self.tok(texts, return_tensors="pt", padding=True).to(self.m.device)
        with self.torch.no_grad():   # temperature 0.8 nhu ban goc cua chuong
            gen = self.m.generate(**enc, max_new_tokens=500, do_sample=True, temperature=0.8, top_p=0.95,
                                  pad_token_id=self.tok.pad_token_id)
        return self.tok.batch_decode(gen[:, enc["input_ids"].shape[1]:], skip_special_tokens=True)


class Mock:
    name = "mock"

    def __init__(self, n):
        self.n = n

    def __call__(self, prompts):
        return [json.dumps({"cau_hoi": [f"[gia lap] cau hoi {i + 1} so {k}" for i in range(self.n)]}) for k in range(len(prompts))]


def llm_pairs(passages, out_path, n=3, backend="anthropic", model="claude-haiku-4-5-20251001", limit=None,
              batch=16, prompt_goc=False, dtype="float16"):
    """Ghi dan vao out_path (chay tiep duoc). Tra ve tong so cap trong file."""
    done = set()
    if out_path.exists():
        done = {json.loads(x)["pos"] for x in out_path.read_text(encoding="utf-8").splitlines() if x.strip()}
        done |= {x.strip() for x in (out_path.with_suffix(".bo_qua.txt").read_text(encoding="utf-8").split()
                                     if out_path.with_suffix(".bo_qua.txt").exists() else [])}
    todo = [p for p in passages if p["id"] not in done][:limit]
    llm = {"anthropic": lambda: Anthropic(model), "transformers": lambda: HF(model, dtype), "mock": lambda: Mock(n)}[backend]()
    print(f"{len(passages)} passage, da xong {len(done)}, lan nay {len(todo)}; backend {backend} ({llm.name})", flush=True)
    them = "" if prompt_goc else THEM_C1
    t0, n_pair = time.time(), 0
    with open(out_path, "a", encoding="utf-8") as f, open(out_path.with_suffix(".bo_qua.txt"), "a", encoding="utf-8") as fb:
        for i in range(0, len(todo), batch):
            lo = todo[i:i + batch]
            raws = llm([PROMPT.format(n=n, text=p["text"], them=them) for p in lo])
            for p, raw in zip(lo, raws):
                try:
                    qs = doc_json(raw, n)
                except Exception:
                    print("[BO QUA] khong doc duoc JSON cho", p["id"])
                    fb.write(p["id"] + "\n")
                    continue
                for q in qs:
                    f.write(json.dumps({"query": q, "pos": p["id"], "nguon": "llm",
                                        "meta": {"model": llm.name, "prompt": "goc" if prompt_goc else "C1"}},
                                       ensure_ascii=False) + "\n")
                    n_pair += 1
            f.flush()
            fb.flush()
            k = i + len(lo)
            print(f"  {k}/{len(todo)} passage, +{n_pair} cap; con khoang {(time.time() - t0) / k * (len(todo) - k) / 60:.0f} phut",
                  flush=True)
    return sum(1 for _ in open(out_path, encoding="utf-8"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--nguon", choices=["mau", "llm"], required=True)
    ap.add_argument("--mock", action="store_true", help="nhu ban goc: = --backend mock")
    ap.add_argument("--backend", choices=["anthropic", "transformers", "mock"], default="anthropic")
    ap.add_argument("--model", default=None, help="mac dinh: claude-haiku-4-5-20251001 (anthropic) / Qwen/Qwen3-4B-Instruct-2507 (transformers)")
    ap.add_argument("--n", type=int, default=3, help="so cau hoi moi passage (Chuong 14.3: 3)")
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--prompt_goc", action="store_true", help="dung NGUYEN prompt cua chuong (bo cai tien C1)")
    a = ap.parse_args()
    units = load_units()
    out_dir = ROOT / "data" / "train"
    out_dir.mkdir(parents=True, exist_ok=True)
    from collections import Counter
    if a.nguon == "mau":
        pairs = template_pairs(units)
        out = out_dir / "pairs_mau.jsonl"
        out.write_text("\n".join(json.dumps(p, ensure_ascii=False) for p in pairs) + "\n", encoding="utf-8")
        print(f"{len(pairs)} cap -> {out}", dict(Counter(p["nguon"] for p in pairs)))
    else:
        backend = "mock" if a.mock else a.backend
        model = a.model or {"anthropic": "claude-haiku-4-5-20251001", "transformers": "Qwen/Qwen3-4B-Instruct-2507"}.get(backend, "mock")
        out = out_dir / f"pairs_llm{'_mock' if backend == 'mock' else ''}.jsonl"
        tong = llm_pairs(build_passages(units), out, n=a.n, backend=backend, model=model, limit=a.limit,
                         batch=a.batch, prompt_goc=a.prompt_goc)
        print(f"{tong} cap trong {out}")
