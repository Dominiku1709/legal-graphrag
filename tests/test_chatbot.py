# -*- coding: utf-8 -*-
"""Test Ch.20: che thong tin ca nhan, ChatBot (LLM gia), du phong khi Ollama tat, nhat ky, phan hoi. Khong can GPU/Ollama."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import chatbot  # noqa: E402
import llm_backends  # noqa: E402


@pytest.mark.parametrize("vao, ra", [
    ("CCCD 079123456789", "CCCD [SỐ GIẤY TỜ]"),
    ("CMND 123456789", "CMND [SỐ GIẤY TỜ]"),
    ("gọi 0901234567", "gọi [SĐT]"),
    ("gọi 090 123 4567", "gọi [SĐT]"),
    ("gọi +84 901 234 567", "gọi [SĐT]"),
    ("gọi 090.123.4567", "gọi [SĐT]"),
    ("mail a.b+c@gmail.com nhé", "mail [EMAIL] nhé"),
])
def test_che_thong_tin(vao, ra):
    assert chatbot.che_thong_tin(vao) == ra


@pytest.mark.parametrize("s", ["Luật 91/2025/QH15", "phạt 20.000.000 đồng", "Nghị định 13/2023/NĐ-CP", "Điều 23 khoản 1",
                               "trong 72 giờ", "L91_2025.D23.K1", "ngày 2026-01-01"])
def test_khong_che_so_hieu_van_ban_va_so_tien(s):
    assert chatbot.che_thong_tin(s) == s


@pytest.fixture(scope="module")
def bot_goc():
    return chatbot.ChatBot(ghi_log=False)       # nap 1 lan (BM25 neu chua co PhoBERT)


@pytest.fixture
def bot(bot_goc, tmp_path, monkeypatch):
    bot_goc.log_dir, bot_goc.ghi_log = tmp_path, True
    monkeypatch.setattr(chatbot, "ollama_san_sang", lambda *a, **k: (True, "gia"))
    return bot_goc


def _llm_gia(text):
    def call(model, system, user, max_tokens=600):
        if text is None:     # trich dung ma + cau dau cua doan dau tien trong prompt
            b = user.split("ĐOẠN LUẬT:\n\n", 1)[1].split("\n\nCÂU HỎI:")[0].split("\n\n")[0]
            ma = b.split("]")[0].lstrip("[")
            t = b.split("\n", 1)[1].split(": ", 1)[-1].split(". ")[0].rstrip(".;:") + f" [{ma}]."
        else:
            t = text
        return {"text": t, "in_tok": 100, "out_tok": 20, "ms": 1.0, "tham_so": {"gia": True}}
    return call


def test_tra_loi_co_trich_dan_va_ghi_log_da_che(bot, monkeypatch):
    monkeypatch.setattr(llm_backends, "call", _llm_gia(None))
    r = bot.hoi("Tôi tên A, SĐT 0901234567. Bị lộ dữ liệu khách hàng thì phải báo cho ai?")
    assert r["trang_thai"] == "tra_loi" and r["bo_sinh"] == "llm" and r["citations"]
    assert all(c["id"] in r["hieu_luc"] for c in r["citations"])
    log = [json.loads(x) for x in open(bot.log_dir / "qa_log.jsonl", encoding="utf-8")]
    assert log[-1]["id"] == r["id"] and "0901234567" not in json.dumps(log[-1], ensure_ascii=False)
    assert "[SĐT]" in log[-1]["cau_hoi"] and log[-1]["ma_can_cu"] == r["check"]["trich_dan"]
    assert not {"ip", "IP", "user"} & set(log[-1])


def test_ma_bia_bi_chan_roi_du_phong(bot, monkeypatch):
    monkeypatch.setattr(llm_backends, "call", _llm_gia("Phải báo trong 72 giờ [L91_2025.D99.K9]."))
    r = bot.hoi("Bị lộ dữ liệu khách hàng thì phải báo cho ai trong bao lâu?")
    assert r["tries"] == 2 and r["fallback"] and r["trang_thai"] == "du_phong"
    assert "L91_2025.D99.K9" not in r["answer"]


def test_ollama_tat_tu_chuyen_trich_nguyen_van(bot, monkeypatch):
    monkeypatch.setattr(chatbot, "ollama_san_sang", lambda *a, **k: (False, "Không kết nối được Ollama"))
    r = bot.hoi("Dữ liệu cá nhân nhạy cảm là gì?")
    assert r["bo_sinh"] == "extractive" and r["canh_bao_he_thong"] and bot.he.cfg["generator"] == "llm"


def test_llm_loi_giua_chung_van_tra_loi(bot, monkeypatch):
    def hong(*a, **k):
        raise TimeoutError("het thoi gian")
    monkeypatch.setattr(llm_backends, "call", hong)
    r = bot.hoi("Dữ liệu cá nhân nhạy cảm là gì?")
    assert r["bo_sinh"] == "extractive" and "TimeoutError" in r["canh_bao_he_thong"][0]


@pytest.mark.parametrize("q", ["", "   ", "x" * (chatbot.MAX_KY_TU + 1)])
def test_dau_vao_khong_hop_le(bot, q):
    assert "loi_dau_vao" in bot.hoi(q)


def test_phan_hoi(bot):
    bot.phan_hoi("abc", 1)
    bot.phan_hoi("abc", -1, ghi_chu="sai, gọi tôi 0901234567")
    rows = [json.loads(x) for x in open(bot.log_dir / "feedback.jsonl", encoding="utf-8")]
    assert [r["diem"] for r in rows[-2:]] == [1, -1] and "[SĐT]" in rows[-1]["ghi_chu"]
    with pytest.raises(ValueError):
        bot.phan_hoi("abc", 5)


def test_cau_hinh_demo_dung_cau_hinh_da_chot(bot_goc):
    """Cau hinh chatbot = cau hinh he thong da chay Ch.18-19 (ch18_graphrag_dev.he_thong), tru phan sinh / log / vector."""
    sys.path.insert(0, str(ROOT / "finetune"))
    from ch18_graphrag_dev import he_thong
    he19, _ = he_thong()
    bo = {"generator", "model", "log", "dense_model", "dense_index"}
    assert {k: v for k, v in bot_goc.he.cfg.items() if k not in bo} == {k: v for k, v in he19.cfg.items() if k not in bo}
    cfg = bot_goc.he.cfg
    assert (cfg["m"], cfg["e"], cfg["n_seed"]) == (5, 3, 3) and (cfg["rrf_k"], cfg["rrf_n"], cfg["rrf_w"]) == (10, 50, 2.0)
    assert cfg["model"] == "ollama:qwen3.5:4b" and cfg["only_valid"] and cfg["bm25"]
    import answer_gen
    assert answer_gen.PROMPT_VERSION == "v2"
