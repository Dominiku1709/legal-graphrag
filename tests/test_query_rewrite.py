# -*- coding: utf-8 -*-
"""Test P+: query_rewrite.rewrite voi LLM gia (khong can Ollama)."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from query_rewrite import rewrite  # noqa: E402

Q = "Công ty em bị lộ thông tin khách hàng thì phải báo cho ai, và có bị phạt không?"


def gia(text):
    return lambda system, user: text


def test_json_dung_tach_hai_cau():
    out = rewrite(Q, gia('{"cau_con": ["Tổ chức làm lộ dữ liệu cá nhân phải thông báo cho ai?", '
                         '"Mức phạt đối với hành vi làm lộ dữ liệu cá nhân?"]}'))
    assert out == ["Tổ chức làm lộ dữ liệu cá nhân phải thông báo cho ai?", "Mức phạt đối với hành vi làm lộ dữ liệu cá nhân?"]


def test_json_boc_trong_khoi_ma():
    assert rewrite(Q, gia('```json\n{"cau_con": ["A?", "B?"]}\n```')) == ["A?", "B?"]


def test_mot_y_tra_mot_cau():
    assert rewrite("Dữ liệu cá nhân là gì?", gia('{"cau_con": ["Dữ liệu cá nhân là gì?"]}')) == ["Dữ liệu cá nhân là gì?"]


@pytest.mark.parametrize("text", ["không phải JSON", '{"cau_con": []}', '{"cau_con": ["A?", "B?", "C?", "D?"]}',
                                  '{"khac": ["A?"]}', '{"cau_con": "A?"}', '{"cau_con": ["", "  "]}', "{hong"])
def test_json_hong_rong_qua_3_ve_cau_goc(text):
    assert rewrite(Q, gia(text)) == [Q]


def test_prompt_cam_them_chu_the_va_co_hai_vi_du():
    from query_rewrite import SYSTEM_TACH
    assert "KHÔNG thêm chủ thể, đối tượng hay lĩnh vực mà câu hỏi không nhắc tới" in SYSTEM_TACH
    assert "MỘT quy định pháp luật cụ thể" in SYSTEM_TACH and "Không chép lại câu của người hỏi" in SYSTEM_TACH
    assert "tổ chức, doanh nghiệp" not in SYSTEM_TACH                       # vi du cu goi y them chu the -> da bo
    vd = SYSTEM_TACH.split("VÍ DỤ:")[1]
    assert vd.count("CÂU HỎI:") == 2 and vd.count('JSON: {"cau_con"') == 2


def test_vi_du_mau_khong_lay_tu_dev():
    import json
    from query_rewrite import SYSTEM_TACH
    vd = SYSTEM_TACH.split("VÍ DỤ:")[1]
    for x in open(ROOT / "data/qa/qa_dev.jsonl", encoding="utf-8"):
        if x.strip():
            q = json.loads(x)["question"]
            assert not any(q[i:i + 25] in vd for i in range(0, max(1, len(q) - 25), 5) if len(q[i:i + 25]) == 25)


def test_llm_loi_ve_cau_goc():
    def loi(system, user):
        raise TimeoutError("het thoi gian")
    assert rewrite(Q, loi) == [Q]
