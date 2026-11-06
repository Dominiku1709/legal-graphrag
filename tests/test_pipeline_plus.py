# -*- coding: utf-8 -*-
"""Test P+ theo docs/p_plus/dac_ta.md muc 8 (LLM gia, BM25; khong --gia_vector, khong doc qa_test.jsonl).
  B2 tim theo y; B3 prompt + tach_theo_y; B4 K1-K3, tim lai, sinh lai chat, du phong theo y, <= max_goi_llm, trang thai;
  hoi quy: P+ tat -> giong het LegalQA tren 5 cau dev dau (chi kiem tra code, khong bao cao)."""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import llm_backends  # noqa: E402
import pipeline  # noqa: E402
import pipeline_plus as pp  # noqa: E402
from query_rewrite import SYSTEM_HIEU  # noqa: E402

DEV5 = [json.loads(x) for x in open(ROOT / "data/qa/qa_dev.jsonl", encoding="utf-8") if x.strip()][:5]
CFG = {**pipeline.cau_hinh_phan_iv("F1-D2-s42"), "dense_model": None, "dense_index": None, "generator": "llm", "log": None}
Q = "lộ số điện thoại thì báo ai, bên làm lộ bị xử lý thế nào"
TV = ["thông báo vi phạm bảo vệ dữ liệu cá nhân", "nghĩa vụ của bên kiểm soát dữ liệu khi xảy ra vi phạm"]


def y(i, tv, loai="nghia_vu", trong_luat=True):
    return {"noi_dung": f"nội dung ý {i}", "truy_van": tv, "loai": loai, "trong_luat": trong_luat}


@pytest.fixture(scope="module")
def he():
    return pipeline.LegalQA(CFG)


def cau_dung(user):
    """Cau co ma, chep nguyen van dong noi dung dau tien cua doan dau trong ngu canh -> qua E1-E8."""
    m = re.search(r"^\[([A-Za-z0-9_.]+)\] \(thuộc[^\n]*\n(.*?)(?=\n\n|\Z)", user, re.M | re.S)
    dong = m.group(2).splitlines()[0].split(" > ")[-1]                 # "Ten VB > Dieu ... > Khoan 1: <noi dung>"
    s = re.split(r"(?<=[.!?;:])\s", dong.split(": ", 1)[-1].strip())[0].rstrip(".;:")
    return f"{s} [{m.group(1)}]."


def llm(ke_hoach, tra_loi, ghi):
    """ke_hoach: dict | str cho B1; tra_loi(user, lan, chat) -> text cho B3. ghi: list (buoc, user, max_tokens)."""
    def call(model, system, user, max_tokens=600):
        if system == SYSTEM_HIEU:
            ghi.append(("hieu", user, max_tokens))
            t = ke_hoach if isinstance(ke_hoach, str) else json.dumps(ke_hoach, ensure_ascii=False)
        else:
            assert system == pp.SYSTEM_V3
            lan = sum(1 for g in ghi if g[0] == "tra_loi")
            ghi.append(("tra_loi", user, max_tokens))
            t = tra_loi(user, lan, pp.GHI_CHU_CHAT in user)
        return {"text": t, "in_tok": 100, "out_tok": 10, "ms": 1.0, "tham_so": {"gia": True}}
    return call


def chay(he, monkeypatch, ke_hoach, tra_loi, **cfg):
    ghi = []
    monkeypatch.setattr(llm_backends, "call", llm(ke_hoach, tra_loi, ghi))
    r = pp.LegalQAPlus.tu(he, tach_cau=True, prompt="v3", **cfg).answer(Q)
    return r, ghi


def tot(user, lan, chat):
    return "Ý 1: nội dung ý 1\n" + cau_dung(user)


# ---------------- hoi quy ----------------
def test_co_tat_giong_het_legalqa(he, monkeypatch):
    plus = pp.LegalQAPlus.tu(he)
    assert plus.cfg["tach_cau"] is False
    for q in DEV5:
        a, b = [], []
        for ghi in (a, b):
            monkeypatch.setattr(llm_backends, "call", lambda m, s, u, mt=600, g=ghi: (
                g.append((s, u, mt)) or {"text": "Không tìm thấy.", "in_tok": 1, "out_tok": 1, "ms": 1.0, "tham_so": {}}))
            (he if ghi is a else plus).answer(q["question"], as_of=q.get("as_of"))
        assert a == b and a, q["qid"]
    for q in DEV5:
        assert he.retrieve(q["question"], q.get("as_of"))[1] == plus.retrieve(q["question"], q.get("as_of"))[1]


