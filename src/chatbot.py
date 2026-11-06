# -*- coding: utf-8 -*-
"""chatbot.py - Chuong 20: lop bao LegalQA cho chatbot (giao dien Streamlit app/app.py; sau nay la backend API).

KHONG sua pipeline.py (code da chot o Ch.18-19, dung cho Ch.21). File nay chi:
  - cau_hinh_demo(): cau hinh DA CHOT (cau_hinh_phan_iv = RRF(BM25, F1-D2-s42) + GraphRAG m5/e3/n_seed3, Qwen3.5-4B,
    prompt v2). Khac Kaggle DUY NHAT: keep_alive 30m (giu mo hinh trong GPU cho nhanh) - cau hinh DEMO, ghi trong log.
  - tu chuyen sang "trich nguyen van" khi Ollama khong chay / loi (muc 20.5 "chuan bi cho su co"), bao ro cho nguoi dung.
  - nhat ky theo muc 20.4: chi luu cau hoi, cau tra loi, ma can cu, thoi gian (+ trang thai ky thuat); KHONG luu IP,
    khong tai khoan; che so dien thoai / so giay to / email NGAY KHI GHI.
"""
import json
import os
import re
import time
import uuid
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MO_HINH_LLM = "ollama:qwen3.5:4b"
MO_HINH_PHOBERT = "F1-D2-s42"
LOG_DIR = ROOT / "logs"
HAN_XOA_LOG = "2026-12-31"        # han luu nhat ky (muc 20.4) - NHOM XAC NHAN; scripts/xoa_log.py xoa sau ngay nay
MAX_KY_TU = 1000                  # cau hoi dai hon -> yeu cau rut gon (tranh prompt qua dai)

# Tham so LLM nhu Ch.19 (llm_backends doc tu bien moi truong). setdefault: nguoi chay co the dat khac truoc khi mo app.
os.environ.setdefault("LLM_SEED", "42")
os.environ.setdefault("OLLAMA_NUM_CTX", "8192")
os.environ.setdefault("OLLAMA_REQ_KEEP_ALIVE", "30m")

# ---- che thong tin ca nhan (muc 20.4) -------------------------------------------------------------------------
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
_SDT = re.compile(r"(?<![\w.])(?:\+84|0084|0)(?:[\s.-]?\d){9,10}(?![\w])")          # 0901234567, 090 123 4567, +84 901...
_GIAY_TO = re.compile(r"(?<![\w/.])(?:\d{12}|\d{9})(?![\w/])")                      # CCCD 12 so, CMND 9 so


def che_thong_tin(s):
    """Che email, so dien thoai, so CCCD/CMND. Khong dung toi so hieu van ban (91/2025/QH15) hay so tien (20.000.000)."""
    if not s:
        return s
    s = _EMAIL.sub("[EMAIL]", s)
    s = _SDT.sub("[SĐT]", s)
    return _GIAY_TO.sub("[SỐ GIẤY TỜ]", s)


# ---- cau hinh ----------------------------------------------------------------------------------------------------
def cau_hinh_demo():
    """-> (config cho LegalQA, ghi_chu). Neu chua co PhoBERT F1-D2-s42 hoac chi muc -> tang 1 chi BM25 (bao ro)."""
    import pipeline
    cfg = {**pipeline.cau_hinh_phan_iv(MO_HINH_PHOBERT), "generator": "llm", "model": MO_HINH_LLM, "log": None,
           "only_valid": True}
    ghi_chu = []
    if not (Path(cfg["dense_model"]) / "config.json").exists() or not (Path(cfg["dense_index"]) / "faiss.index").exists():
        cfg.update(dense_model=None, dense_index=None)
        ghi_chu.append(f"Chưa có mô hình PhoBERT {MO_HINH_PHOBERT} (finetune/models/) hoặc chỉ mục FAISS → tầng 1 chỉ dùng "
                       "BM25, KHÁC cấu hình đã chốt (RRF BM25 + PhoBERT). Chỉ dùng để thử giao diện.")
    return cfg, ghi_chu


