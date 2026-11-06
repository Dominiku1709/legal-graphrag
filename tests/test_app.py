# -*- coding: utf-8 -*-
"""Test giao dien app/app.py bang streamlit AppTest (khong mo trinh duyet), LLM gia, khong can GPU/Ollama."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
st_testing = pytest.importorskip("streamlit.testing.v1")
import chatbot  # noqa: E402
import llm_backends  # noqa: E402


def _llm_gia(model, system, user, max_tokens=600):
    b = user.split("ĐOẠN LUẬT:\n\n", 1)[1].split("\n\nCÂU HỎI:")[0].split("\n\n")[0]
    ma = b.split("]")[0].lstrip("[")
    t = b.split("\n", 1)[1].split(": ", 1)[-1].split(". ")[0].rstrip(".;:") + f" [{ma}]."
    return {"text": t, "in_tok": 100, "out_tok": 20, "ms": 1.0, "tham_so": {"gia": True}}


@pytest.fixture
def at(tmp_path, monkeypatch):
    monkeypatch.setattr(llm_backends, "call", _llm_gia)
    monkeypatch.setattr(chatbot, "ollama_san_sang", lambda *a, **k: (True, "Ollama giả"))
    monkeypatch.setattr(chatbot.ChatBot.__init__, "__defaults__", (tmp_path, True))
    a = st_testing.AppTest.from_file(str(ROOT / "app" / "app.py"), default_timeout=300).run()
    assert not a.exception, a.exception
    a.tmp = tmp_path
    return a


def test_hoi_xem_can_cu_go_loi_phan_hoi(at):
    at.toggle[0].set_value(True).run()                      # che do go loi (co bang ngu canh, gom ca dong do thi)
    at.chat_input[0].set_value("Trường hợp nào công ty được từ chối yêu cầu xóa dữ liệu của tôi?").run()
    assert not at.exception, at.exception
    assert any("Căn cứ" in m.value for m in at.markdown)
    assert any("hiệu lực" in e.label for e in at.expander)
    nut = [b for b in at.button if b.key and b.key.startswith("len_")]
    assert len(nut) == 1
    nut[0].click().run()
    assert not at.exception, at.exception
    assert any("Đã ghi nhận" in c.value for c in at.caption)
    fb = [json.loads(x) for x in open(at.tmp / "feedback.jsonl", encoding="utf-8")]
    assert fb[-1]["diem"] == 1
    # cau thu hai: lich su van hien cau 1 (kem can cu) va nut cau 1 van bi khoa
    at.chat_input[0].set_value("Dữ liệu cá nhân nhạy cảm là gì?").run()
    assert not at.exception, at.exception
    assert len([b for b in at.button if b.key and b.key.startswith("len_")]) == 2


def test_p_plus_go_loi_hien_ke_hoach_va_kiem(at):
    at.toggle[0].set_value(True).run()                      # go loi
    at.toggle[1].set_value(True).run()                      # P+ (LLM gia khong tra JSON -> ke hoach du phong)
    at.chat_input[0].set_value("Thông tin sức khỏe của tôi có được bảo vệ riêng không, bên nào được phép dùng?").run()
    assert not at.exception, at.exception
    cap = " ".join(c.value for c in at.caption)
    assert "K1 đủ ý" in cap and "số lần gọi LLM" in cap
    assert any("kế hoạch dự phòng" in m.value for m in at.markdown)


def test_dau_vao_rong_va_qua_dai(at):
    at.chat_input[0].set_value("   ").run()
    at.chat_input[0].set_value("x" * (chatbot.MAX_KY_TU + 5)).run()
    msg = " ".join(w.value for w in at.warning)
    assert "trống" in msg and "quá giới hạn" in msg
