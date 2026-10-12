# -*- coding: utf-8 -*-
"""
sinh_cau_hoi_train.py - Buoc 3 cua fine-tune: cho LLM sinh cau hoi cho TUNG doan luat (4.056 passage) de lam du lieu TRAIN.
Moi doan -> SO_CAU cau hoi kieu nguoi dung that hoi. Cau hoi + doan sinh ra no = mot cap (cau hoi, doan dung).
Day la du lieu HUAN LUYEN, khong phai bo danh gia; khong can duyet tung cau, chi loc tu dong (tao_cap_train.py)
va nguoi xem nhanh mot mau ngau nhien.

Backend (--backend):
  transformers : chay LLM tren GPU (Kaggle T4). Mac dinh Qwen/Qwen3-4B-Instruct-2507, fp16.
  ollama       : goi Ollama tren may (http://localhost:11434). Chay duoc tren CPU nhung CHAM (uoc vai giay/doan tro len).
  dummy        : sinh cau gia, chi de thu xem pipeline chay thong (KHONG dung de train that).
Chay tiep duoc: doan nao da co trong file ra thi bo qua (tat may giua chung khong mat cong).

Vi du:
  python finetune/sinh_cau_hoi_train.py --backend transformers --model Qwen/Qwen3-4B-Instruct-2507 --batch 16
  python finetune/sinh_cau_hoi_train.py --backend ollama --model qwen3.5:4b --gioi_han 50      # thu 50 doan
-> finetune/du_lieu_train/cau_hoi_sinh.jsonl  (moi dong: {"pid", "cau_hoi", "model", "lan"})
"""
import argparse
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from passages import build_passages, load_units  # noqa: E402

OUT = ROOT / "finetune" / "du_lieu_train" / "cau_hoi_sinh.jsonl"

HE_THONG = ("Bạn giúp xây dựng dữ liệu huấn luyện cho hệ thống tra cứu pháp luật Việt Nam. "
            "Bạn chỉ trả về JSON, không giải thích.")
MAU = """Dưới đây là một đoạn trong văn bản pháp luật Việt Nam.

ĐOẠN LUẬT:
{doan}
{them}
Hãy viết {n} câu hỏi khác nhau mà một người dân hoặc nhân viên doanh nghiệp có thể gõ vào ô tìm kiếm, sao cho ĐOẠN LUẬT trên trả lời được câu hỏi đó.
Yêu cầu:
- Viết bằng lời thường, như người không học luật; ưu tiên tình huống cụ thể ("Công ty tôi...", "Nếu tôi...").
- KHÔNG nêu số Điều, số khoản, số điểm, số hiệu hay tên đầy đủ của văn bản.
- KHÔNG chép nguyên câu của đoạn luật; dùng từ ngữ khác.
- Mỗi câu chỉ hỏi một ý, dài 8–35 từ.
- Các câu hỏi phải khác nhau về cách hỏi.
Trả về đúng dạng: {{"cau_hoi": ["...", "..."]}}"""
THEM_CON = "\nCÁC Ý BÊN DƯỚI (chỉ để hiểu ngữ cảnh; câu hỏi phải hỏi về nội dung chung của ĐOẠN LUẬT):\n{con}\n"


def tao_prompt(p, con_text, n):
    them = THEM_CON.format(con=con_text[:700]) if con_text else ""
    return MAU.format(doan=p["text"], them=them, n=n)


def tach_cau_hoi(raw, n):
    raw = re.sub(r"<think>.*?</think>", "", raw or "", flags=re.S).strip()
    m = re.search(r"\{.*\}", raw, flags=re.S)
    if m:
        try:
            qs = json.loads(m.group(0)).get("cau_hoi", [])
            return [str(q).strip() for q in qs if str(q).strip()][:n]
        except (json.JSONDecodeError, AttributeError):
            pass
    qs = re.findall(r'"([^"]{10,300}\?)"', raw) or [x.strip(" -*0123456789.") for x in raw.splitlines() if x.strip().endswith("?")]
    return qs[:n]


class Dummy:
    name = "dummy"

    def __call__(self, prompts):
        out = []
        for pr in prompts:
            doan = pr.split("ĐOẠN LUẬT:\n", 1)[1].split("\n", 1)[0]
            noi = doan.split(":", 1)[-1].split()
            out.append(json.dumps({"cau_hoi": [" ".join(noi[:12]) + " là gì?", "Quy định về " + " ".join(noi[3:12]) + " thế nào?"]},
                                  ensure_ascii=False))
        return out


