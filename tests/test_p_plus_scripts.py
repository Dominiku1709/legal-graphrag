# -*- coding: utf-8 -*-
"""Test finetune/p_plus_thong_ke.py (du lieu gia) va dieu kien chay test cua finetune/p_plus_chay.py.
Khong can Ollama / mo hinh; khong doc qa_test.jsonl; khong chay bo cau hoi that."""
import argparse
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "finetune"))
import p_plus_chay  # noqa: E402
import p_plus_thong_ke  # noqa: E402

QA = [
    {"qid": "N901", "tap": "dev", "question": "gia 1", "kieu": "K1", "y": [
        {"y_id": "N901.1", "trong_luat": True, "gold": ["L91_2025.D23.K1"], "support": []},
        {"y_id": "N901.2", "trong_luat": True, "gold": ["ND330_2026.D51.K1"], "support": []}]},
    {"qid": "N902", "tap": "dev", "question": "gia 2", "kieu": "K5", "y": [
        {"y_id": "N902.1", "trong_luat": True, "gold": ["L91_2025.D9.K1"], "support": []},
        {"y_id": "N902.2", "trong_luat": False, "gold": [], "support": []}]},
    {"qid": "N903", "tap": "dev", "question": "gia 3", "kieu": "K6", "y": [
        {"y_id": "N903.1", "trong_luat": False, "gold": [], "support": []}]},
    {"qid": "N904", "tap": "test", "question": "gia test", "kieu": "K1", "y": []},
]


def dong(q, he, cited, refused, answer="x", ctx=(), loi=(), ms=1000, pp=None):
    qq = next(x for x in QA if x["qid"] == q)
    return {"qid": q, "he": he, "tap": "dev", "question": qq["question"], "kieu": qq["kieu"], "y": qq["y"],
            "context": [{"id": c} for c in ctx], "answer": answer, "cited": list(cited), "dat": not loi, "loi": list(loi),
            "trang_thai": "tu_choi" if refused else "tra_loi", "refused": refused, "ms": ms,
            "usage": {"in_tok": 100, "out_tok": 10}, "p_plus": pp}