def test_prompt_v3_ma_tach_cau_tat_van_la_p(he, monkeypatch):
    ghi = []
    monkeypatch.setattr(llm_backends, "call", lambda m, s, u, mt=600: (
        ghi.append(s) or {"text": "x", "in_tok": 1, "out_tok": 1, "ms": 1.0, "tham_so": {}}))
    r = pp.LegalQAPlus.tu(he, prompt="v3").answer(Q)
    assert "p_plus" not in r and all(s != pp.SYSTEM_V3 and s != SYSTEM_HIEU for s in ghi)


def test_khoi_tao_rieng_co_tat_giong_het(he):
    plus = pp.LegalQAPlus(CFG)
    for q in DEV5:
        assert he.retrieve(q["question"], q.get("as_of"))[1] == plus.retrieve(q["question"], q.get("as_of"))[1], q["qid"]


# ---------------- B2 ----------------
def test_gop_theo_y_gioi_han_doan(he, monkeypatch):
    kh = {"pham_vi": "mot_phan", "y": [y(1, TV), y(2, ["xử phạt hành vi làm lộ, mất dữ liệu cá nhân"], "phat"),
                                        y(3, ["quyền của chủ thể dữ liệu yêu cầu xóa dữ liệu cá nhân"], "quyen"),
                                        y(4, ["xóa vĩnh viễn hình ảnh trên mạng xã hội"], "khac", False)]}
    r, _ = chay(he, monkeypatch, kh, tot)
    ctx = r["context"]
    so = [int(c["y_id"]) for c in ctx]
    assert so == sorted(so) and len(ctx) <= 12
    assert all(so.count(i) <= 4 for i in (1, 2, 3)) and so.count(4) <= 2
    assert len({c["id"] for c in ctx}) == len(ctx)
    assert all(c["nguon"] == "tang1" for c in ctx if c["y_id"] == "4")      # y ngoai luat: 2 doan tang 1
    assert set(r["p_plus"]["ngu_canh_theo_y"]) == {"1", "2", "3", "4"}


def test_toi_da_12_doan(he, monkeypatch):
    kh = {"pham_vi": "trong", "y": [y(1, ["thông báo vi phạm bảo vệ dữ liệu cá nhân"]), y(2, ["mức phạt tiền xử lý dữ liệu cá nhân"], "phat"),
                                     y(3, ["hành vi bị nghiêm cấm trên không gian mạng"], "cam"),
                                     y(4, ["quyền của chủ thể dữ liệu được biết"], "quyen")]}
    r, _ = chay(he, monkeypatch, kh, tot, max_doan=5)
    assert len(r["context"]) == 5


def test_bo_trung_giu_y_dau(he, monkeypatch):
    kh = {"pham_vi": "trong", "y": [y(1, TV[:1]), y(2, TV[:1])]}            # 2 y cung truy van -> doan cua y 2 trung y 1
    r, _ = chay(he, monkeypatch, kh, tot)
    assert all(c["y_id"] == "1" for c in r["context"])
    assert any("2" in c["y_phu"] for c in r["context"])
    assert r["p_plus"]["ngu_canh_theo_y"]["2"]                              # y 2 van "co ngu canh" (qua y_phu)