class Ollama:
    def __init__(self, model, url="http://localhost:11434"):
        self.name, self.url = model, url

    def __call__(self, prompts):
        import urllib.request
        out = []
        for pr in prompts:
            body = json.dumps({"model": self.name, "stream": False, "format": "json", "think": False,
                               "options": {"temperature": 0.7, "num_predict": 300},
                               "messages": [{"role": "system", "content": HE_THONG}, {"role": "user", "content": pr}]}).encode()
            req = urllib.request.Request(self.url + "/api/chat", data=body, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=600) as r:
                out.append(json.loads(r.read())["message"]["content"])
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
        self.m = AutoModelForCausalLM.from_pretrained(model, torch_dtype=getattr(torch, dtype), device_map="auto")
        self.m.eval()

    def __call__(self, prompts):
        texts = []
        for pr in prompts:
            msg = [{"role": "system", "content": HE_THONG}, {"role": "user", "content": pr}]
            try:
                texts.append(self.tok.apply_chat_template(msg, tokenize=False, add_generation_prompt=True, enable_thinking=False))
            except TypeError:
                texts.append(self.tok.apply_chat_template(msg, tokenize=False, add_generation_prompt=True))
        enc = self.tok(texts, return_tensors="pt", padding=True).to(self.m.device)
        with self.torch.no_grad():
            gen = self.m.generate(**enc, max_new_tokens=300, do_sample=True, temperature=0.7, top_p=0.9,
                                  pad_token_id=self.tok.pad_token_id)
        return self.tok.batch_decode(gen[:, enc["input_ids"].shape[1]:], skip_special_tokens=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", choices=["transformers", "ollama", "dummy"], required=True)
    ap.add_argument("--model", default="Qwen/Qwen3-4B-Instruct-2507")
    ap.add_argument("--dtype", default="float16", help="float16 cho GPU T4 (T4 khong ho tro bfloat16)")
    ap.add_argument("--so_cau", type=int, default=2, help="so cau hoi cho moi doan")
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--gioi_han", type=int, default=0, help="chi lam N doan dau (de thu); 0 = tat ca")
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--lan", type=int, default=1, help="danh so lan sinh, de sinh them ma khong ghi de")
    a = ap.parse_args()
    units = load_units()
    P = build_passages(units)
    by_id = {u["id"]: u for u in units}
    kids = {}
    for u in units:
        kids.setdefault(u["parent_id"], []).append(u)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    xong = set()
    if out.exists():
        for x in out.read_text(encoding="utf-8").splitlines():
            d = json.loads(x)
            if d.get("lan", 1) == a.lan:
                xong.add(d["pid"])
    viec = [p for p in P if p["id"] not in xong]
    if a.gioi_han:
        viec = viec[:a.gioi_han]
    llm = {"dummy": Dummy, "ollama": lambda: Ollama(a.model), "transformers": lambda: HF(a.model, a.dtype)}[a.backend]()
    print(f"{len(P)} doan, da xong {len(xong)}, con {len(viec)}; backend {a.backend} ({llm.name})", flush=True)
    t0, n_ok, n_rong = time.time(), 0, 0
    with open(out, "a", encoding="utf-8") as f:
        for i in range(0, len(viec), a.batch):
            lo = viec[i:i + a.batch]
            prompts = []
            for p in lo:
                u = by_id[p["id"]]
                con = " ".join(k["text"] for k in sorted(kids.get(u["id"], []), key=lambda k: k["order"]) if k["text"])
                prompts.append(tao_prompt(p, con, a.so_cau))
            for p, raw in zip(lo, llm(prompts)):
                qs = tach_cau_hoi(raw, a.so_cau)
                if not qs:
                    n_rong += 1
                for q in qs:
                    f.write(json.dumps({"pid": p["id"], "cau_hoi": q, "model": llm.name, "lan": a.lan}, ensure_ascii=False) + "\n")
                    n_ok += 1
                if not qs:   # van ghi dong rong de lan sau khong lam lai doan nay
                    f.write(json.dumps({"pid": p["id"], "cau_hoi": "", "model": llm.name, "lan": a.lan}, ensure_ascii=False) + "\n")
            f.flush()
            done = i + len(lo)
            dt = time.time() - t0
            print(f"  {done}/{len(viec)} doan, {n_ok} cau, {n_rong} doan khong ra cau; "
                  f"con khoang {dt / done * (len(viec) - done) / 60:.0f} phut", flush=True)
    print(f"Xong: {n_ok} cau hoi -> {out}")


if __name__ == "__main__":
    main()