@pytest.fixture
def du_lieu(tmp_path):
    qa = tmp_path / "qa.jsonl"
    qa.write_text("\n".join(json.dumps(q, ensure_ascii=False) for q in QA), encoding="utf-8")
    runs = tmp_path / "runs"
    runs.mkdir()
    P = [dong("N901", "P", ["L91_2025.D23.K1"], False, ctx=["L91_2025.D23.K1"]),
         dong("N902", "P", [], True, answer="Không tìm thấy căn cứ."),
         dong("N903", "P", [], True)]
    Pp = [dong("N901", "P+", ["L91_2025.D23.K1.Pa", "ND330_2026.D51.K1"], False, ctx=["L91_2025.D23.K1", "ND330_2026.D51.K1"],
               ms=3000, pp={"so_lan_goi_llm": 2, "ke_hoach_du_phong": False}),
          dong("N902", "P+", ["L91_2025.D9.K1"], False,
               answer="Ý 1: a\nCó [L91_2025.D9.K1].\nÝ 2: b\nCác văn bản không quy định về b.",
               pp={"so_lan_goi_llm": 3, "ke_hoach_du_phong": True}),
          dong("N903", "P+", [], True, pp={"so_lan_goi_llm": 2})]
    for he, rows in (("P", P), ("P+", Pp)):
        (runs / f"e2e_{he}_tu_nhien_dev.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows), encoding="utf-8")
    return qa, runs, tmp_path / "ket_qua_dev"


def test_thong_ke_do_phu_y_va_so_sanh(du_lieu):
    qa, runs, ra = du_lieu
    kq = p_plus_thong_ke.main(["--tap", "dev", "--qa", str(qa), "--runs", str(runs), "--ra", str(ra)])
    P, Pp = kq["tom_tat"]["P"], kq["tom_tat"]["P+"]
    assert kq["so_cau_bo"] == 3                                            # cau tap test khong duoc doc vao
    assert (P["so_y_trong_luat"], P["so_y_ngoai_luat"]) == (3, 2)
    assert P["do_phu_y"] == round(1 / 3, 4) and Pp["do_phu_y"] == 1.0       # con chau cua gold (.Pa) duoc tinh
    assert P["y_ngoai_luat_dung"] == 1.0 and Pp["y_ngoai_luat_dung"] == 1.0
    assert P["tu_choi_nham"] == 1 and Pp["tu_choi_nham"] == 0 and P["tu_choi_dung"] == "1/1"
    assert Pp["ke_hoach_du_phong"] == 1 and Pp["so_lan_goi_llm_tb"] == round(7 / 3, 4)
    s = kq["so_sanh"]
    assert s["y_phu_them"] == 2 and s["tu_choi_nham_mcnemar"] == {"chi_P_plus": 0, "chi_P": 1, "p_hai_phia": 1.0}
    d = s["do_phu_y_theo_cau"]
    assert d["n"] == 2 and d["thang"] == 2 and d["thua"] == 0 and d["chenh"] == 0.75
    md = ra.with_suffix(".md").read_text(encoding="utf-8")
    assert "do_phu_y" in md and "McNemar" in md and "gia 1" not in md      # khong chep cau hoi
    assert json.loads(ra.with_suffix(".json").read_text(encoding="utf-8"))["nguon"]["P+"]["file"] == "e2e_P+_tu_nhien_dev.jsonl"


def test_thong_ke_khac_qid_thi_dung(du_lieu):
    qa, runs, ra = du_lieu
    f = runs / "e2e_P_tu_nhien_dev.jsonl"
    f.write_text(f.read_text(encoding="utf-8").splitlines()[0], encoding="utf-8")
    with pytest.raises(SystemExit, match="khac qid"):
        p_plus_thong_ke.main(["--tap", "dev", "--qa", str(qa), "--runs", str(runs), "--ra", str(ra)])


def test_ngoai_luat_chi_tinh_cau_khong_ma():
    r = dong("N902", "P", ["L91_2025.D9.K1"], False, answer="Luật không quy định về việc này [L91_2025.D9.K1].")
    assert p_plus_thong_ke.theo_cau(r)["n_y_out_dung"] == 0
    r["answer"] = "Có [L91_2025.D9.K1]. Các văn bản không đề cập tới việc xóa vĩnh viễn."
    assert p_plus_thong_ke.theo_cau(r)["n_y_out_dung"] == 1


def _a(**k):
    return argparse.Namespace(**{"tap": "test", "he": ["P", "P+"], "qid": None, **k})


@pytest.mark.skipif(bool(p_plus_chay.git("tag", "-l", p_plus_chay.TAG).stdout.strip()), reason="da co tag p-plus-chot")
def test_chay_test_tu_choi_khi_chua_co_tag():
    with pytest.raises(SystemExit, match="chua co tag p-plus-chot"):
        p_plus_chay.kiem_tap_test(_a())
    with pytest.raises(SystemExit, match="chua co tag p-plus-chot"):
        p_plus_chay.main(["--tap", "test", "--he", "P", "P+"])          # dung truoc khi nap mo hinh / doc bo cau hoi


@pytest.mark.parametrize("a, ly_do", [(_a(qid=["N001"]), "--qid"), (_a(he=["P+"]), "cung phien")])
def test_chay_test_tu_choi_qid_va_thieu_he(a, ly_do):
    with pytest.raises(SystemExit, match=ly_do):
        p_plus_chay.kiem_tap_test(a)


def test_ban_ghi_khong_tinh_do_do_va_giu_gold_theo_y():
    q = {**QA[0], "as_of": None}
    r = {"context": [{"id": "L91_2025.D23.K1", "nguon": "tang1", "y_id": "1", "text": "bo"}], "answer": "a",
         "check": {"trich_dan": ["L91_2025.D23.K1"], "dat": True, "loi": [], "canh_bao": [("W1", 1, "x", "y")]},
         "first": {"answer": "a", "check": {"trich_dan": [], "loi": [("E2", 1, "m", "x")]}},
         "trang_thai": "tra_loi", "tries": 1, "fallback": False, "usage": {"in_tok": 1}, "ms": {"total": 12.0},
         "p_plus": {"so_lan_goi_llm": 2, "khong_luu": 1}}
    b = p_plus_chay.ban_ghi(q, r, "P+")
    assert b["y"][1]["gold"] == ["ND330_2026.D51.K1"] and "text" not in b["context"][0] and b["context"][0]["y_id"] == "1"
    assert b["first"]["loi"] == ["E2"] and b["canh_bao"] == ["W1"] and b["p_plus"] == {"so_lan_goi_llm": 2}
    assert b["refused"] is False and b["ms"] == 12.0
