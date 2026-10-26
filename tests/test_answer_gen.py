# -*- coding: utf-8 -*-
"""Test answer_gen NGU_CANH_VERSION v2 (25/10/2026): doan chi co cau dan kem muc con; trich diem giu cau dan cha.
Bao toan v1 (de tai lap ket qua Ch.19 dev 20/10 tren Kaggle)."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import answer_gen  # noqa: E402


@pytest.fixture(scope="module")
def he():
    import pipeline
    return pipeline.LegalQA({"log": None})


@pytest.fixture
def ctx(he):
    return [{"id": i, "text": he.text[i]} for i in ("ND330_2026.D50.K2.Pb", "ND330_2026.D13.K1")]


@pytest.fixture(autouse=True)
def tra_ve_mac_dinh():
    cu = (answer_gen.NGU_CANH_VERSION, answer_gen.TRICH_VERSION)
    answer_gen.TRICH_VERSION = "v2"
    yield
    answer_gen.NGU_CANH_VERSION, answer_gen.TRICH_VERSION = cu


def test_mac_dinh_theo_quyet_dinh_26_10():
    """Bien ban Ch.19 (NB9c 26/10/2026): ngu canh dua LLM = v1, trich nguyen van = v2."""
    assert (answer_gen.NGU_CANH_VERSION, answer_gen.TRICH_VERSION) == ("v1", "v2")


def test_v1_giu_nguyen_hanh_vi_cu(ctx):
    answer_gen.TRICH_VERSION = "v1"
    t = answer_gen.generate_extractive("q", ctx)
    assert "30.000.000" not in t and "a) Đưa lên" not in t          # dung loi cu (de tai lap Ch.19 20/10)


def test_v2_trich_diem_giu_cau_dan_va_khoan_kem_diem(ctx, he):
    from citation_check import check
    t = answer_gen.generate_extractive("q", ctx)
    assert "Phạt tiền từ 30.000.000 đồng đến 50.000.000 đồng" in t and "[ND330_2026.D50.K2.Pb]" in t
    for d in ("a) Đưa lên không gian mạng", "b) Không thực hiện yêu cầu", "c) Thay đổi, hủy bỏ"):
        assert d in t
    r = check(t, {c["id"] for c in ctx}, he.g, he.vt, lambda u: True, cau_hoi="Công khai dữ liệu cá nhân bị phạt bao nhiêu?")
    assert r["dat"] and not r["loi"]


def test_build_prompt_v2_kem_muc_con_v1_khong(he):
    c = [{"id": "ND330_2026.D13.K3", "text": he.text["ND330_2026.D13.K3"]}]
    answer_gen.NGU_CANH_VERSION = "v1"
    _, u1 = answer_gen.build_prompt("q", c)
    answer_gen.NGU_CANH_VERSION = "v2"
    _, u2 = answer_gen.build_prompt("q", c)
    assert "Buộc xây dựng" not in u1 and "a) Buộc xây dựng" in u2 and "d) Buộc nộp lại" in u2


def test_gioi_han_muc_con():
    con = answer_gen.cac_muc_con("L116_2025.D2", gioi_han=500)
    assert con[-1].startswith("(... còn") and len(con) < 23


def test_doan_khong_phai_cau_dan_khong_doi(he):
    i = "L91_2025.D23.K1"
    assert answer_gen.doan_day_du(i, he.text[i]) == he.text[i]


def test_can_cu_day_du_cho_giao_dien():
    import chatbot
    d = chatbot.can_cu_day_du("ND330_2026.D50.K2.Pb")
    assert d["cau_dan"] == ["Phạt tiền từ 30.000.000 đồng đến 50.000.000 đồng đối với một trong các hành vi sau đây:"]
    d = chatbot.can_cu_day_du("ND330_2026.D13.K3")
    assert d["noi_dung"] == "Biện pháp khắc phục hậu quả:" and len(d["muc_con"]) == 4 and d["dieu"].startswith("Vi phạm quy định về bảo vệ thông tin")
