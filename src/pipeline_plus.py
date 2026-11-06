# -*- coding: utf-8 -*-
"""pipeline_plus.py - P+ (thu nghiem, sau tag ch21-chot): cau hoi tu nhien. Lam DUNG docs/p_plus/dac_ta.md:
  B1 HIEU (query_rewrite.hieu) -> B2 TIM theo tung y -> B3 TRA LOI theo khung "Ý n:" -> B4 KIEM E1-E8 + K1-K3.

KHONG sua file da chot (pipeline.py, answer_gen.py, graph_retrieval.py, citation_check.py...; ma bam trong
docs/ch21/ma_bam_chot.txt): chi import va dung lai build_context, expand, rrf, check, ma_trich, generate_extractive,
doan_day_du. tach_cau = False (mac dinh) -> moi ham goi thang LegalQA (ket qua giong het P).

Quyet dinh da duyet ngoai dac ta (Bac 06/11/2026, 10 diem):
  1. y loai "phat": thu tu tang 1 -> chieu vao (vao_phat) -> do thi chieu ra, cat con doan_moi_y.
  2. doan trung y truoc bi bo khoi y sau, khong bu doan khac.  3. y trong_luat = false: 2 doan dau (tang 1).
  4. "truy van trung cau goc": so sau chuan hoa (NFC, chu thuong, gop khoang trang).
  5. PROMPT_HIEU: phan quy tac + vi du la system, "Câu hỏi: ... / JSON:" la user.  6. truy van > 200 ky tu: cat.
  7. prompt B3 them "Ngày áp dụng" nhu build_prompt cua P; doan chieu vao ghi "(dẫn chiếu tới <hạt giống>)".
  8. B4: nhap co K2 -> tim lai + sinh lai; con E/K1/K3 -> sinh lai chat; con E -> du phong theo y; chi con K1/K3 ->
     giu, ghi co. Nhap khong co K2 ma co E/K1/K3 -> sinh lai chat (lan 3); con E -> du phong; chi con K1/K3 -> giu.
     Moi nhanh: tong so lan goi LLM <= max_goi_llm.
  9. du phong theo y: y trong_luat co ngu canh -> generate_extractive(noi_dung, [doan dau cua y], n=1); con lai ->
     cau "Các văn bản không quy định về <nội dung ý>.".  10. chi tach_cau bat/tat P+ (prompt "v3" ma tach_cau tat = P).
Ngoai ra: LLM khong san (generator != "llm") -> chay nhu P (B1 can LLM). CÂU HỎI trong prompt B3 = text_norm cua cau goc
(nhu P). Nguong token: so ky tu / KY_TU_MOI_TOKEN.
Danh gia P+: docs/p_plus/ke_hoach.md (bo cau hoi tu nhien rieng) - KHONG dung tap test Ch.21.
"""
import json
import os
import re
import sys
import time
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from answer_gen import DISCLAIMER, REFUSAL, doan_day_du, generate_extractive  # noqa: E402
from citation_check import check, ma_trich  # noqa: E402
from graph_retrieval import build_context, expand  # noqa: E402
from pipeline import STRICT, LegalQA, vi_tri  # noqa: E402
from query_preprocess import analyze  # noqa: E402
from query_rewrite import hieu, ke_hoach_du_phong  # noqa: E402
from retrievers import rrf  # noqa: E402

CFG_PLUS = {"tach_cau": False, "prompt": "v2", "max_y": 4, "max_truy_van": 2, "m_y": 3, "e_y": 2, "n_seed_y": 2,
            "doan_moi_y": 4, "doan_y_ngoai_luat": 2, "max_doan": 12, "phat_chieu_vao": True, "rrf_k_y": 10,
            "max_tokens_plus": 900, "max_goi_llm": 4, "luu_y_thuc_te": False}
