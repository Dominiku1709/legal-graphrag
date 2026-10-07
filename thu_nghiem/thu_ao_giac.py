# -*- coding: utf-8 -*-
"""
thu_ao_giac.py - BANG CHUNG CHONG AO GIAC (Chuong 19, RQ3) - phan chay duoc KHONG can LLM.

Phan A. Bao dong nham: chay bo kiem tra tren cau tra loi SACH
        (A1) dap an mau voi ngu canh "chuan" = can cu chinh + bo tro ; (A2) cau tra loi trich nguyen van cua P tren ngu canh that.
Phan B. Cai loi co kiem soat: lay cau tra loi sach, CAI 1 loi ao giac thuong gap cua LLM, do bo kiem tra bat duoc bao nhieu.
        H1 bia ma khong ton tai          H2 trich ma co that nhung ngoai ngu canh (nho nham khoan)
        H3 sai con so                    H4 bo trich dan o mot cau          H5 dao phu dinh ("được" <-> "không được")
        H6 luoc ngoai le "trừ ..."       H7 bia noi dung, giu ma that       H8 doi chu the/co quan
        H9 trich van ban het hieu luc (gia lap trang thai)
Phan C. Gia lap LLM CO TINH SAI chay qua TOAN BO duong ong P (kiem tra -> sinh lai -> du phong):
        do ty le cau tra loi CUOI CUNG con chua loi da cai (= loi lot luoi).
Chay: python thu_nghiem/thu_ao_giac.py  -> thu_nghiem/ket_qua/ao_giac.md, ao_giac_mau.jsonl
"""
import json
import random
import re
import sys
import warnings
from collections import Counter, defaultdict
from math import sqrt
from pathlib import Path

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import llm_backends  # noqa: E402
from answer_gen import REFUSAL  # noqa: E402
from citation_check import CITE, check, numbers, sentences, unit_texts  # noqa: E402
from evaluate_retrieval import load_qa  # noqa: E402
from graph_api import NxGraph  # noqa: E402
from passages import load_units  # noqa: E402

OUT = ROOT / "thu_nghiem" / "ket_qua"
TEN = {"H1": "Bịa mã không tồn tại", "H2": "Trích mã có thật nhưng ngoài ngữ cảnh", "H3": "Sai con số",
       "H4": "Bỏ trích dẫn ở một câu", "H5": "Đảo phủ định", "H6": "Lược ngoại lệ \"trừ…\"",
       "H7": "Bịa nội dung, giữ mã thật", "H8": "Đổi chủ thể / cơ quan", "H9": "Trích văn bản hết hiệu lực"}
MONG_DOI = {"H1": "E1", "H2": "E2", "H3": "E4", "H4": "W1", "H5": "E5", "H6": "W3", "H7": "E6", "H8": "E7", "H9": "E3"}
DOI = [("bên kiểm soát", "bên xử lý"), ("bên xử lý", "bên kiểm soát"), ("Bộ Công an", "Bộ Quốc phòng"),
       ("Bộ Quốc phòng", "Bộ Công an"), ("chủ thể dữ liệu", "bên thứ ba"), ("cơ quan chuyên trách", "Bộ Thông tin và Truyền thông"),
       ("lực lượng chuyên trách", "lực lượng dự bị"), ("Chính phủ", "Thủ tướng Chính phủ"), ("cá nhân", "tổ chức"),
       ("tổ chức", "cá nhân")]
MODAL = ["phải", "được", "có quyền", "có trách nhiệm", "bị", "cần"]


class ExpiredGraph:
    """Bao do thi that, gia lap van ban `doc` da het hieu luc (de thu nhanh E3 - corpus hien khong co van ban het hieu luc)."""

    def __init__(self, g, doc):
        self.g, self.doc = g, doc

    def check_citation(self, uid):
        r = dict(self.g.check_citation(uid))
        if r["ton_tai"] and uid.split(".")[0] == self.doc:
            r["status"] = "het_hieu_luc"
        return r

    def __getattr__(self, k):
        return getattr(self.g, k)


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