def test_y_phat_chieu_vao_chi_giu_nghi_dinh(he, monkeypatch):
    nd = sorted(i for i in he.ids if i.startswith("ND330_2026.D4"))[:3]
    luat = sorted(i for i in he.ids if i.startswith("L91_2025.D7"))[0]
    goi = []

    def expand_gia(seeds, g, ids, cfg, first=(), entities=()):
        goi.append((list(seeds), cfg.get("chieu_vao")))
        return [(luat, {"hat_giong": seeds[0], "chieu": "vao", "qua": luat}),
                (nd[0], {"hat_giong": seeds[0], "chieu": "ra", "qua": nd[0]})] + \
               [(u, {"hat_giong": seeds[0], "chieu": "vao", "qua": u}) for u in nd]
    monkeypatch.setattr(pp, "expand", expand_gia)
    kh = {"pham_vi": "trong", "y": [y(1, TV[:1]), y(2, ["xử phạt hành vi làm lộ, mất dữ liệu cá nhân"], "phat")]}
    r, _ = chay(he, monkeypatch, kh, tot)
    assert len(goi) == 1 and goi[0][1] is True and len(goi[0][0]) == 2      # chi y phat, 2 hat giong, chieu vao
    vao = [c for c in r["context"] if isinstance(c.get("ly_do"), dict) and c["ly_do"].get("chieu") == "vao_phat"]
    assert vao and len(vao) <= 2 and all(c["id"].startswith("ND") and c["y_id"] == "2" for c in vao)
    assert luat not in {c["id"] for c in vao}


@pytest.mark.parametrize("ke_hoach", [{"pham_vi": "trong", "y": [{"noi_dung": Q, "truy_van": [Q], "loai": "khac", "trong_luat": True}]},
                                      "JSON hong"])
def test_mot_y_truy_van_trung_cau_goc_giong_p(he, monkeypatch, ke_hoach):
    r, _ = chay(he, monkeypatch, ke_hoach, tot)
    assert [c["id"] for c in r["context"]] == [c["id"] for c in he.retrieve(Q)[1]]
    assert r["p_plus"]["ke_hoach_du_phong"] is (ke_hoach == "JSON hong")


# ---------------- B3 ----------------
def test_prompt_b3_co_khoi_cac_y_va_ghi_chu_thuoc_y(he, monkeypatch):
    kh = {"pham_vi": "trong", "y": [y(1, TV[:1]), y(2, ["xử phạt hành vi làm lộ, mất dữ liệu cá nhân"], "phat")]}
    r, ghi = chay(he, monkeypatch, kh, tot)
    u = [g for g in ghi if g[0] == "tra_loi"][0][1]
    assert u.startswith("CÁC Ý CẦN TRẢ LỜI:\nÝ 1: nội dung ý 1\nÝ 2: nội dung ý 2\n\nĐOẠN LUẬT:\n\n")
    assert re.search(r"^\[[^\]]+\] \(thuộc Ý 1", u, re.M) and re.search(r"^\[[^\]]+\] \(thuộc Ý 2", u, re.M)
    assert "\n\nCÂU HỎI: " + pipeline.analyze(Q)["text_norm"] in u and u.endswith("TRẢ LỜI:")
    assert ghi[0][2] == 600 and all(g[2] == 900 for g in ghi[1:])          # B1 600, moi lan B3 max_tokens_plus 900


def test_tach_theo_y():
    t = "Ý 1: a\nCó [A.B].\nÝ 2. b\nKhông.\nÝ 3: c\nCác văn bản không quy định về c."
    khoi, phan_y = pp.tach_theo_y(t)
    assert phan_y and list(khoi) == ["1", "2", "3"] and khoi["1"] == "Ý 1: a\nCó [A.B]." and khoi["3"].endswith("về c.")
    khoi, phan_y = pp.tach_theo_y("Ý 1: a\nCó [A.B].\nÝ 3: c\nx")
    assert phan_y and list(khoi) == ["1", "3"]
    assert pp.tach_theo_y("Có [A.B]. Không có dòng ý.") == ({}, False)


# ---------------- B4 ----------------
def test_dong_y_khong_bi_w1_va_tra_loi(he, monkeypatch):
    r, ghi = chay(he, monkeypatch, {"pham_vi": "trong", "y": [y(1, TV[:1])]}, tot)
    assert r["trang_thai"] == "tra_loi" and r["check"]["dat"] and r["citations"]
    assert not any(w[0] == "W1" and str(w[3]).startswith("Ý") for w in r["check"]["canh_bao"])
    assert r["p_plus"]["kiem"] == {"K1": True, "K2_y_thieu": [], "K3": True, "phan_y": True}
    assert r["p_plus"]["so_lan_goi_llm"] == 2 == len(ghi)


