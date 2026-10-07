# -*- coding: utf-8 -*-
"""
tinh_token.py - TINH SO TOKEN TRUYEN DI cho LLM va cho PhoBERT, va CHI PHI theo tung mo hinh.

Do tren bo cau hoi thu (49 cau) va corpus-v1.0-rc6 (4.056 passage). Ba cau hinh prompt:
  B0  hoi thang LLM (khong truy hoi): SYSTEM_CLOSED (kem danh sach 12 van ban) + cau hoi
  B1  RAG chuan: SYSTEM + 5 passage BM25 dau + cau hoi                         (khong do thi, khong kiem tra)
  P   he de xuat: SYSTEM + 5 passage tang 1 + toi da 3 passage do thi (ghi ly do) + cau hoi + ngay ap dung
Dau ra uoc luong bang do dai DAP AN MAU (co trich ma) - gioi han cung max_tokens = 600.

Bo tach tu (dem bang thu_nghiem/token/dem_token.mjs, chay offline):
  o200k  = OpenAI GPT-4o/GPT-5.x ; qwen3 = Qwen3 ; llama3 = Llama 3.1 ; gemma3 = Gemma 3 (= bang tu vung Gemini 2.0+)
  cl100k = OpenAI the he cu, dung lam CAN TREN TAM cho Claude (Claude khong cong bo bo tach tu ->
           do that bang thu_nghiem/dem_token_claude.py, API count_tokens mien phi).
PhoBERT: khong tai duoc bo tach tu o day -> uoc luong khoang [so tu sau tach tu pyvi ; so am tiet + dau cau],
         do that tren Colab bang thu_nghiem/colab_dense.py --chi-dem-token.

Chay: (cd thu_nghiem/token && npm install)  ;  python thu_nghiem/tinh_token.py
  -> thu_nghiem/ket_qua/token.md, token_tung_cau.csv, prompts_mau.jsonl (prompt day du de dem lai bang API)
"""
import csv
from collections import Counter
import json
import statistics as st
import subprocess
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from answer_gen import build_prompt, build_prompt_closed  # noqa: E402
from citation_check import CITE  # noqa: E402
from evaluate_retrieval import load_qa  # noqa: E402
from graph_api import NxGraph  # noqa: E402
from graph_retrieval import build_context  # noqa: E402
from passages import build_passages, load_units  # noqa: E402
from query_preprocess import analyze  # noqa: E402
from retrievers import BM25Retriever  # noqa: E402

OUT = ROOT / "thu_nghiem" / "ket_qua"
TOK_DIR = ROOT / "thu_nghiem" / "token"
TOKS = ["o200k", "cl100k", "qwen3", "llama3", "gemma3"]
MAX_TOKENS = 600
AS_OF = "2026-10-03"

# Gia USD / 1 trieu token (dau vao, dau ra). Kiem lai truoc khi chay that - gia thay doi.
# nguon: [A] platform.claude.com/docs/en/about-claude/pricing (chinh thuc, xem 2026-10-03)
#        [G] benchlm.ai/google/api-pricing (ben thu ba, cap nhat 2026-10-01) ; [O] morphllm.com/openai-api-pricing
#        (ben thu ba, cap nhat 2026-08-21) -> DOI CHIEU lai voi ai.google.dev/gemini-api/docs/pricing, openai.com/api/pricing
MODELS = [
    # ten hien thi, ma goi (llm_backends), bo tach tu dung de dem, gia vao, gia ra, nguon gia, ghi chu bo tach tu
    ("Claude Sonnet 5", "anthropic:claude-sonnet-5", "cl100k", 2.00, 10.00, "A", "tạm tính, đo lại bằng count_tokens"),
    ("Claude Haiku 4.5", "anthropic:claude-haiku-4-5", "cl100k", 1.00, 5.00, "A", "tạm tính, đo lại bằng count_tokens"),
    ("Gemini 3 Flash", "gemini:gemini-3-flash", "gemma3", 0.50, 3.00, "G", "Gemma 3 dùng chung bảng từ vựng với Gemini"),
    ("Gemini 2.5 Flash", "gemini:gemini-2.5-flash", "gemma3", 0.30, 2.50, "G", "Gemma 3 dùng chung bảng từ vựng với Gemini"),
    ("GPT-5 mini", "openai:gpt-5-mini", "o200k", 0.25, 2.00, "O", "o200k_base"),
    ("Qwen3-8B (tự chạy, vLLM)", "vllm:Qwen/Qwen3-8B", "qwen3", 0.0, 0.0, "-", "bộ tách từ thật của Qwen3"),
]
N_TEST = 250            # quy mo bo test du kien (Chuong 8)
CONFIGS_RUN = ["B0", "B1", "P-đồ thị", "P"]   # 4 cau hinh goi LLM / 1 mo hinh (P-do thi = ablation e=0)
P_REGEN = 0.2           # ty le cau phai sinh lai (gia dinh; do that khi chay)


