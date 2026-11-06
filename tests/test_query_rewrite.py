# -*- coding: utf-8 -*-
"""Test P+ B1 HIEU (query_rewrite.hieu, dac ta muc 2 / muc 8.1) voi LLM gia (khong can Ollama)."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import query_rewrite as qr  # noqa: E402

Q = "lộ số điện thoại thì báo ai, bên làm lộ bị xử lý thế nào"
KH = {"pham_vi": "trong", "y": [
    {"noi_dung": "Phải thông báo cho ai khi dữ liệu cá nhân bị lộ", "truy_van": ["thông báo vi phạm bảo vệ dữ liệu cá nhân"],
     "loai": "nghia_vu", "trong_luat": True},
    {"noi_dung": "Xử phạt bên làm lộ dữ liệu cá nhân", "truy_van": ["xử phạt hành vi làm lộ, mất dữ liệu cá nhân", "mức phạt tiền"],
     "loai": "phat", "trong_luat": True}]}


def gia(text):
    return lambda system, user: text


def test_json_dung():
    kh, dp = qr.hieu(Q, gia(json.dumps(KH, ensure_ascii=False)))
    assert not dp and kh["pham_vi"] == "trong" and [y["y_id"] for y in kh["y"]] == ["1", "2"]
    assert kh["y"][1]["truy_van"] == ["xử phạt hành vi làm lộ, mất dữ liệu cá nhân", "mức phạt tiền"]


def test_json_trong_khoi_ma():
    kh, dp = qr.hieu(Q, gia("```json\n" + json.dumps(KH, ensure_ascii=False) + "\n```"))
    assert not dp and len(kh["y"]) == 2


def _sua(**thay):
    d = json.loads(json.dumps(KH))
    for k, v in thay.items():
        if k == "y0":
            d["y"][0].update(v)
        else:
            d[k] = v
    return json.dumps(d, ensure_ascii=False)


@pytest.mark.parametrize("text", [
    _sua(pham_vi="la"),                                             # pham_vi la
    json.dumps({"y": KH["y"]}, ensure_ascii=False),                 # thieu khoa pham_vi
    _sua(y0={"loai": "hinh_su"}),                                   # loai la
    _sua(y=[]),                                                     # 0 y
    _sua(y=KH["y"] * 3),                                            # 6 y (> 4)
    _sua(y=[KH["y"][0]] * 5),                                       # 5 y
    _sua(y0={"truy_van": ["", "  "]}),                              # truy van rong
    _sua(y0={"truy_van": "mot chuoi"}),                             # sai kieu
    _sua(y0={"trong_luat": "true"}),                                # sai kieu
    "khong phai JSON", "{hong",
])
def test_khong_hop_le_ve_du_phong(text):
    kh, dp = qr.hieu(Q, gia(text))
    assert dp and kh == qr.ke_hoach_du_phong(Q)
    assert kh["y"][0] == {"y_id": "1", "noi_dung": Q, "truy_van": [Q], "loai": "khac", "trong_luat": True}


def test_llm_loi_ve_du_phong():
    def loi(system, user):
        raise TimeoutError("het thoi gian")
    assert qr.hieu(Q, loi) == (qr.ke_hoach_du_phong(Q), True)


def test_cat_truy_van_dai_va_qua_2():
    kh, dp = qr.hieu(Q, gia(_sua(y0={"truy_van": ["a" * 300, "b", "c"]})))
    assert not dp and kh["y"][0]["truy_van"] == ["a" * 200, "b"]


def test_prompt_dung_dac_ta():
    """System = quy tac + 2 vi du (dac ta 2.2); user = 'Câu hỏi: ... / JSON:'."""
    assert qr.PROMPT_HIEU.endswith("Câu hỏi: {cau_hoi}\nJSON:")
    assert qr.SYSTEM_HIEU + "\n\nCâu hỏi: {cau_hoi}\nJSON:" == qr.PROMPT_HIEU
    assert qr.user_hieu("abc?") == "Câu hỏi: abc?\nJSON:"
    assert "Ví dụ 1\nCâu hỏi: cty cứ gọi điện quảng cáo dù tôi ko đăng ký, có phạt đc ko" in qr.SYSTEM_HIEU
    assert "Ví dụ 2\nCâu hỏi: bạn tôi đăng ảnh tôi lên facebook ko xin phép" in qr.SYSTEM_HIEU
    assert "2. Không thêm người, tổ chức, lĩnh vực hay tình tiết mà câu hỏi không nhắc tới." in qr.SYSTEM_HIEU
    for vd in qr.SYSTEM_HIEU.split("JSON: ")[1:]:                      # JSON trong 2 vi du hop le theo chinh dac ta
        assert qr.hop_le_ke_hoach(json.loads(vd.split("\n\nVí dụ")[0])) is not None


def test_vi_du_khong_lay_tu_dev():
    vd = qr.SYSTEM_HIEU.split("Ví dụ 1")[1]
    for x in open(ROOT / "data/qa/qa_dev.jsonl", encoding="utf-8"):
        if x.strip():
            q = json.loads(x)["question"]
            assert not any(q[i:i + 25] in vd for i in range(0, max(1, len(q) - 25), 5) if len(q[i:i + 25]) == 25)