def test_k2_tim_lai_bang_truy_van_chua_dung_dung_1_lan(he, monkeypatch):
    def tl(user, lan, chat):
        return "Ý 1: nội dung ý 1\nCó quy định về việc này." if lan == 0 else tot(user, lan, chat)
    r, ghi = chay(he, monkeypatch, {"pham_vi": "trong", "y": [y(1, TV)]}, tl)
    assert r["p_plus"]["kiem_ban_nhap"]["K2_y_thieu"] == ["1"] and r["p_plus"]["tim_lai"] == ["1"]
    # B2 da dung ca 2 truy van cua y (dac ta 3.1) -> truy van chua dung tiep theo la noi_dung cua y (5.2.2)
    assert r["p_plus"]["truy_van_da_dung"]["1"] == TV + ["nội dung ý 1"]
    assert [g[0] for g in ghi].count("tra_loi") == 2 and r["trang_thai"] == "tra_loi" and r["tries"] == 2


def test_k2_het_truy_van_dung_noi_dung_y(he, monkeypatch):
    calls = []

    def tl(user, lan, chat):
        calls.append(lan)
        return "Ý 1: nội dung ý 1\nCó quy định về việc này." if lan == 0 else tot(user, lan, chat)
    r, _ = chay(he, monkeypatch, {"pham_vi": "trong", "y": [y(1, TV[:1])]}, tl)
    assert r["p_plus"]["truy_van_da_dung"]["1"] == [TV[0], "nội dung ý 1"]


def test_k3_khong_k2_sinh_lai_chat(he, monkeypatch):
    def tl(user, lan, chat):
        return tot(user, lan, chat) if chat else "Ý 1: nội dung ý 1\nCác văn bản không quy định về nội dung ý 1."
    r, ghi = chay(he, monkeypatch, {"pham_vi": "mot_phan", "y": [y(1, TV[:1], "khac", False)]}, tl)
    assert r["p_plus"]["kiem_ban_nhap"]["K3"] is False and not r["p_plus"]["kiem_ban_nhap"]["K2_y_thieu"]
    assert r["p_plus"]["sinh_lai_chat"] and r["usage"]["lan_goi"][-1].get("chat") is True
    assert r["trang_thai"] == "tra_loi" and len(ghi) == 3


def test_loi_e_du_phong_theo_y(he, monkeypatch):
    bia = lambda user, lan, chat: "Ý 1: nội dung ý 1\nPhải báo trong 72 giờ [L91_2025.D99.K9].\nÝ 2: nội dung ý 2\nKhông rõ."
    kh = {"pham_vi": "mot_phan", "y": [y(1, TV[:1]), y(2, ["xóa vĩnh viễn hình ảnh trên mạng xã hội"], "khac", False)]}
    r, ghi = chay(he, monkeypatch, kh, bia)
    assert r["fallback"] and r["trang_thai"] == "du_phong" and r["p_plus"]["sinh_lai_chat"]
    khoi, _ = pp.tach_theo_y(r["answer"])
    assert re.search(r"\[[A-Za-z0-9_.]+\]", khoi["1"])                       # y trong luat: trich nguyen van co ma
    assert pp.cau_mau_khong_quy_dinh("nội dung ý 2") in khoi["2"] and not re.search(r"\[", khoi["2"])
    assert r["check"]["dat"] and len(ghi) == 3                              # B1 + nhap + sinh lai chat


def test_moi_nhanh_khong_qua_4_lan_goi(he, monkeypatch):
    def tl(user, lan, chat):                                                # nhap: K2 (y 1 khong ma) + E1 (y 2 bia ma)
        return "Ý 1: nội dung ý 1\nCó quy định.\nÝ 2: nội dung ý 2\nPhạt [L91_2025.D99.K9]."
    kh = {"pham_vi": "trong", "y": [y(1, TV), y(2, ["xử phạt hành vi làm lộ, mất dữ liệu cá nhân"], "phat")]}
    r, ghi = chay(he, monkeypatch, kh, tl)
    assert len(ghi) == 4 == r["p_plus"]["so_lan_goi_llm"]                   # B1 + nhap + tim lai + chat
    assert r["p_plus"]["tim_lai"] == ["1"] and r["p_plus"]["sinh_lai_chat"] and r["trang_thai"] == "du_phong"
    r, ghi = chay(he, monkeypatch, kh, tl, max_goi_llm=3)
    assert len(ghi) == 3 and r["p_plus"]["tim_lai"] == ["1"] and not r["p_plus"]["sinh_lai_chat"] and r["fallback"]


