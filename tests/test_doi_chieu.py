"""Chuong 6: can chinh ban text voi OCR va quy tac ket luan tu dong."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import doi_chieu_pdf as dc  # noqa: E402


def test_can_chinh_bo_quoc_hieu_va_chu_ky():
    ref = "Điều 1. Phạm vi điều chỉnh Luật này quy định về an ninh mạng".split()
    hyp = ("CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM " + " ".join(ref) + " CHỦ TỊCH QUỐC HỘI").split()
    lech, _ = dc.can_chinh(ref, hyp)
    assert lech == []                        # phan ngoai than van ban khong tinh la lech


def test_can_chinh_bat_duoc_so_hieu_sai():
    ref = "theo Luật số 90/2017/QH14, Luật số 23/2018/QH14 và Luật số 72/2020/QH14".split()
    hyp = "theo Luật số 09/2017/QH14, Luật số 23/2018/QH14 và Luật số 72/2020/QH14".split()
    lech, _ = dc.can_chinh(ref, hyp)
    assert [(ref[i1], hyp[j1]) for _, i1, _, j1, _ in lech] == [("90/2017/QH14,", "09/2017/QH14,")]


def test_khop_o_lan_khac():
    # lan OCR khac lech o tu 5 va khe 9 -> doan [2,4) khop, doan [4,6) khong, khe 9 khong
    tu, khe = {5}, {9}
    assert dc.khop_o_lan(2, 4, tu, khe)
    assert not dc.khop_o_lan(4, 6, tu, khe)
    assert not dc.khop_o_lan(9, 9, tu, khe)
    assert dc.khop_o_lan(12, 12, tu, khe)


def test_trinh_bay_so_trang():
    assert dc.phan_loai("insert", "", "27")[0] == "trinh_bay"
    assert dc.phan_loai("replace", "c)", "e)")[0] is None