# Ty le ky tu / token THAP NHAT tren 43 prompt dev Ch.19 dung lai dung nguyen van (khop prompt_user_sha,
# finetune/ket_qua/ch19/sinh_v2_qwen4b.jsonl, in_tok lan goi dau; do 06/11/2026). Chi dung de cat ngu canh.
KY_TU_MOI_TOKEN = 2.835
MAU_KHONG_QUY_DINH = "Các văn bản không quy định về"
KHONG_QUY_DINH_RX = re.compile(re.escape(MAU_KHONG_QUY_DINH) + r" [^.\n]+\.")
DONG_Y = re.compile(r"^Ý\s*(\d+)\s*[:.]", re.M)
GHI_CHU_CHAT = "\nTrả lời đủ từng ý; ý nào có đoạn luật thì phải nêu quy định kèm mã."

SYSTEM_V3 = """Bạn là trợ lý tra cứu pháp luật Việt Nam về bảo vệ dữ liệu cá nhân và an ninh mạng.
Bạn nhận: CÂU HỎI của người dân, danh sách CÁC Ý CẦN TRẢ LỜI, và các ĐOẠN LUẬT (mỗi đoạn có mã trong ngoặc vuông
và ghi chú thuộc ý nào).

QUY TẮC BẮT BUỘC:
1. CHỈ dùng thông tin trong ĐOẠN LUẬT. Không dùng kiến thức bên ngoài, không đoán.
2. Trả lời lần lượt TỪNG Ý, đúng thứ tự, mỗi ý mở đầu bằng dòng "Ý <số>: <nội dung ý>".
3. Với mỗi ý có đoạn luật liên quan:
   - Câu đầu nêu quy định trả lời thẳng ý đó, kết thúc bằng mã, ví dụ [L91_2025.D7.K7].
   - Nếu người hỏi kể tình huống: thêm câu "Áp vào trường hợp của bạn: ..." nối tình tiết của người hỏi với quy định,
     câu này cũng phải kết thúc bằng mã của đoạn luật được áp. Chỉ áp những gì đoạn luật nói; không suy ra mức phạt,
     thời hạn hay nghĩa vụ không có nguyên văn.
   - Mỗi ý tối đa 3 câu. Mỗi mã một cặp ngoặc riêng: [A][B]. Chỉ dùng mã có trong ĐOẠN LUẬT.
4. Giữ nguyên ĐIỀU KIỆN, NGOẠI LỆ, CON SỐ (thời hạn, mức phạt) đúng như đoạn luật.
5. Với ý mà không đoạn luật nào đề cập: viết đúng một câu "Các văn bản không quy định về <nội dung ý>."
   KHÔNG dùng câu này cho ý đã có đoạn luật liên quan.
6. Chỉ khi KHÔNG ý nào có đoạn luật liên quan, mới viết đúng câu: "{refusal}"
7. Toàn bộ câu trả lời tối đa 12 câu, tiếng Việt. Không đưa lời khuyên ngoài nội dung văn bản.""".format(refusal=REFUSAL)


def chuan(s):
    return " ".join(unicodedata.normalize("NFC", s or "").lower().split())


def cau_khong_quy_dinh(text):
    """Cac cau theo mau "Các văn bản không quy định về ...." (de loc / dem)."""
    return KHONG_QUY_DINH_RX.findall(text or "")


def cau_mau_khong_quy_dinh(noi_dung):
    return f"{MAU_KHONG_QUY_DINH} {noi_dung.strip().rstrip('?.!').strip()}."


def _ghi_chu_doan(c):
    ys = [c["y_id"]] + [y for y in c.get("y_phu", []) if y != c["y_id"]]
    s = " (thuộc " + ", ".join(f"Ý {y}" for y in ys) + ")"
    ld = c.get("ly_do")
    if isinstance(ld, dict) and ld.get("hat_giong"):
        s += (f" (dẫn chiếu tới {ld['hat_giong']})" if str(ld.get("chieu", "")).startswith("vao")
              else f" (được dẫn chiếu từ {ld['hat_giong']})")
    return s