def count(items):
    """items: list (key, text) -> {key: {tok: n}}"""
    inp = "\n".join(json.dumps({"key": k, "text": t}, ensure_ascii=False) for k, t in items) + "\n"
    r = subprocess.run(["node", str(TOK_DIR / "dem_token.mjs")], input=inp, capture_output=True, text=True, check=True,
                       cwd=TOK_DIR)
    return {d.pop("key"): d for d in map(json.loads, r.stdout.splitlines())}


def phobert_est(texts):
    from pyvi import ViTokenizer
    import re
    lo, hi = [], []
    for t in texts:
        seg = ViTokenizer.tokenize(t)
        lo.append(len(seg.split()) + 2)                                   # + <s> </s>
        hi.append(len(re.findall(r"\w+|[^\w\s]", seg.replace("_", " "))) + 2)
    return lo, hi


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(round(q * (len(xs) - 1))))]


def stats(xs):
    return {"tb": st.mean(xs), "trung_vi": st.median(xs), "p95": pct(xs, 0.95), "max": max(xs), "min": min(xs)}


def main():
    qa = load_qa(ROOT / "data" / "qa" / "qa_thu.jsonl")
    units = load_units()
    P = build_passages(units)
    text = {p["id"]: p["text"] for p in P}
    ids, status = set(text), {p["id"]: p["status"] for p in P}
    docs = json.loads((ROOT / "data" / "corpus" / "documents.json").read_text(encoding="utf-8"))
    bm, g = BM25Retriever().index(P), NxGraph()

    items, prompts, rows = [], [], []
    for p in P:
        items.append(("p:" + p["id"], p["text"]))
    for q in qa:
        a = analyze(q["question"])
        s0, u0 = build_prompt_closed(a["text_norm"], docs, AS_OF)
        top5 = [{"id": d, "text": text[d]} for d, _ in bm.search(a["text_norm"], 5)]
        s1, u1 = build_prompt(a["text_norm"], top5)
        ctx = build_context(a["text_norm"], bm.search, g, ids, status, a["refs"], m=5, e=3, n_seed=3)
        ctx_ng = [c for c in ctx if c["nguon"] == "tang1"]
        sp, up = build_prompt(a["text_norm"], [{**c, "text": text[c["id"]]} for c in ctx], AS_OF)
        sn, un = build_prompt(a["text_norm"], [{**c, "text": text[c["id"]]} for c in ctx_ng], AS_OF)
        for cfg, s, u in (("B0", s0, u0), ("B1", s1, u1), ("P", sp, up), ("P-đồ thị", sn, un)):
            items += [(f"{q['qid']}|{cfg}|sys", s), (f"{q['qid']}|{cfg}|user", u)]
            prompts.append({"qid": q["qid"], "cau_hinh": cfg, "system": s, "user": u})
        items.append((f"{q['qid']}|ans", q["answer"]))
        items.append((f"{q['qid']}|q", q["question"]))
        rows.append({"qid": q["qid"], "n_ctx_P": len(ctx), "n_dothi": len(ctx) - len(ctx_ng),
                     "n_cite": len(CITE.findall(q["answer"]))})
    ids_cited = sorted({c for q in qa for c in CITE.findall(q["answer"])})
    items += [("cite:" + c, f"[{c}]") for c in ids_cited]
    print(f"Dem token cho {len(items)} doan van ban x {len(TOKS)} bo tach tu ...", flush=True)
    C = count(items)

    # ---- 1. passage
    md = ["# Số token truyền đi: LLM và PhoBERT", "",
          f"Đo ngày {AS_OF} trên corpus-v1.0-rc6 ({len(P):,} passage) và bộ câu hỏi thử ({len(qa)} câu). "
          "Số token là token **nội dung** (chưa cộng khung hội thoại của từng nhà cung cấp, thường thêm khoảng 10–30 token/lượt). "
          "Mã nguồn: `thu_nghiem/tinh_token.py`; bảng từng câu: `token_tung_cau.csv`.", "",
          "> Bộ câu hỏi thử chưa được duyệt; con số token ít phụ thuộc vào chất lượng câu hỏi nên dùng được để ước lượng "
          "ngân sách, nhưng cần đo lại trên bộ test chính thức.", "",
          "> Quy ước số trong file này (máy in ra): dấu phẩy ngăn cách hàng nghìn, dấu chấm thập phân — `1,031` là một nghìn "
          "không trăm ba mươi mốt, `0.5` là một nửa.", "",
          "## 1. Một passage dài bao nhiêu token", "",
          "Passage = `text_with_context` (đường dẫn Văn bản > Điều > Khoản > Điểm + nội dung), là đúng chuỗi được đưa vào prompt.", "",
          "| Bộ tách từ | Dùng cho | TB | Trung vị | P95 | Max |", "|---|---|---|---|---|---|"]
    use = {"o200k": "GPT-4o / GPT-5.x", "cl100k": "OpenAI cũ; tạm cho Claude", "qwen3": "Qwen3", "llama3": "Llama 3.1",
           "gemma3": "Gemma 3 ≈ Gemini"}
    for t in TOKS:
        s = stats([C["p:" + p["id"]][t] for p in P])
        md.append(f"| {t} | {use[t]} | {s['tb']:.0f} | {s['trung_vi']:.0f} | {s['p95']} | {s['max']:,} |")
    lo, hi = phobert_est([p["text"] for p in P])
    slo, shi = stats(lo), stats(hi)
    over_lo = sum(x > 256 for x in lo) / len(lo)
    over_hi = sum(x > 256 for x in hi) / len(hi)
    md += ["", "### PhoBERT (bi-encoder / re-ranker, giới hạn 256 token gồm `<s>` `</s>`)", "",
           "PhoBERT nhận văn bản đã tách từ; bộ tách từ BPE của PhoBERT không tải được trong môi trường này nên ước lượng bằng "
           "khoảng [số từ sau tách từ pyvi ; số âm tiết + dấu câu], cả hai đã cộng 2 token đặc biệt.", "",
           "| Ước lượng | TB | Trung vị | P95 | Max | Passage > 256 token (bị cắt) |", "|---|---|---|---|---|---|",
           f"| Thấp (từ) | {slo['tb']:.0f} | {slo['trung_vi']:.0f} | {slo['p95']} | {slo['max']:,} | {over_lo:.1%} |",
           f"| Cao (âm tiết) | {shi['tb']:.0f} | {shi['trung_vi']:.0f} | {shi['p95']} | {shi['max']:,} | {over_hi:.1%} |", "",
           f"Hệ quả cho phần của Minh: khoảng {over_lo:.1%}–{over_hi:.1%} passage dài hơn 256 token, phần đuôi sẽ bị cắt khi mã hoá. "
           "Theo ước lượng cao, các passage này thuộc: " + ", ".join(f"{d} {n}" for d, n in Counter(
               p["doc_id"] for p, x in zip(P, hi) if x > 256).most_common()) + ". Cách xử lý: (a) chấp nhận cắt vì phần đầu "
           "(đường dẫn + câu dẫn) mang nhiều tín hiệu nhất; (b) chia passage dài thành cửa sổ 256 token chồng 64 token, "
           "điểm của passage = max các cửa sổ. Số thật đo bằng `colab_dense.py --chi-dem-token`.", ""]
    long_ = sorted(P, key=lambda p: -C["p:" + p["id"]]["qwen3"])[:5]
    md += ["5 passage dài nhất (qwen3): " + ", ".join(f"`{p['id']}` ({C['p:' + p['id']]['qwen3']:,})" for p in long_), ""]

    # ---- 2. prompt
    md += ["## 2. Một lần gọi LLM truyền đi bao nhiêu token", "",
           "Đầu vào = system + user. Đầu ra ước lượng bằng độ dài đáp án mẫu (đã có mã trích dẫn); trần cứng `max_tokens = 600`.", ""]
    for r in rows:
        for cfg in ("B0", "B1", "P", "P-đồ thị"):
            for t in TOKS:
                r[f"{cfg}_{t}"] = C[f"{r['qid']}|{cfg}|sys"][t] + C[f"{r['qid']}|{cfg}|user"][t]
        for t in TOKS:
            r[f"ra_{t}"] = C[f"{r['qid']}|ans"][t]
            r[f"sys_P_{t}"] = C[f"{r['qid']}|P|sys"][t]
            r[f"sys_B0_{t}"] = C[f"{r['qid']}|B0|sys"][t]
            r[f"hoi_{t}"] = C[f"{r['qid']}|q"][t]
    md += ["| Thành phần (TB/câu) | " + " | ".join(TOKS) + " |", "|---|" + "---|" * len(TOKS)]
    md.append("| System prompt B1/P (5 quy tắc) | " + " | ".join(f"{rows[0][f'sys_P_{t}']}" for t in TOKS) + " |")
    md.append("| System prompt B0 (+ danh sách 12 văn bản) | " + " | ".join(f"{rows[0][f'sys_B0_{t}']}" for t in TOKS) + " |")
    md.append("| Câu hỏi | " + " | ".join(f"{st.mean(r[f'hoi_{t}'] for r in rows):.0f}" for t in TOKS) + " |")
    for cfg, ten in (("B0", "**Đầu vào B0** (hỏi thẳng)"), ("B1", "**Đầu vào B1** (RAG, 5 passage)"),
                     ("P-đồ thị", "Đầu vào P không đồ thị (5 passage + ngày)"), ("P", "**Đầu vào P** (5 + ≤3 passage + ngày)")):
        md.append(f"| {ten} | " + " | ".join(f"{st.mean(r[f'{cfg}_{t}'] for r in rows):,.0f}" for t in TOKS) + " |")
    md.append("| Đầu vào P – P95 | " + " | ".join(f"{pct([r[f'P_{t}'] for r in rows], .95):,}" for t in TOKS) + " |")
    md.append("| Đầu vào P – max | " + " | ".join(f"{max(r[f'P_{t}'] for r in rows):,}" for t in TOKS) + " |")
    md.append("| Đầu ra (đáp án mẫu) TB | " + " | ".join(f"{st.mean(r[f'ra_{t}'] for r in rows):.0f}" for t in TOKS) + " |")
    md.append("| Đầu ra – max | " + " | ".join(f"{max(r[f'ra_{t}'] for r in rows)}" for t in TOKS) + " |")
    cite_tok = {t: st.mean(C["cite:" + c][t] for c in ids_cited) for t in TOKS}
    md += ["", f"P đưa trung bình {st.mean(r['n_ctx_P'] for r in rows):.2f} passage/câu "
           f"({st.mean(r['n_dothi'] for r in rows):.2f} từ đồ thị). Mỗi mã trích dẫn như `[L91_2025.D23.K1]` tốn "
           + ", ".join(f"{cite_tok[t]:.1f} ({t})" for t in TOKS) +
           f" token; đáp án mẫu có trung bình {st.mean(r['n_cite'] for r in rows):.1f} mã.", "",
           "Nhận xét:",
           f"- Prompt dài nhất là {max(r[f'{c}_{t}'] for r in rows for c in ('B0', 'B1', 'P') for t in TOKS):,} token "
           "(đếm theo cl100k, bộ tốn nhất), rất xa cửa sổ ngữ cảnh của mọi mô hình đang xét (Qwen3-8B: 32K gốc; "
           "API thương mại: từ 128K trở lên). Không cần cắt ngữ cảnh.",
           "- Đầu ra thật của LLM thường dài hơn đáp án mẫu (đáp án mẫu viết gọn 1–2 câu, prompt cho phép tối đa 6 câu). "
           "Bảng chi phí bên dưới vì vậy có thêm kịch bản đầu ra 300 token/lần gọi.",
           "- Bộ tách từ ảnh hưởng mạnh tới tiếng Việt: cl100k tốn hơn o200k/qwen3/gemma3 khoảng 1,5 lần trên cùng văn bản. "
           "Vì vậy so chi phí giữa các mô hình phải dùng **số token theo bộ tách từ của chính mô hình đó**.",
           "- System prompt của B1/P chỉ khoảng 225–361 token, dưới ngưỡng tối thiểu để hưởng prompt caching "
           "(khoảng 1.024 token trở lên, tuỳ nhà cung cấp); chi phí chủ yếu nằm ở 5–8 passage thay đổi theo câu hỏi.", ""]

    # ---- 3. chi phi
    md += ["## 3. Chi phí ước tính", "",
           f"Giả định: mỗi lần gọi dùng số token đầu vào TB ở bảng trên, đầu ra = TB đáp án mẫu (chặn trên 600). "
           f"Cấu hình P có sinh lại cho khoảng {P_REGEN:.0%} câu không qua kiểm tra (đo thật khi chạy). "
           "Giá USD/1 triệu token, lấy ngày 2026-10-03; nguồn [A] chính thức, [G]/[O] trang tổng hợp bên thứ ba — "
           "**phải đối chiếu lại trang giá chính thức trước khi đưa vào báo cáo**.", "",
           "| Mô hình | Bộ tách từ dùng để đếm | Giá vào / ra | Nguồn | B0 / câu | B1 / câu | P / câu | 1.000 câu (P) | "
           f"1 lượt đánh giá ({N_TEST} câu × {len(CONFIGS_RUN)} cấu hình) | Như cột trước, đầu ra 300 token |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    cost_rows = []
    for name, mid, t, pin, pout, src, note in MODELS:
        ra = min(st.mean(r[f"ra_{t}"] for r in rows), MAX_TOKENS)

        def c(cfg, regen=0.0):
            vin = st.mean(r[f"{cfg}_{t}"] for r in rows)
            return (1 + regen) * (vin * pin + ra * pout) / 1e6
        b0, b1, p, pn = c("B0"), c("B1"), c("P", P_REGEN), c("P-đồ thị", P_REGEN)
        run = N_TEST * (b0 + b1 + p + pn)
        ra_save, ra = ra, 300
        run300 = N_TEST * (c("B0") + c("B1") + c("P", P_REGEN) + c("P-đồ thị", P_REGEN))
        ra = ra_save
        cost_rows.append((name, b0, b1, p, run, run300))
        if pin == 0:
            md.append(f"| {name} | {t} ({note}) | 0 (tự chạy) | {src} | — | — | — | — | chi phí = giờ GPU (xem dưới) | — |")
        else:
            md.append(f"| {name} | {t} ({note}) | ${pin:.2f} / ${pout:.2f} | {src} | ${b0:.5f} | ${b1:.5f} | ${p:.5f} | "
                      f"${p * 1000:.2f} | ${run:.2f} | ${run300:.2f} |")
    tong_vao = {t: N_TEST * sum(st.mean(r[f"{cfg}_{t}"] for r in rows) * (1 + (P_REGEN if cfg.startswith("P") else 0))
                                for cfg in CONFIGS_RUN) for t in ("o200k", "cl100k", "qwen3")}
    max_run = max(x[5] for x in cost_rows)
    md += ["", "Cách tính: chi phí/câu = (1 + tỷ lệ sinh lại) × (token vào × giá vào + token ra × giá ra) / 10⁶. "
           "Trần xấu nhất cho P (mọi câu đều sinh lại, đầu ra chạm 600 token) bằng khoảng 2–3 lần dòng P ở trên.",
           "", f"Tổng token đầu vào cho một lượt đánh giá ({N_TEST} câu × {len(CONFIGS_RUN)} cấu hình, một mô hình): khoảng "
           + ", ".join(f"{v / 1e6:.2f} triệu ({t})" for t, v in tong_vao.items()) + ".", "",
           f"Kết luận chi phí: cả {len(CONFIGS_RUN)} cấu hình × {N_TEST} câu với **một** mô hình API tốn tối đa khoảng "
           f"${max_run:.0f} (kịch bản đầu ra 300 token, mô hình đắt nhất trong bảng); chạy lặp 3 lần × 2 mô hình API vẫn dưới "
           f"${6 * max_run:.0f}. "
           "Chi phí không phải yếu tố quyết định chọn mô hình; yếu tố quyết định là chất lượng tiếng Việt, độ tuân thủ định dạng "
           "trích dẫn và khả năng tái lập (xem BAO_CAO_PHUONG_PHAP.md mục 5).", "",
           "Qwen3-8B tự chạy: không tốn tiền API; trọng số bf16 khoảng 16 GB nên cần GPU 24 GB (Colab L4/A100) hoặc bản lượng tử 4-bit "
           "trên T4 16 GB. Thời gian chạy đo bằng trường `ms` trong kết quả `chay_llm.py`.", "",
           "## 4. Đo lại cho chính xác (việc nhóm cần làm)", "",
           "1. Claude: `ANTHROPIC_API_KEY=... python thu_nghiem/dem_token_claude.py` — đếm lại toàn bộ `prompts_mau.jsonl` "
           "bằng API `count_tokens` (miễn phí), ghi `token_claude.csv`, rồi thay cột cl100k tạm tính.",
           "2. PhoBERT: chạy `thu_nghiem/colab_dense.py --chi-dem-token` trên Colab (cần tải `vinai/phobert-base-v2`).",
           "3. Khi chạy thật, `chay_llm.py` ghi `in_tok`/`out_tok` do chính nhà cung cấp báo về: đó là số liệu đưa vào báo cáo, "
           "bảng ở đây chỉ để lập ngân sách.", ""]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "token.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    with open(OUT / "token_tung_cau.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(OUT / "prompts_mau.jsonl", "w", encoding="utf-8") as f:
        for p in prompts:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