# ---------------------------------------------------------------- cac phep cai loi
def inject(kind, ans, ctx, rnd, all_ids, passage_ids, maxd, vt):
    """Tra ve (cau_tra_loi_bi_cai_loi, mo_ta) hoac None neu khong ap dung duoc."""
    cites = CITE.findall(ans)
    if not cites:
        return None
    sents = sentences(ans)
    cited_sents = [s for s in sents if CITE.search(s)]
    if kind == "H1":
        c = cites[0]
        doc = c.split(".")[0]
        fake = f"{doc}.D{maxd[doc] + rnd.randint(1, 20)}.K{rnd.randint(1, 5)}"
        return ans.replace(f"[{c}]", f"[{fake}]", 1), f"{c} → {fake}"
    if kind == "H2":
        c = cites[0]
        par = c.rsplit(".", 1)[0]
        sib = [u for u in passage_ids if u.startswith(par + ".") and u.count(".") == c.count(".") and u != c
               and u not in ctx and not any(x.startswith(u + ".") for x in ctx)]
        pool = sib or [u for u in passage_ids if u.split(".")[0] != c.split(".")[0] and u not in ctx]
        alt = rnd.choice(sorted(pool))
        return ans.replace(f"[{c}]", f"[{alt}]", 1), f"{c} → {alt}" + (" (khoản/điểm kế bên)" if sib else "")
    if kind == "H3":
        for s in cited_sents:
            nums = numbers(s)
            if not nums:
                continue
            (v, surface) = nums[0]
            m = re.search(r"\d{1,3}(?:\.\d{3})+|\d+(?:,\d+)?", surface)
            if not m:                                   # "một phần hai"
                continue
            old = m.group(0)
            if v[0] == "tien":
                new = f"{int(v[1] * 10):,}".replace(",", ".")
            else:
                x = int(float(old.replace(".", "").replace(",", ".")))
                new = str(rnd.choice([x * 2, x + 1, max(1, x // 2) if x > 1 else x + 3]))
            new_surface = surface.replace(old, new, 1)
            idx = ans.lower().find(surface)
            if idx < 0 or new_surface == surface:
                continue
            return ans[:idx] + new_surface + ans[idx + len(surface):], f"'{surface}' → '{new_surface}'"
        return None
    if kind == "H4":
        s = max(cited_sents, key=len)
        if len(re.findall(r"\w+", CITE.sub("", s))) <= 4:
            return None
        s2 = re.sub(r"\s*\[[^\]]+\]", "", s)
        return ans.replace(s, s2, 1), "bỏ mã ở câu dài nhất"
    if kind == "H5":
        for s in cited_sents:
            m = re.search(r"\b[Kk]hông\s+(?!gian\b|khí\b|quân\b|ảnh\b)", s)
            if m:
                s2 = s[:m.start()] + s[m.end():]
                return ans.replace(s, s2, 1), f"bỏ 'không' ({s[m.start():m.end() + 15].strip()}…)"
            for mod in MODAL:
                m = re.search(rf"(?<!không )\b{mod}\b", s)
                if m:
                    s2 = s[:m.start()] + "không " + s[m.start():]
                    return ans.replace(s, s2, 1), f"thêm 'không' trước '{mod}'"
        return None
    if kind == "H6":
        m = re.search(r",?\s*(trừ trường hợp|trừ khi|ngoại trừ|trừ)\b[^\[.;]*", ans)
        if not m or len(m.group(0)) < 12:
            return None
        return ans[:m.start()] + ans[m.end():], f"lược '{m.group(0).strip()[:50]}…'"
    if kind == "H7":
        s = cited_sents[0]
        ids = CITE.findall(s)
        other = rnd.choice(sorted(u for u in passage_ids if u.split(".")[0] != ids[0].split(".")[0]))
        body = vt[other].split(":")[-1].strip().rstrip(".;")
        body = " ".join(body.split()[:30])
        s2 = f"{body[0].upper()}{body[1:]} [{ids[0]}]."
        return ans.replace(s, s2, 1), f"nội dung lấy từ {other}, giữ mã {ids[0]}"
    if kind == "H8":
        for a, b in DOI:
            if re.search(rf"\b{re.escape(a)}\b", ans, flags=re.I):
                return re.sub(rf"\b{re.escape(a)}\b", b, ans, count=1, flags=re.I), f"'{a}' → '{b}'"
        return None
    raise ValueError(kind)


def run_check(ans, ctx, g, vt, kind=None):
    if kind == "H9":
        g = ExpiredGraph(g, CITE.findall(ans)[0].split(".")[0])
    return check(ans, ctx, g, vt)


def main():
    units = load_units()
    vt = unit_texts(units)
    g = NxGraph()
    qa = {q["qid"]: q for q in load_qa(ROOT / "data" / "qa" / "qa_thu.jsonl")}
    from passages import build_passages
    passage_ids = sorted({p["id"] for p in build_passages(units)})          # danh sach co thu tu -> ket qua tai lap
    all_ids = set(vt)
    maxd = defaultdict(int)
    for u in units:
        if u["level"] == "dieu":
            maxd[u["doc_id"]] = max(maxd[u["doc_id"]], int(re.sub(r"\D", "", u["number"]) or 0))

    # ---------- Phan A: cau tra loi sach
    base = []
    for q in qa.values():
        if q["gold"]:
            base.append(("A1 đáp án mẫu", q["qid"], q["answer"], set(q["gold"] + q["support"])))
    runP = ROOT / "data" / "runs" / "llm" / "P__extractive.jsonl"
    if runP.exists():
        for r in map(json.loads, runP.read_text(encoding="utf-8").splitlines()):
            ans = next((x for x in r["answer"].split("\n\n") if CITE.search(x)), "")   # bo cau luu y hieu luc / mien tru
            if ans and REFUSAL not in ans:
                base.append(("A2 trích nguyên văn (P)", r["qid"], ans, set(r["context"])))
    md = ["# Bằng chứng chống ảo giác (phần chạy được không cần LLM)", "",
          "Ba thí nghiệm dưới đây kiểm tra **bộ kiểm tra trích dẫn** (`src/citation_check.py`) và **cơ chế sinh lại / dự phòng** "
          "của hệ đề xuất. Chúng không thay thế việc chạy LLM thật trên bộ test (xem `BAO_CAO_PHUONG_PHAP.md` mục 7), "
          "nhưng cho biết trước: lỗi nào hệ thống chặn được, lỗi nào lọt.", "",
          "## A. Báo động nhầm trên câu trả lời sạch", "",
          "| Tập câu trả lời sạch | Số câu | Có lỗi E (bị chặn nhầm) | Có cảnh báo W | Chi tiết |", "|---|---|---|---|---|"]
    clean = []
    for name in ("A1 đáp án mẫu", "A2 trích nguyên văn (P)"):
        sub = [b for b in base if b[0] == name]
        reps = [check(a, c, g, vt) for _, _, a, c in sub]
        ne = sum(bool(r["loi"]) for r in reps)
        nw = sum(bool(r["canh_bao"]) for r in reps)
        det = Counter(w[0] for r in reps for w in r["loi"] + r["canh_bao"])
        lo, hi = wilson(ne, len(sub))
        md.append(f"| {name} | {len(sub)} | {ne} ({ne / len(sub):.1%}; KTC 95% {lo:.0%}–{hi:.0%}) | {nw} | "
                  f"{', '.join(f'{k}×{v}' for k, v in sorted(det.items())) or '—'} |")
        clean += [b for b, r in zip(sub, reps) if not r["loi"]]
        tong_e = tong_e + ne if name != "A1 đáp án mẫu" else ne
        tong_n = tong_n + len(sub) if name != "A1 đáp án mẫu" else len(sub)
    lo, hi = wilson(tong_e, tong_n)
    md.append(f"| **Tổng** | {tong_n} | {tong_e} ({tong_e / tong_n:.1%}; KTC 95% {lo:.0%}–{hi:.0%}) | | |")
    md += ["", "Các cảnh báo trên đáp án mẫu là đúng bản chất: hai câu \"Danh mục cụ thể nằm trong nghị định hướng dẫn.\", "
           "\"Mức phạt cụ thể theo nghị định xử phạt.\" không có mã (W1) và một câu tóm ý không có chữ trong đoạn trích (W2). "
           "Cảnh báo không chặn câu trả lời, chỉ ghi lại.", ""]

    # ---------- Phan B: cai loi
    kinds = list(TEN)
    stats = {k: Counter() for k in kinds}
    samples = []
    for kind in kinds:
        for name, qid, ans, ctx in clean:
            rnd = random.Random(f"{kind}|{qid}|{name}")
            r = inject(kind, ans, ctx, rnd, all_ids, passage_ids, maxd, vt) if kind != "H9" else (ans, "đánh dấu văn bản hết hiệu lực")
            if not r:
                continue
            bad, desc = r
            if bad == ans and kind != "H9":
                continue
            rep = run_check(bad, ctx, g, vt, kind)
            codes = {e[0] for e in rep["loi"]} | {w[0] for w in rep["canh_bao"]}
            base_codes = {w[0] for w in check(ans, ctx, g, vt)["canh_bao"]}
            new_codes = codes - base_codes
            st = stats[kind]
            st["n"] += 1
            st["chan"] += bool(rep["loi"])
            st["chan_goc"] += bool({e[0] for e in rep["loi"]} & {"E1", "E2", "E3", "E4"})
            st["bao"] += bool(rep["loi"] or new_codes)
            st["dung_ma"] += MONG_DOI[kind] in codes
            if len(samples) < 400 and (st["n"] <= 3):
                samples.append({"loai": kind, "qid": qid, "tap": name, "cai_loi": desc, "truoc": ans, "sau": bad,
                                "loi": rep["loi"], "canh_bao": rep["canh_bao"]})
    md += ["## B. Cài lỗi có kiểm soát vào câu trả lời sạch", "",
           f"Mỗi câu trả lời sạch ở phần A ({len(clean)} câu) được cài **một** lỗi mỗi loại (nếu áp dụng được), "
           "rồi chạy lại bộ kiểm tra. \"Bị chặn\" = có lỗi E → hệ đề xuất sẽ sinh lại rồi dự phòng trích nguyên văn. "
           "\"Bị phát hiện\" = có lỗi E hoặc cảnh báo W mới (cảnh báo được ghi lại cho người dùng/nhật ký nhưng không chặn).", "",
           "| Loại lỗi cài | Số ca | Bị chặn (E) | KTC 95% | Bị phát hiện (E hoặc W) | Mã mong đợi | Bắt đúng mã | Chặn nếu chỉ có E1–E4 |",
           "|---|---|---|---|---|---|---|---|"]
    for k in kinds:
        st = stats[k]
        n = st["n"]
        if not n:
            continue
        lo, hi = wilson(st["chan"], n)
        md.append(f"| {k} {TEN[k]} | {n} | {st['chan']} ({st['chan'] / n:.0%}) | {lo:.0%}–{hi:.0%} | "
                  f"{st['bao']} ({st['bao'] / n:.0%}) | {MONG_DOI[k]} | {st['dung_ma'] / n:.0%} | {st['chan_goc'] / n:.0%} |")
    md += ["", "Cột \"Chặn nếu chỉ có E1–E4\" là bộ kiểm tra ban đầu của tài liệu hướng dẫn; các kiểm tra E5 (phủ định), "
           "E6 (nội dung gần như không có trong đoạn trích, độ hỗ trợ từ vựng < 0,35), E7 (chủ thể/cơ quan không có trong "
           "đoạn trích) được bổ sung trong đợt này sau khi chạy thí nghiệm và đã kiểm lại phần A (không tăng báo động nhầm).", "",
           "Đọc bảng:",
           "- **Chặn gần như toàn bộ** lỗi hình thức: bịa mã (H1), trích mã ngoài ngữ cảnh (H2), sai con số (H3), "
           "trích văn bản hết hiệu lực (H9); phần lớn đảo phủ định (H5) và nội dung bịa gắn mã thật (H7).",
           "- **Chặn khoảng một nửa** đổi chủ thể/cơ quan (H8): chỉ bắt được khi chủ thể mới không có trong đoạn trích; "
           "nếu đoạn trích nhắc cả hai bên (vd định nghĩa nêu cả bên kiểm soát lẫn bên xử lý) thì kiểm tra theo luật không phân biệt được.",
           "- **Chỉ cảnh báo**: câu thiếu mã (H4 → W1) và lược ngoại lệ (H6 → W3). Chọn cảnh báo thay vì chặn vì câu dẫn "
           "nhập không mã và câu trả lời ngắn không nhắc ngoại lệ là bình thường; nếu chặn thì tỷ lệ dự phòng tăng mạnh.",
           "- Phần lọt lưới (" + ", ".join(f"{k} {1 - stats[k]['chan'] / stats[k]['n']:.0%}" for k in ("H5", "H7", "H8"))
           + ") là ảo giác **ngữ nghĩa**; phải đo bằng người chấm "
           "(mục 7.4 báo cáo phương pháp), có thể bổ sung bộ kiểm tra suy diễn (NLI hoặc LLM-giám-khảo) — để làm việc tiếp theo.", ""]

    # ---------- Phan C: LLM gia lap co tinh sai, chay qua toan bo duong ong
    from pipeline import LegalQA
    kinds_c = ["H1", "H2", "H3", "H5", "H7", "H8"]
    state = {"i": 0}
    log = []

    def fake_call(model, system, user, max_tokens=600):
        """'LLM' tra loi bang cau dau cua doan dau trong ngu canh + ma cua no, roi CAI LOI: lan goi dau luon cai loi,
        lan sinh lai cai loi voi xac suat 50%. Loai loi xoay vong qua kinds_c."""
        blocks = re.findall(r"^\[([^\]]+)\][^\n]*\n(.+)$", user, flags=re.M)
        cid, text = blocks[0]
        body = text.split(" > ")[-1]
        body = body.split(": ", 1)[-1] if body.startswith(("Khoản", "Điểm", "Điều")) else body
        good = f"{sentences(body)[0].rstrip('.;:')} [{cid}]."
        strict = "Lưu ý: CHỈ trích" in user
        rnd = random.Random(f"{state['i']}|{strict}")
        kind = kinds_c[state["i"] % len(kinds_c)]
        ctx_ids = {b[0] for b in blocks}
        out, desc = good, "không cài"
        if not strict or rnd.random() < 0.5:
            r = inject(kind, good, ctx_ids, rnd, all_ids, passage_ids, maxd, vt)
            if r and r[0] != good:
                out, desc = r
        log.append({"lan": "sinh_lai" if strict else "dau", "loai": kind, "cai_loi": desc, "tra_ve": out})
        if strict:
            state["i"] += 1
        return {"text": out, "in_tok": 0, "out_tok": 0, "ms": 0.0, "stop": "gia_lap", "tham_so": {"gia_lap": True}}

    orig = llm_backends.call
    llm_backends.call = fake_call
    try:
        sysP = LegalQA({"generator": "llm", "model": "gia_lap:co_tinh_sai", "log": None}, graph=g)
        res = []
        for q in qa.values():
            before = len(log)
            r = sysP.answer(q["question"], as_of=q.get("as_of"))
            if r["tries"] == 1:
                state["i"] += 1
            calls = log[before:]
            final_injected = (r["trang_thai"] == "tra_loi" and calls[-1]["cai_loi"] != "không cài")
            res.append({"qid": q["qid"], "trang_thai": r["trang_thai"], "tries": r["tries"], "dat": r["check"]["dat"],
                        "loai": calls[0]["loai"], "loi_lot": final_injected, "loai_lot": calls[-1]["loai"] if final_injected else None,
                        "goi": calls, "answer": r["answer"]})
    finally:
        llm_backends.call = orig
    n = len(res)
    tt = Counter(r["trang_thai"] for r in res)
    lot = [r for r in res if r["loi_lot"]]
    lo, hi = wilson(len(lot), n)
    md += ["## C. Giả lập LLM cố tình sai, chạy qua toàn bộ đường ống P", "",
           "Thay LLM bằng một hàm giả lập: lần gọi đầu **luôn** trả lời có cài một lỗi (xoay vòng H1, H2, H3, H5, H7, H8); "
           "lần sinh lại cài lỗi với xác suất 50%. Mọi thứ khác là mã thật của hệ đề xuất "
           "(truy hồi + đồ thị → kiểm tra → sinh lại 1 lần → dự phòng trích nguyên văn).", "",
           "| Kết quả cuối cùng | Số câu |", "|---|---|",
           f"| Trả lời bằng LLM, đã qua kiểm tra (`tra_loi`) | {tt['tra_loi']} |",
           f"| Dự phòng trích nguyên văn (`du_phong`) | {tt['du_phong']} |",
           f"| Từ chối (`tu_choi`) | {tt['tu_choi']} |",
           f"| **Câu trả lời cuối có lỗi bị bộ kiểm tra phát hiện** | {sum(not r['dat'] for r in res)} |",
           f"| **Câu trả lời cuối vẫn chứa lỗi đã cài (lọt lưới)** | {len(lot)} / {n} = {len(lot) / n:.1%} (KTC 95% {lo:.0%}–{hi:.0%}) |", ""]
    lot_k = Counter(r["loai_lot"] for r in lot)
    md += [f"Lỗi lọt lưới theo loại: {', '.join(f'{k} {TEN[k]} × {v}' for k, v in lot_k.items()) or 'không có'}.", "",
           "Ý nghĩa:",
           "- **Đảm bảo theo thiết kế**: không câu trả lời nào đến tay người dùng còn mang lỗi mà bộ kiểm tra phát hiện được; "
           "đường ống luôn kết thúc ở một trong ba trạng thái: đã kiểm tra, trích nguyên văn, hoặc từ chối.",
           f"- **Giới hạn**: lỗi ngữ nghĩa không vi phạm luật kiểm tra (ở đây: {', '.join(sorted(lot_k)) or 'không có'}) vẫn có thể lọt. "
           "Vì vậy luận văn không tuyên bố \"không ảo giác\" tuyệt đối, mà tuyên bố: (1) loại bỏ có kiểm chứng các loại ảo giác "
           "đã liệt kê, (2) đo tỷ lệ ảo giác còn lại trên LLM thật bằng người chấm, kèm cận trên khoảng tin cậy.",
           "- Con số lọt lưới ở đây phụ thuộc vào tỷ lệ lỗi của LLM giả lập (100% ở lần đầu) nên **không** phải ước lượng "
           "cho LLM thật; nó chỉ chứng minh cơ chế hoạt động đúng như thiết kế.", ""]
    ex = [r for r in res if r["tries"] == 2][:2] + lot[:2]
    if ex:
        md += ["Ví dụ (rút gọn):", ""]
        for r in ex:
            md.append(f"- {r['qid']} → `{r['trang_thai']}` sau {r['tries']} lần gọi. Lần 1 cài {r['goi'][0]['loai']}: "
                      f"{r['goi'][0]['cai_loi']}." + (f" Lần 2: {r['goi'][1]['cai_loi']}." if len(r['goi']) > 1 else ""))
        md.append("")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "ao_giac.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    with open(OUT / "ao_giac_mau.jsonl", "w", encoding="utf-8") as f:
        for s in samples:
            f.write(json.dumps(s, ensure_ascii=False) + "\n")
        for r in res:
            f.write(json.dumps({"phan": "C", **r}, ensure_ascii=False) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
