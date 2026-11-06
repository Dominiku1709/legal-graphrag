# -*- coding: utf-8 -*-
"""pipeline_plus.py - P+ (thu nghiem, sau tag ch21-chot): cau hoi tu nhien, nhieu y.

KHONG sua pipeline.py / answer_gen.py (da chot, ma bam trong docs/ch21/ma_bam_chot.txt). LegalQAPlus ke thua LegalQA:
  - cfg "tach_cau" (mac dinh False) va "prompt" (mac dinh "v2"). Ca hai tat -> moi ham goi thang LegalQA (ket qua giong het P).
  - tach_cau = True: query_rewrite.rewrite() tach cau hoi thanh <= 3 cau con; moi cau con chay tang 1 (RRF nhu cu) +
    build_context nhu cu nhung m = m_con (3), e = e_con (2) khi co >= 2 cau con (1 cau con: giu m, e cua cfg);
    gop ngu canh theo thu tu cau con, bo trung, toi da toi_da_doan (12) doan. Prompt sinh cau tra loi nhan cau hoi GOC,
    kem khoi "CÁC Ý CẦN TRẢ LỜI" (danh sach cau con) khi prompt v3.
    Moi doan ghi "cau_con" (so thu tu cau con mang doan ve); analysis["p_plus"] ghi danh sach cau con, doan bi cat.
  - Ngan sach num_ctx: uoc luong token = so ky tu prompt / KY_TU_MOI_TOKEN; vuot (num_ctx - max_tokens) thi cat doan
    cuoi cua cau con sau cung truoc; KHONG cat doan tang 1 cua cau con dau tien.
  - P+ bat: sinh voi max_tokens_plus (900; P giu 600). usage ghi max_tokens thuc dung; cau tra loi dung vi cham
    max_tokens (Ollama done_reason "length") -> co "bi_cat_max_tokens".
  - prompt = "v3": SYSTEM_V3 (duoi). Cau "khong quy dinh" theo DUNG mot mau (MAU_KHONG_QUY_DINH) de loc duoc; W1 cua cau
    nay (khong co ma) chap nhan.
  - Kiem tra rieng P+: ngu canh khac rong ma cau tra loi co 0 ma can cu -> canh bao "khong_trich_khi_co_ngu_canh", sinh lai
    1 lan voi GHI_CHU_CO_NGU_CANH; van 0 ma thi giu ket qua dau, ghi co. Trang thai: tu_choi chi khi khong co cau nao co
    ma; co >= 1 cau co ma -> tra_loi (du_phong giu nguyen).
Danh gia P+: bo cau hoi tu nhien moi cua nhom (docs/p_plus/ke_hoach.md) - KHONG dung tap test Ch.21.
"""
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from answer_gen import REFUSAL, build_prompt, generate_extractive  # noqa: E402
from graph_retrieval import build_context  # noqa: E402
from pipeline import STRICT, LegalQA  # noqa: E402
from query_preprocess import analyze  # noqa: E402
from query_rewrite import rewrite  # noqa: E402

CFG_PLUS = {"tach_cau": False, "prompt": "v2", "m_con": 3, "e_con": 2, "toi_da_doan": 12,
            "max_tokens_plus": 900}      # chi khi P+ bat (cau tra loi nhieu y dai hon); P giu max_tokens 600 da chot
# Ty le ky tu / token THAP NHAT tren 43 prompt dev Ch.19 dung lai dung nguyen van (khop prompt_user_sha,
# finetune/ket_qua/ch19/sinh_v2_qwen4b.jsonl, in_tok lan goi dau; do 06/11/2026). Chi dung de cat ngu canh.
KY_TU_MOI_TOKEN = 2.835
MAU_KHONG_QUY_DINH = "Các văn bản không quy định về"
KHONG_QUY_DINH_RX = re.compile(re.escape(MAU_KHONG_QUY_DINH) + r" [^.\n]+\.")
CANH_BAO_KHONG_TRICH = "khong_trich_khi_co_ngu_canh"