def ollama_san_sang(model=MO_HINH_LLM, timeout=3):
    """-> (True/False, thong bao). Kiem tra may chu Ollama chay va da co mo hinh."""
    import urllib.request
    base = os.environ.get("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
    if not base.startswith("http"):
        base = "http://" + base
    try:
        with urllib.request.urlopen(base + "/api/tags", timeout=timeout) as f:
            ten = [m.get("name") for m in json.loads(f.read()).get("models", [])]
    except Exception as e:  # noqa: BLE001
        return False, f"Không kết nối được Ollama ({base}): {type(e).__name__}. Hãy mở Ollama."
    can = model.split(":", 1)[1]
    if can not in ten and can + ":latest" not in ten:
        return False, f"Ollama chưa có mô hình {can}. Chạy: ollama pull {can}"
    return True, f"Ollama sẵn sàng ({can})"


# ---- can cu day du de hien thi (Ch.20, sua 25/10/2026) -----------------------------------------------------------
_DON_VI = None


def can_cu_day_du(uid):
    """Hien thi mot can cu KHONG mat nghia: {dieu: ten Dieu, cau_dan: [cau dan cac cap cha (khoan) neu la diem],
    noi_dung: van ban chinh no, muc_con: [cac diem / khoan con neu doan chi co cau dan]}."""
    global _DON_VI
    if _DON_VI is None:
        from passages import load_units
        _DON_VI = {u["id"]: u for u in load_units()}
    import answer_gen
    u = _DON_VI.get(uid)
    if not u:
        return {"dieu": "", "cau_dan": [], "noi_dung": "", "muc_con": []}
    dieu, cau_dan, p = "", [], u.get("parent_id")
    if u.get("level") == "dieu":
        dieu = u.get("heading") or ""
    while p in _DON_VI:
        cha = _DON_VI[p]
        if cha.get("level") == "dieu":
            dieu = cha.get("heading") or dieu
        elif cha.get("lead"):
            cau_dan.insert(0, cha["lead"])
        p = cha.get("parent_id")
    noi_dung = (u.get("text") or u.get("lead") or "").strip()
    con = answer_gen.cac_muc_con(uid, gioi_han=100000) if answer_gen.chi_co_cau_dan(noi_dung) else []
    return {"dieu": dieu, "cau_dan": cau_dan, "noi_dung": noi_dung, "muc_con": con}


# ---- chatbot -----------------------------------------------------------------------------------------------------
class ChatBot:
    def __init__(self, log_dir=LOG_DIR, ghi_log=True):
        import pipeline
        self.cfg, self.ghi_chu = cau_hinh_demo()
        self.he = pipeline.LegalQA(self.cfg)
        self._he_plus = None              # P+ (thu nghiem): tao khi can, dung chung chi muc / do thi / mo hinh voi self.he
        self.log_dir = Path(log_dir)
        self.ghi_log = ghi_log

    @property
    def he_plus(self):
        if self._he_plus is None:
            from pipeline_plus import LegalQAPlus
            self._he_plus = LegalQAPlus.tu(self.he, tach_cau=True, prompt="v3")
        return self._he_plus

    @property
    def dung_phobert(self):
        return self.he.dense is not None

    def hoi(self, cau_hoi, bo_sinh="llm", p_plus=False):
        """-> dict ket qua cua LegalQA.answer + {id, bo_sinh, canh_bao_he_thong, hieu_luc (theo ngay ap dung)}.
        bo_sinh: "llm" (Qwen) | "extractive" (trich nguyen van, khong can GPU).
        p_plus: True -> LegalQAPlus (tach cau + prompt v3, thu nghiem); False (mac dinh) -> LegalQA da chot."""
        he = self.he_plus if p_plus else self.he
        cau_hoi = (cau_hoi or "").strip()
        if not cau_hoi:
            return {"loi_dau_vao": "Câu hỏi trống. Hãy nhập câu hỏi về Luật Bảo vệ dữ liệu cá nhân hoặc An ninh mạng."}
        if len(cau_hoi) > MAX_KY_TU:
            return {"loi_dau_vao": f"Câu hỏi dài {len(cau_hoi)} ký tự, quá giới hạn {MAX_KY_TU}. Hãy rút gọn."}
        canh_bao = []
        if bo_sinh == "llm":
            ok, tb = ollama_san_sang(self.cfg["model"])
            if not ok:
                bo_sinh = "extractive"
                canh_bao.append(tb + " → đang dùng chế độ trích nguyên văn.")
        he.cfg["generator"] = bo_sinh
        try:
            r = he.answer(cau_hoi)
        except Exception as e:  # noqa: BLE001  (LLM loi giua chung: het thoi gian, mat ket noi...)
            if bo_sinh != "llm":
                raise
            canh_bao.append(f"Lỗi khi gọi mô hình ngôn ngữ ({type(e).__name__}) → đang dùng chế độ trích nguyên văn.")
            bo_sinh = "extractive"
            he.cfg["generator"] = "extractive"
            r = he.answer(cau_hoi)
        finally:
            he.cfg["generator"] = "llm"
        r["id"] = uuid.uuid4().hex[:12]
        r["bo_sinh"] = bo_sinh
        r["canh_bao_he_thong"] = canh_bao
        r["hieu_luc"] = {c["id"]: self.he.valid_at(c["id"], r["as_of"]) for c in r["citations"]}
        r["can_cu_day_du"] = {c["id"]: can_cu_day_du(c["id"]) for c in r["citations"]}
        if self.ghi_log:
            self._ghi("qa_log.jsonl", {
                "id": r["id"], "thoi_gian": datetime.now().isoformat(timespec="seconds"),
                "cau_hoi": che_thong_tin(cau_hoi), "cau_tra_loi": che_thong_tin(r["answer"]),
                "ma_can_cu": r["check"]["trich_dan"], "trang_thai": r["trang_thai"], "bo_sinh": bo_sinh,
                "tries": r["tries"], "fallback": r["fallback"], "loi_kiem_tra": sorted({e[0] for e in r["check"]["loi"]}),
                "ms": r["ms"], "keep_alive": os.environ.get("OLLAMA_REQ_KEEP_ALIVE"), **({"p_plus": True} if p_plus else {}),
                "tang1": "RRF(BM25,PhoBERT)" if self.dung_phobert else "BM25"})
        return r

    def phan_hoi(self, id_tra_loi, diem, ghi_chu=None):
        """Nut 👍 (diem = 1) / 👎 (diem = -1). Chi luu id cau tra loi (noi voi qa_log), diem, thoi gian, ghi chu (da che)."""
        if diem not in (1, -1):
            raise ValueError("diem phai la 1 hoac -1")
        if self.ghi_log:
            self._ghi("feedback.jsonl", {"id": id_tra_loi, "diem": diem, "thoi_gian": datetime.now().isoformat(timespec="seconds"),
                                         **({"ghi_chu": che_thong_tin(ghi_chu)} if ghi_chu else {})})

    def _ghi(self, ten, rec):
        self.log_dir.mkdir(parents=True, exist_ok=True)
        with open(self.log_dir / ten, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    import sys
    bot = ChatBot(ghi_log=False)
    print("\n".join(bot.ghi_chu) or "Cấu hình đã chốt (RRF BM25 + PhoBERT, GraphRAG, Qwen3.5-4B)")
    t0 = time.time()
    r = bot.hoi(" ".join(sys.argv[1:]) or "Bị lộ dữ liệu khách hàng thì phải báo cho ai trong bao lâu?")
    print(json.dumps({k: r.get(k) for k in ("trang_thai", "bo_sinh", "canh_bao_he_thong", "answer", "ms")}, ensure_ascii=False,
                     indent=1))