def build_prompt_v3(question, context, as_of, ke_hoach):
    """Phan nguoi dung cua prompt B3 (dac ta 4.2). context: list {id, text, y_id, y_phu?, ly_do?}."""
    cac_y = "\n".join(f"Ý {y['y_id']}: {y['noi_dung']}" for y in ke_hoach["y"])
    blocks = [f"[{c['id']}]{_ghi_chu_doan(c)}\n{doan_day_du(c['id'], c['text'])}" for c in context]
    time_note = f"\nNgày áp dụng: {as_of}. Chỉ dùng quy định có hiệu lực vào ngày này." if as_of else ""
    user = (f"CÁC Ý CẦN TRẢ LỜI:\n{cac_y}\n\nĐOẠN LUẬT:\n\n" + "\n\n".join(blocks)
            + f"\n\nCÂU HỎI: {question}{time_note}\n\nTRẢ LỜI:")
    return SYSTEM_V3, user


def tach_theo_y(text):
    """-> ({y_id: khoi chu tu dong "Ý n" toi truoc dong "Ý" ke tiep}, phan_y). Khong co dong "Ý" -> ({}, False)."""
    ms = list(DONG_Y.finditer(text or ""))
    if not ms:
        return {}, False
    out = {}
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(text)
        out.setdefault(m.group(1), text[m.start():end].strip())
    return out, True


def bo_dong_tieu_de(text):
    """Cho citation_check: dong "Ý n: ..." khong co ma -> bo (khong bi W1); co ma -> chi bo tien to "Ý n:"."""
    out = []
    for dong in (text or "").splitlines():
        m = DONG_Y.match(dong)
        if m:
            if not ma_trich(dong):
                continue
            dong = dong[m.end():].strip()
        out.append(dong)
    return "\n".join(out).strip()