SYSTEM_V3 = """Bạn là trợ lý tra cứu pháp luật Việt Nam về bảo vệ dữ liệu cá nhân và an ninh mạng.
QUY TẮC BẮT BUỘC:
1. CHỈ dùng thông tin trong các ĐOẠN LUẬT được cung cấp. Không dùng kiến thức bên ngoài.
2. Trả lời lần lượt từng ý trong CÁC Ý CẦN TRẢ LỜI, theo đúng thứ tự. Ý nào có đoạn luật liên quan thì PHẢI nêu quy định đó kèm mã. Mỗi ý trả lời thẳng (Có/Không, ai, mức nào, cấp nào...). Không đưa ra một kết luận rồi đổi sang kết luận khác.
3. Mỗi câu khẳng định phải kết thúc bằng mã căn cứ trong ngoặc vuông, ví dụ [L91_2025.D23.K1]. Mỗi mã một cặp ngoặc riêng: nhiều mã thì viết [A][B], không viết [A; B]. Chỉ dùng mã có trong ĐOẠN LUẬT.
4. Giữ nguyên các ĐIỀU KIỆN, NGOẠI LỆ và CON SỐ (thời hạn, mức phạt) đúng như đoạn luật. Không làm tròn, không đổi đơn vị. Không thêm chế tài hay hậu quả không có nguyên văn trong đoạn luật.
5. Được áp quy định vào tình huống của người hỏi, nhưng mỗi bước phải kết thúc bằng mã của đoạn luật dùng cho bước đó. Không thêm kiến thức ngoài đoạn luật.
6. Với câu hỏi so sánh, nêu quy định áp dụng cho từng trường hợp rồi mới so sánh.
7. Câu "{mau} <ý đó>." (không kèm mã) CHỈ dùng cho từng ý không có đoạn luật nào liên quan. Không dùng câu này để kết luận cho cả câu hỏi khi đã có ý trả lời được.
8. CHỈ khi không có đoạn luật nào liên quan tới bất kỳ ý nào của câu hỏi, viết đúng câu: "{refusal}" và không viết gì thêm.
9. Trả lời bằng tiếng Việt, ngắn gọn: mỗi ý tối đa 3 câu, toàn bộ câu trả lời tối đa 9 câu. Không đưa lời khuyên ngoài nội dung văn bản.""".format(mau=MAU_KHONG_QUY_DINH, refusal=REFUSAL)

GHI_CHU_CO_NGU_CANH = ("\n(Lưu ý: Có ĐOẠN LUẬT liên quan tới câu hỏi. Với mỗi ý có đoạn luật liên quan, phải nêu quy định đó "
                       "và ghi mã trong ngoặc vuông. Chỉ dùng câu \"" + MAU_KHONG_QUY_DINH + " ...\" cho ý không có đoạn nào "
                       "liên quan.)")


def build_prompt_v3(question, context, as_of=None, cac_y=None):
    """Cung phan ĐOẠN LUẬT / CÂU HỎI nhu build_prompt da chot (ngu canh v1), thay SYSTEM; cac_y (danh sach cau con)
    -> khoi "CÁC Ý CẦN TRẢ LỜI" dat ngay truoc CÂU HỎI."""
    _, user = build_prompt(question, context, as_of)
    if cac_y:
        i = user.rfind("\n\nCÂU HỎI: ")
        khoi = "\n\nCÁC Ý CẦN TRẢ LỜI:\n" + "\n".join(f"{k}. {y}" for k, y in enumerate(cac_y, start=1))
        user = user[:i] + khoi + user[i:]
    return SYSTEM_V3, user


def cau_khong_quy_dinh(text):
    """Cac cau theo mau "Các văn bản không quy định về ...." trong cau tra loi (de loc / dem)."""
    return KHONG_QUY_DINH_RX.findall(text or "")


