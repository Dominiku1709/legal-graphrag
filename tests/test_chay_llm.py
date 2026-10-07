"""Duong ong goi LLM (chay_llm.run_one) voi LLM GIA: kiem tra B0/B1/P chay du, P sinh lai roi du phong khi LLM sai,
va so token/tham so duoc ghi lai. Khong goi mang."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "thu_nghiem")]
import llm_backends  # noqa: E402

pytestmark = pytest.mark.skipif(not (ROOT / "data" / "graph" / "nodes.csv").exists(), reason="can data/graph")


@pytest.fixture(scope="module")
def he():
    import json
    from pipeline import LegalQA
    sysP = LegalQA({"generator": "llm", "model": "gia:llm", "log": None})
    docs = json.loads((ROOT / "data" / "corpus" / "documents.json").read_text(encoding="utf-8"))
    return sysP, docs


def fake(answer_fn):
    def call(model, system, user, max_tokens=600):
        return {"text": answer_fn(system, user), "in_tok": len(user) // 4, "out_tok": 20, "ms": 1.0, "stop": "end",
                "tham_so": {"gia_lap": True}, "model": model}
    return call


Q = {"qid": "X1", "question": "Dữ liệu cá nhân nhạy cảm là gì?", "as_of": "2026-10-03"}


def test_b0_ma_bia_bi_E1(he, monkeypatch):
    from chay_llm import run_one
    monkeypatch.setattr(llm_backends, "call", fake(lambda s, u: "Là dữ liệu đặc biệt [L91_2025.D99.K1]."))
    r = run_one("B0", "gia:llm", Q, he[0], he[0], he[1], False)
    assert [e[0] for e in r["check"]["loi"]] == ["E1"] and r["in_tok"] > 0 and r["context"] == []


def test_p_sinh_lai_roi_du_phong(he, monkeypatch):
    from chay_llm import run_one
    monkeypatch.setattr(llm_backends, "call", fake(lambda s, u: "Là dữ liệu đặc biệt [L91_2025.D99.K1]."))
    r = run_one("P", "gia:llm", Q, he[0], he[0], he[1], False)
    assert r["tries"] == 2 and r["fallback"] and r["trang_thai"] == "du_phong" and r["check"]["dat"]
    assert r["first"]["check"]["loi"][0][0] == "E1"


def test_p_tra_loi_dung_qua_kiem_tra(he, monkeypatch):
    import re
    from chay_llm import run_one

    def good(s, u):
        cid, text = re.findall(r"^\[([^\]]+)\][^\n]*\n(.+)$", u, flags=re.M)[0]
        body = text.split(" > ")[-1].split(": ", 1)[-1]
        return f"{body.split('. ')[0].rstrip('.;:')} [{cid}]."
    monkeypatch.setattr(llm_backends, "call", fake(good))
    r = run_one("P", "gia:llm", Q, he[0], he[0], he[1], False)
    assert r["tries"] == 1 and not r["fallback"] and r["trang_thai"] == "tra_loi" and r["out_tok"] == 20


def test_loc_hieu_luc_theo_ngay_ap_dung(he):
    sysP = he[0]
    _, ctx, _ = sysP.retrieve("Nhật ký hệ thống phải lưu trữ tối thiểu bao lâu?", as_of="2026-08-01")
    assert ctx and not any(c["id"].startswith(("ND333_2026", "ND330_2026")) for c in ctx)   # hieu luc tu 19/8/2026
    _, ctx2, _ = sysP.retrieve("Nhật ký hệ thống phải lưu trữ tối thiểu bao lâu?", as_of="2026-10-03")
    assert any(c["id"].startswith("ND333_2026") for c in ctx2)
    r = sysP.answer("Năm 2025 bên kiểm soát dữ liệu cá nhân phải làm gì?")      # truoc khi Luat 91 co hieu luc
    assert r["as_of"] == "2025-12-31" and r["context"] == [] and r["trang_thai"] == "tu_choi"