class LegalQAPlus(LegalQA):
    def __init__(self, config=None, graph=None):
        super().__init__({**CFG_PLUS, **(config or {})}, graph)

    @classmethod
    def tu(cls, he, **cfg):
        """Dung chung chi muc, do thi, mo hinh da nap cua mot LegalQA (khong nap lai); cfg rieng."""
        obj = cls.__new__(cls)
        obj.__dict__.update(he.__dict__)
        obj.cfg = {**CFG_PLUS, **he.cfg, **cfg}
        return obj

    # ---------------- B2: tim theo y ----------------
    def _tim_y(self, y, truy_van, refs, status):
        """-> list {id, nguon, ly_do} cua mot y (dac ta 3.1-3.5; quyet dinh 1, 3)."""
        cfg = self.cfg
        dsach, entities = [], ()
        for i, q in enumerate(truy_van):
            a = analyze(q)
            if i == 0:
                entities = a.get("entities", ())
            dsach.append(self.first_stage(a["text_truy_hoi"], 50))
        L = rrf(dsach, k=cfg["rrf_k_y"], top=50) if len(dsach) > 1 else dsach[0]
        dt = {"only_valid": cfg["only_valid"], **cfg.get("do_thi", {})}
        ctx = build_context(None, lambda _q, k: L[:k], self.g, self.ids, status, refs,
                            m=cfg["m_y"], e=cfg["e_y"], n_seed=cfg["n_seed_y"], cfg=dt, entities=entities)
        if not y["trong_luat"]:
            return [c for c in ctx if c["nguon"] == "tang1"][:cfg["doan_y_ngoai_luat"]]
        tang1 = [c for c in ctx if c["nguon"] == "tang1"]
        ra = [c for c in ctx if c["nguon"] != "tang1"]
        vao = []
        if y["loai"] == "phat" and cfg["phat_chieu_vao"]:
            het = lambda u: bool(status and cfg["only_valid"] and status.get(u) == "het_hieu_luc")
            hat = [d for d, _ in L if not het(d)][:2]
            co = {c["id"] for c in ctx}
            for u, why in expand(hat, self.g, self.ids, {**dt, "chieu_vao": True}, first=[d for d, _ in L], entities=entities):
                if why.get("chieu") == "vao" and u.startswith("ND") and u not in co and not het(u):
                    vao.append({"id": u, "nguon": "do_thi", "ly_do": {**why, "chieu": "vao_phat"}})
                    co.add(u)
                if len(vao) == 2:
                    break
        return (tang1 + vao + ra)[:cfg["doan_moi_y"]]

    def _gop(self, theo_y):
        """theo_y: [(y_id, [doan])] -> gop theo thu tu y, bo trung (giu o y dau, ghi y_phu), <= max_doan."""
        gop, vt = [], {}
        for yid, ds in theo_y:
            for c in ds:
                if c["id"] in vt:
                    g = gop[vt[c["id"]]]
                    if yid not in g["y_phu"]:
                        g["y_phu"].append(yid)
                    continue
                vt[c["id"]] = len(gop)
                gop.append({**c, "y_id": yid, "y_phu": []})
        return gop[:self.cfg["max_doan"]]

    def _uoc_token(self, system, user):
        return round((len(system) + len(user)) / KY_TU_MOI_TOKEN)

    def _cat_num_ctx(self, info, gop, kh):
        """Cat tu cuoi (y sau truoc) cho toi khi prompt dai nhat (STRICT + ghi chu chat) vua num_ctx - max_tokens_plus;
        khong bao gio cat doan dau tien cua moi y."""
        ngan_sach = int(os.environ.get("OLLAMA_NUM_CTX", 8192)) - self.cfg["max_tokens_plus"]
        bi_cat = []
        while True:
            s, u = build_prompt_v3(info["text_norm"] + STRICT + GHI_CHU_CHAT, self._co_text(gop), info["as_of"], kh)
            tok = self._uoc_token(s, u)
            if tok <= ngan_sach:
                return gop, bi_cat, tok
            dau = {}
            for j, c in enumerate(gop):
                dau.setdefault(c["y_id"], j)
            i = next((j for j in range(len(gop) - 1, -1, -1) if j not in dau.values()), None)
            if i is None:
                return gop, bi_cat, tok
            bi_cat.append(gop.pop(i)["id"])

    def _co_text(self, gop):
        return [{**c, "text": self.text[c["id"]]} for c in gop]

    def _ngu_canh(self, info, kh, truy_van, question, as_of, status):
        """-> (gop, ngu_canh_theo_y, bi_cat, token_uoc). Dac ta 3.8: 1 y + 1 truy van trung cau goc -> ngu canh cua P."""
        ys = kh["y"]
        if len(ys) == 1 and len(truy_van[ys[0]["y_id"]]) == 1 and chuan(truy_van[ys[0]["y_id"]][0]) == chuan(question):
            _, p_ids, _ = super().retrieve(question, as_of)
            gop = [{**c, "y_id": ys[0]["y_id"], "y_phu": []} for c in p_ids]
            return gop, {ys[0]["y_id"]: [c["id"] for c in gop]}, [], None
        theo_y = [(y["y_id"], self._tim_y(y, truy_van[y["y_id"]], info["refs"], status)) for y in ys]
        gop, bi_cat, tok = self._cat_num_ctx(info, self._gop(theo_y), kh)
        nc = {y["y_id"]: [c["id"] for c in gop if c["y_id"] == y["y_id"] or y["y_id"] in c["y_phu"]] for y in ys}
        return gop, nc, bi_cat, tok

    # ---------------- B4: kiem ----------------
    def _kiem(self, text, gop, kh, nc, info, question):
        hl = (lambda uid: self.valid_at(uid, info["as_of"]))
        rep = check(bo_dong_tieu_de(text), {c["id"] for c in gop}, self.g, self.vt, hl, cau_hoi=question)
        khoi, phan_y = tach_theo_y(text)
        k1 = phan_y and all(y["y_id"] in khoi for y in kh["y"])
        k2 = [y["y_id"] for y in kh["y"] if y["trong_luat"] and nc.get(y["y_id"]) and y["y_id"] in khoi
              and not ma_trich(khoi[y["y_id"]])]
        k3 = not (gop and not ma_trich(text) and REFUSAL not in text)
        return rep, {"K1": k1, "K2_y_thieu": k2, "K3": k3, "phan_y": phan_y}

    def _du_phong_theo_y(self, kh, gop, nc):
        dong = []
        for y in kh["y"]:
            dong.append(f"Ý {y['y_id']}: {y['noi_dung']}")
            dau = next((c for c in gop if c["id"] in nc.get(y["y_id"], [])), None)
            if y["trong_luat"] and dau:
                dong.append(generate_extractive(y["noi_dung"], self._co_text([dau]), n=1))
            else:
                dong.append(cau_mau_khong_quy_dinh(y["noi_dung"]))
        return "\n".join(dong)

    # ---------------- luong chinh ----------------
    # retrieve() giu nguyen cua P (ngu canh P+ phu thuoc ke hoach B1 nen chi co trong answer()).
    def answer(self, question, as_of=None):
        if not self.cfg.get("tach_cau"):
            return super().answer(question, as_of)
        if self.cfg["generator"] != "llm":                      # B1 can LLM -> chay nhu P, ghi ro
            r = super().answer(question, as_of)
            r["p_plus"] = {"ke_hoach_du_phong": True, "ly_do": "khong co LLM (trich nguyen van) -> chay nhu P"}
            return r
        from llm_backends import call
        cfg, t0 = self.cfg, time.perf_counter()
        tg = {"hieu": 0.0, "tim": 0.0, "tra_loi": 0.0, "kiem": 0.0}
        lan_goi, so_goi = [], [0]

        def goi(system, user, mt, buoc, them=None):
            so_goi[0] += 1
            t = time.perf_counter()
            r = call(cfg["model"], system, user, mt)
            tg[buoc] += (time.perf_counter() - t) * 1000
            stop = r.get("stop")
            u = {"buoc": buoc, "in_tok": r["in_tok"], "out_tok": r["out_tok"], "ms": r.get("ms"), "tham_so": r["tham_so"],
                 "ky_tu_prompt": len(system) + len(user), "token_uoc_luong": self._uoc_token(system, user),
                 "max_tokens": mt, "stop": stop,
                 "bi_cat_max_tokens": stop in ("length", "max_tokens") if stop else r["out_tok"] >= mt, **(them or {})}
            lan_goi.append(u)
            return r["text"]

        con_goi = lambda: so_goi[0] < cfg["max_goi_llm"]
        info = analyze(question)
        if as_of:
            info["as_of"] = as_of
        status = self.status_at(info["as_of"]) if cfg["only_valid"] else self.status

        # B1
        kh, kh_dp = hieu(question, lambda s, u: goi(s, u, cfg["max_tokens"], "hieu"), cfg["max_y"], cfg["max_truy_van"])
        truy_van = {y["y_id"]: list(y["truy_van"]) for y in kh["y"]}
        # B2
        t = time.perf_counter()
        gop, nc, bi_cat, tok = self._ngu_canh(info, kh, truy_van, question, as_of, status)
        tg["tim"] += (time.perf_counter() - t) * 1000

        def sinh(chat=False):
            q = info["text_norm"] + (STRICT + GHI_CHU_CHAT if chat else "")
            s, u = build_prompt_v3(q, self._co_text(gop), info["as_of"], kh)
            return goi(s, u, cfg["max_tokens_plus"], "tra_loi", {"chat": True} if chat else None)

        def kiem(text):
            t = time.perf_counter()
            out = self._kiem(text, gop, kh, nc, info, question)
            tg["kiem"] += (time.perf_counter() - t) * 1000
            return out

        # B3 + B4
        ans = sinh() if gop else REFUSAL
        tries = 1 if gop else 0
        rep, k = kiem(ans)
        first = {"answer": ans, "check": rep, "kiem": k}
        tim_lai, sinh_lai_chat, fallback = [], False, False
        if k["K2_y_thieu"] and con_goi():                       # 5.2.2: tim lai bang truy van chua dung
            for yid in k["K2_y_thieu"]:
                y = next(x for x in kh["y"] if x["y_id"] == yid)
                moi = next((q for q in y["truy_van"][1:] + [y["noi_dung"]] if q not in truy_van[yid]), None)
                if moi:
                    truy_van[yid].append(moi)
                    tim_lai.append(yid)
            if tim_lai:
                t = time.perf_counter()
                theo_y = []
                for y in kh["y"]:
                    tv = truy_van[y["y_id"]][-1:] if y["y_id"] in tim_lai else truy_van[y["y_id"]]
                    theo_y.append((y["y_id"], self._tim_y(y, tv, info["refs"], status)))
                gop, bi_cat2, tok = self._cat_num_ctx(info, self._gop(theo_y), kh)
                bi_cat += bi_cat2
                nc = {y["y_id"]: [c["id"] for c in gop if c["y_id"] == y["y_id"] or y["y_id"] in c["y_phu"]] for y in kh["y"]}
                tg["tim"] += (time.perf_counter() - t) * 1000
                ans, tries = sinh(), tries + 1
                rep, k = kiem(ans)
        if (not rep["dat"] or not k["K1"] or not k["K3"]) and gop and con_goi():   # 5.2.3: sinh lai chat
            ans, tries, sinh_lai_chat = sinh(chat=True), tries + 1, True
            rep, k = kiem(ans)
        if not rep["dat"]:                                      # 5.2.4: du phong theo y
            ans, fallback = self._du_phong_theo_y(kh, gop, nc), True
            rep, k = kiem(ans)

        co_ma = bool(rep["trich_dan"])
        trang_thai = "du_phong" if fallback else ("tra_loi" if co_ma and rep["dat"] else "tu_choi")
        luu_y = self.luu_y_hieu_luc(info)
        nguon = {c["id"]: c for c in gop}
        cits = []
        for cid in rep["trich_dan"]:
            doc = self.docs.get(cid.split(".")[0], {})
            c = nguon.get(cid, {})
            cits.append({"id": cid, "vi_tri": vi_tri(cid, self.short), "van_ban": doc.get("title"), "text": self.raw.get(cid, ""),
                         "status": self.status.get(cid), "hieu_luc_tu": doc.get("effective_from"), "nguon": c.get("nguon"),
                         "ly_do": c.get("ly_do"), "y_id": c.get("y_id")})
        bi_cat_mt = any(u["bi_cat_max_tokens"] for u in lan_goi)
        tg["tong"] = (time.perf_counter() - t0) * 1000
        info["p_plus"] = {
            "ke_hoach": kh, "ke_hoach_du_phong": kh_dp, "truy_van_da_dung": truy_van, "ngu_canh_theo_y": nc,
            "kiem": k, "kiem_ban_nhap": first["kiem"], "tim_lai": tim_lai, "sinh_lai_chat": sinh_lai_chat,
            "so_lan_goi_llm": so_goi[0], "thoi_gian_ms": {x: round(v, 1) for x, v in tg.items()},
            "bi_cat_max_tokens": bi_cat_mt, "doan_bi_cat_num_ctx": bi_cat, "token_uoc_luong": tok,
            "max_tokens": cfg["max_tokens_plus"], "cau_khong_quy_dinh": cau_khong_quy_dinh(ans),
            "y_thieu_can_cu": k["K2_y_thieu"]}
        out = {
            "question": question, "as_of": info["as_of"], "trang_thai": trang_thai,
            "answer": (luu_y + "\n\n" if luu_y else "") + ans + ("" if trang_thai == "tu_choi" else f"\n\n{DISCLAIMER}"),
            "luu_y_hieu_luc": luu_y, "citations": cits,
            "context": [{k_: v for k_, v in c.items()} for c in gop], "analysis": info, "check": rep, "first": first,
            "tries": tries, "fallback": fallback,
            "usage": {"model": cfg["model"], "in_tok": sum(u["in_tok"] for u in lan_goi),
                      "out_tok": sum(u["out_tok"] for u in lan_goi), "lan_goi": lan_goi,
                      "max_tokens": cfg["max_tokens_plus"], "bi_cat_max_tokens": bi_cat_mt},
            "ms": {"retrieval": round(tg["hieu"] + tg["tim"], 1), "total": round(tg["tong"], 1)},
            "p_plus": info["p_plus"],
        }
        if cfg["log"]:
            Path(cfg["log"]).parent.mkdir(parents=True, exist_ok=True)
            with open(cfg["log"], "a", encoding="utf-8") as f:
                f.write(json.dumps({x: out[x] for x in ("question", "answer", "trang_thai", "tries", "fallback", "ms")}
                                   | {"cited": rep["trich_dan"], "loi": rep["loi"], "p_plus": True,
                                      "in_tok": out["usage"]["in_tok"], "out_tok": out["usage"]["out_tok"]},
                                   ensure_ascii=False) + "\n")
        return out