class LegalQAPlus(LegalQA):
    def __init__(self, config=None, graph=None):
        super().__init__({**CFG_PLUS, **(config or {})}, graph)
        self._trang_thai_plus()

    @classmethod
    def tu(cls, he, **cfg):
        """Dung chung chi muc, do thi, mo hinh da nap cua mot LegalQA (khong nap lai); cfg rieng."""
        obj = cls.__new__(cls)
        obj.__dict__.update(he.__dict__)
        obj.cfg = {**CFG_PLUS, **he.cfg, **cfg}
        obj._trang_thai_plus()
        return obj

    def _trang_thai_plus(self):
        self._cac_y = None           # cau con cua cau hoi dang tra loi (cho khoi CÁC Ý CẦN TRẢ LỜI)
        self._ghi_chu_chat = False   # True o lan sinh lai vi khong_trich_khi_co_ngu_canh
        self._nho_truy_hoi = None    # (khoa, ket qua retrieve) - lan sinh lai khong tach cau / truy hoi lai

    def _bat(self):
        return bool(self.cfg.get("tach_cau")) or self.cfg.get("prompt", "v2") != "v2"

    def _prompt(self, question, ctx, as_of, strict=False, chat=None):
        q = question + (STRICT if strict else "") + (GHI_CHU_CO_NGU_CANH if (self._ghi_chu_chat if chat is None else chat) else "")
        if self.cfg.get("prompt") == "v3":
            return build_prompt_v3(q, ctx, as_of, self._cac_y if self.cfg.get("tach_cau") else None)
        return build_prompt(q, ctx, as_of)

    def _uoc_token(self, system, user):
        return round((len(system) + len(user)) / KY_TU_MOI_TOKEN)

    def _generate(self, question, ctx, as_of, strict=False):
        if not self._bat():
            return super()._generate(question, ctx, as_of, strict)
        if self.cfg["generator"] != "llm":
            return generate_extractive(question, ctx), None
        from llm_backends import call
        system, user = self._prompt(question, ctx, as_of, strict)
        mt = self.cfg["max_tokens_plus"]
        r = call(self.cfg["model"], system, user, mt)
        stop = r.get("stop")
        cat = stop in ("length", "max_tokens") if stop else r["out_tok"] >= mt   # Ollama: done_reason "length"
        return r["text"], {"in_tok": r["in_tok"], "out_tok": r["out_tok"], "ms": r.get("ms"), "tham_so": r["tham_so"],
                           "ky_tu_prompt": len(system) + len(user), "token_uoc_luong": self._uoc_token(system, user),
                           "max_tokens": mt, "stop": stop, "bi_cat_max_tokens": cat,
                           **({"ghi_chu_co_ngu_canh": True} if self._ghi_chu_chat else {})}

    def _cat_theo_num_ctx(self, info, gop):
        """Bo doan tu cuoi danh sach (cau con sau cung truoc) cho toi khi prompt dai nhat (STRICT + ghi chu sinh lai)
        vua num_ctx - max_tokens_plus. Doan tang 1 cua cau con 1 khong bao gio bi cat."""
        ngan_sach = int(os.environ.get("OLLAMA_NUM_CTX", 8192)) - self.cfg["max_tokens_plus"]
        bi_cat = []
        while True:
            s, u = self._prompt(info["text_norm"], [{**c, "text": self.text[c["id"]]} for c in gop], info["as_of"],
                                strict=True, chat=True)
            tok = self._uoc_token(s, u)
            if tok <= ngan_sach:
                return gop, bi_cat, tok, False
            i = next((j for j in range(len(gop) - 1, -1, -1)
                      if not (gop[j]["cau_con"] == 1 and gop[j]["nguon"] == "tang1")), None)
            if i is None:
                return gop, bi_cat, tok, True            # chi con doan tang 1 cua cau con 1 ma van vuot -> ghi lai
            bi_cat.append(gop.pop(i)["id"])

    def retrieve(self, question, as_of=None):
        if not self.cfg.get("tach_cau"):
            self._cac_y = None
            return super().retrieve(question, as_of)
        khoa = (question, as_of)
        if self._nho_truy_hoi and self._nho_truy_hoi[0] == khoa:
            return self._nho_truy_hoi[1]
        info = analyze(question)
        if as_of:
            info["as_of"] = as_of
        status = self.status_at(info["as_of"]) if self.cfg["only_valid"] else self.status
        goi = []

        def llm(system, user):
            from llm_backends import call
            r = call(self.cfg["model"], system, user, self.cfg["max_tokens"])
            goi.append({"in_tok": r["in_tok"], "out_tok": r["out_tok"], "ms": r.get("ms")})
            return r["text"]

        cau_con = rewrite(question, llm) if self.cfg["generator"] == "llm" else [question]
        self._cac_y = cau_con
        m, e = (self.cfg["m_con"], self.cfg["e_con"]) if len(cau_con) > 1 else (self.cfg["m"], self.cfg["e"])
        gop, da_co = [], set()
        for i, cq in enumerate(cau_con, start=1):
            ii = analyze(cq)
            refs = ii["refs"] + [r for r in info["refs"] if r not in ii["refs"]] if i == 1 else ii["refs"]
            for c in build_context(ii["text_truy_hoi"], self.first_stage, self.g, self.ids, status, refs,
                                   m=m, e=e, n_seed=self.cfg["n_seed"],
                                   cfg={"only_valid": self.cfg["only_valid"], **self.cfg.get("do_thi", {})},
                                   entities=ii.get("entities", ())):
                if c["id"] not in da_co:
                    da_co.add(c["id"])
                    gop.append({**c, "cau_con": i})
        gop = gop[:self.cfg["toi_da_doan"]]
        gop, bi_cat, tok, van_vuot = self._cat_theo_num_ctx(info, gop)
        info["p_plus"] = {"cau_con": cau_con, "m": m, "e": e, "doan_bi_cat": bi_cat, "token_uoc_luong": tok,
                          "van_vuot_num_ctx": van_vuot, "goi_tach_cau": goi}
        kq = (info, gop, [{**c, "text": self.text[c["id"]]} for c in gop])
        self._nho_truy_hoi = (khoa, kq)
        return kq

    def answer(self, question, as_of=None):
        if not self._bat():
            return super().answer(question, as_of)
        self._nho_truy_hoi, self._ghi_chu_chat = None, False
        try:
            r = super().answer(question, as_of)
            llm = self.cfg["generator"] == "llm"
            khong_trich = llm and bool(r["context"]) and not r["fallback"] and not r["check"]["trich_dan"]
            sinh_lai_ok = False
            if khong_trich:
                self._ghi_chu_chat = True
                r2 = super().answer(question, as_of)            # dung lai truy hoi da nho, prompt them GHI_CHU_CO_NGU_CANH
                lan_goi = r["usage"]["lan_goi"] + r2["usage"]["lan_goi"]
                if r2["check"]["trich_dan"]:
                    sinh_lai_ok = True
                    r2["first"], r2["tries"] = r["first"], r["tries"] + r2["tries"]
                    r = r2
                r["usage"].update(lan_goi=lan_goi, in_tok=sum(u["in_tok"] for u in lan_goi),
                                  out_tok=sum(u["out_tok"] for u in lan_goi))
                if not sinh_lai_ok:
                    r["check"]["canh_bao"] = r["check"]["canh_bao"] + [(CANH_BAO_KHONG_TRICH, 0, "ngu canh khac rong",
                                                                        "sinh lai van 0 ma can cu")]
        finally:
            self._nho_truy_hoi, self._ghi_chu_chat = None, False
        if llm and not r["fallback"]:
            r["trang_thai"] = "tra_loi" if r["check"]["trich_dan"] else "tu_choi"
        cat = any(u.get("bi_cat_max_tokens") for u in r["usage"]["lan_goi"])
        r["usage"]["max_tokens"] = self.cfg["max_tokens_plus"]
        r["usage"]["bi_cat_max_tokens"] = cat
        r["p_plus"] = {**r["analysis"].get("p_plus", {}), "prompt": self.cfg.get("prompt", "v2"),
                       "max_tokens": self.cfg["max_tokens_plus"], "bi_cat_max_tokens": cat,
                       CANH_BAO_KHONG_TRICH: khong_trich, "sinh_lai_vi_khong_trich": khong_trich,
                       "sinh_lai_co_ma": sinh_lai_ok, "cau_khong_quy_dinh": cau_khong_quy_dinh(r["answer"])}
        return r
