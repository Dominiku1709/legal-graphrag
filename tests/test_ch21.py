# -*- coding: utf-8 -*-
"""Test cong cu Ch.21 (khong LLM, khong test set): McNemar, chon mau phan tang, ngan sach B1 = P, chan chay test."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "finetune"))
sys.path.insert(0, str(ROOT / "src"))


def test_mcnemar_khop_nhi_thuc():
    from ch21_thong_ke import mcnemar
    assert mcnemar(8, 0) == 0.007812 and mcnemar(5, 2) == 0.453125 and mcnemar(3, 3) == 1.0 and mcnemar(0, 0) == 1.0


def test_chon_mau_phan_tang_co_dinh():
    from ch21_chon_mau import chon
    qa = [json.loads(x) for x in open(ROOT / "data/qa/qa_dev.jsonl", encoding="utf-8")]
    a, so = chon(qa, 20, 2026)
    b, _ = chon(qa, 20, 2026)
    assert a == b and len(a) == 20 == sum(so.values()) and len(set(a)) == 20


def test_b1_cung_ngan_sach_va_giu_tang1(monkeypatch):
    import ch21_chay
    he = ch21_chay.tao_he(True, "gia:mau")
    qa = [json.loads(x) for x in open(ROOT / "data/qa/qa_dev.jsonl", encoding="utf-8")][:10]
    for q in qa:
        _, ids, _ = he.retrieve(q["question"], q["as_of"])
        n = len(ids)
        he.cfg.update(m=n, e=0)
        _, ids_b1, _ = he.retrieve(q["question"], q["as_of"])
        he.cfg.update(m=5, e=3)
        t1 = [c["id"] for c in ids if c["nguon"] == "tang1"]
        assert len(ids_b1) == n and [c["id"] for c in ids_b1][:len(t1)] == t1
        assert all(c["nguon"] == "tang1" for c in ids_b1)


def test_khong_chay_test_khi_chua_duyet(tmp_path, monkeypatch):
    import ch21_chay
    kh = tmp_path / "ke_hoach.md"
    kh.write_text("# ke hoach\n(chưa duyệt) DA DUYET: trong ngoac khong tinh\n", encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["x", "--tap", "test", "--he", "P", "--ke_hoach", str(kh)])
    with pytest.raises(SystemExit) as e:
        ch21_chay.main()
    assert "DA DUYET" in str(e.value)


def test_a3_chi_nfc_tat_tien_xu_ly():
    import unicodedata
    from ch21_chay import chi_nfc
    q = unicodedata.normalize("NFD", "Theo Điều 13 Nghị định 13/2023/NĐ-CP, DLCN là gì?")
    r = chi_nfc(q)
    assert r["text_norm"] == r["text_truy_hoi"] == unicodedata.normalize("NFC", q)
    assert r["refs"] == [] and r["doc_hint"] is None and tuple(r["entities"]) == ()


def test_a3_giong_p_dev_chi_3_cau_khac():
    from ch21_chay import a3_giong_p
    qa = [json.loads(x) for x in open(ROOT / "data/qa/qa_dev.jsonl", encoding="utf-8")]
    assert [q["qid"] for q in qa if not a3_giong_p(q["question"])] == ["Q035", "Q072", "Q133"]


def test_dung_lai_chi_cho_b1_a3():
    src = (ROOT / "finetune/ch21_chay.py").read_text(encoding="utf-8")
    assert 'h in ("B1", "A3")' in src and "--khong_dung_lai" in src


def test_bang_loai_bo_dau_chenh_he_tru_p():
    from ch21_thong_ke import so_cap
    a = {"q1": {"x": 0.0}, "q2": {"x": 1.0}}
    b = {"q1": {"x": 1.0}, "q2": {"x": 1.0}}
    assert so_cap(a, b, "x", ["q1", "q2"])["chenh"] == -0.5


def _dong(**k):
    r = {"qid": "Q1", "he": "P", "question": "?", "gold": ["L.D1.K1"], "support": [], "needs_graph": False,
         "context": [{"id": "L.D1.K1", "nguon": "tang1"}], "tang1_top50": ["L.D1.K1"], "cited": ["L.D1.K1"],
         "refused": False, "loi": [], "cite_p": 1.0}
    r.update(k)
    return r


def test_ch22_quy_loi_thu_tu_cong_doan():
    from ch22_quy_loi import phan_loai
    assert phan_loai(_dong())[0] == "dat_tu_dong"
    assert phan_loai(_dong(gold=[], refused=False))[0] == "ngoai_pham_vi_khong_tu_choi"
    assert phan_loai(_dong(gold=[], refused=True))[0] == "dat_tu_dong"
    assert phan_loai(_dong(refused=True))[0] == "tu_choi_nham"
    assert phan_loai(_dong(tang1_top50=["X"], context=[]))[0] == "truy_hoi_tang1"
    assert phan_loai(_dong(context=[{"id": "X", "nguon": "tang1"}]))[0] == "xep_hang"
    assert phan_loai(_dong(tang1_top50=None, context=[]))[0] == "truy_hoi"
    assert phan_loai(_dong(needs_graph=True, support=["L.D9"]))[0] == "do_thi"
    assert phan_loai(_dong(cited=[]))[0] == "sinh_tra_loi"
    assert phan_loai(_dong(loi=["E2"]))[0] == "trich_dan"
    assert phan_loai(_dong(cite_p=0.5))[0] == "trich_dan"
    assert phan_loai(_dong(context=[{"id": "L.D1.K1.Pa", "nguon": "tang1"}], tang1_top50=["L.D1.K1.Pa"]))[0] == "dat_tu_dong"


def test_ch21_cham_nguoi_ten_he():
    from ch21_cham_nguoi import ten_he
    assert ten_he("/tmp/x/e2e_P_test.jsonl") == "P" and ten_he("e2e_B1_test.jsonl") == "B1" and ten_he("e2e_B1_5_dev.jsonl") == "B1_5"


def test_bo_sung_chan_khi_chua_nguoi_duyet(tmp_path, monkeypatch):
    """Tap bo_sung: co DA DUYET + ma bam van phai chan neu cau chua duoc NGUOI duyet."""
    import ch21_chay
    f = tmp_path / "qa_moi.jsonl"
    f.write_text(json.dumps({"qid": "N001", "question": "?", "gold": ["L.D1"], "status": "claude_ra_soat_2_lan",
                             "author": "Claude (nháp)", "reviewer": None}) + "\n", encoding="utf-8")
    monkeypatch.setitem(ch21_chay.QA_FILE, "bo_sung", f)
    with pytest.raises(SystemExit):
        ch21_chay.kiem_bo_sung()


def test_bo_sung_chua_bam_thi_chan(tmp_path, monkeypatch):
    import ch21_chay
    monkeypatch.setitem(ch21_chay.QA_FILE, "bo_sung", tmp_path / "khong_co.jsonl")
    with pytest.raises(SystemExit) as e:
        ch21_chay.kiem_bo_sung()
    assert "chua co" in str(e.value)


def test_phu_tuong_duong_chi_la_chi_so_phu():
    from ch21_chay import phu, phu_td
    ctx = ["ND330_2026.D2.K4"]
    assert phu(ctx, ["ND327_2026.D4.K6"]) == 0.0
    assert phu_td(ctx, ["ND327_2026.D4.K6"], ["ND330_2026.D2.K4"]) == 1.0
    assert phu_td(ctx, ["ND327_2026.D4.K6"], []) == 0.0


def test_marker_bo_sung_khac_test():
    from ch21_chay import dau_marker
    assert dau_marker("test") == "TEST_DA_CHAY" and dau_marker("bo_sung") == "BO_SUNG_DA_CHAY"


def test_tang1_dung_dinh_nghia_r5():
    from ch21_thong_ke import tang1
    r = {"gold": ["A.D1", "A.D2"], "tang1_top50": ["A.D1.K1", "X", "X2", "X3", "X4", "A.D2"]}
    t = tang1([r])
    assert t["tang1_R@5"] == 0.5 and t["tang1_R@10"] == 1.0 and t["tang1_MRR@10"] == 1.0