def test_tu_choi_khi_khong_cau_nao_co_ma(he, monkeypatch):
    mau = lambda user, lan, chat: "Ý 1: nội dung ý 1\nCác văn bản không quy định về nội dung ý 1."
    r, ghi = chay(he, monkeypatch, {"pham_vi": "ngoai", "y": [y(1, TV[:1], "khac", False)]}, mau)
    assert r["trang_thai"] == "tu_choi" and not r["citations"] and not r["fallback"]
    assert r["p_plus"]["kiem"]["K3"] is False and len(ghi) == 3            # K3 -> sinh lai chat 1 lan, giu, ghi co
    assert r["p_plus"]["cau_khong_quy_dinh"] == ["Các văn bản không quy định về nội dung ý 1."]


def test_k1_thieu_y_sinh_lai_chat_roi_giu(he, monkeypatch):
    kh = {"pham_vi": "trong", "y": [y(1, TV[:1]), y(2, ["quyền của chủ thể dữ liệu yêu cầu xóa dữ liệu cá nhân"], "quyen")]}
    r, ghi = chay(he, monkeypatch, kh, tot)                                  # chi tra loi Y 1 -> K1 sai
    assert r["p_plus"]["kiem"]["K1"] is False and r["p_plus"]["sinh_lai_chat"]
    assert r["trang_thai"] == "tra_loi" and not r["fallback"] and len(ghi) == 3


def test_max_tokens_va_co_cat(he, monkeypatch):
    ghi = []
    goc = llm({"pham_vi": "trong", "y": [y(1, TV[:1])]}, tot, ghi)
    monkeypatch.setattr(llm_backends, "call", lambda m, s, u, mt=600: {**goc(m, s, u, mt), **({"stop": "length"} if s == pp.SYSTEM_V3 else {})})
    r = pp.LegalQAPlus.tu(he, tach_cau=True).answer(Q)
    assert r["usage"]["max_tokens"] == 900 and r["usage"]["bi_cat_max_tokens"] and r["p_plus"]["bi_cat_max_tokens"]


def test_khong_co_llm_chay_nhu_p(he, monkeypatch):
    plus = pp.LegalQAPlus.tu(he, tach_cau=True, generator="extractive")
    he2 = pp.LegalQAPlus.tu(he, generator="extractive")
    r = plus.answer(Q)
    assert r["answer"] == he2.answer(Q)["answer"] and r["p_plus"]["ke_hoach_du_phong"]


def test_system_v3_dung_dac_ta():
    assert pp.SYSTEM_V3.startswith("Bạn là trợ lý tra cứu pháp luật Việt Nam về bảo vệ dữ liệu cá nhân và an ninh mạng.\nBạn nhận:")
    assert '2. Trả lời lần lượt TỪNG Ý, đúng thứ tự, mỗi ý mở đầu bằng dòng "Ý <số>: <nội dung ý>".' in pp.SYSTEM_V3
    assert "7. Toàn bộ câu trả lời tối đa 12 câu, tiếng Việt." in pp.SYSTEM_V3 and pipeline.REFUSAL in pp.SYSTEM_V3


@pytest.mark.skipif(not (ROOT / "finetune/models/F1-D2-s42/model.safetensors").exists()
                    or not (ROOT / "data/qa_bo_sung/qa_moi.jsonl").exists(),
                    reason="may khong co mo hinh / tep rieng trong danh sach chot")
def test_khong_sua_file_da_chot():
    import subprocess
    r = subprocess.run([sys.executable, "-s", str(ROOT / "scripts/ma_bam_chot.py"), "--kiem"], capture_output=True, text=True,
                       encoding="utf-8", cwd=ROOT)
    assert r.returncode == 0, r.stdout[-500:]
