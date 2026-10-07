"""Bo kiem tra chong ao giac bo sung (E2 cap cha, E4 quy doi tien, E5 phu dinh, E6 noi dung bia, E7 doi chu the)
va van ban doi chieu unit_texts."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from citation_check import check, negation_flips, numbers, unit_texts  # noqa: E402


class G:
    """Do thi gia: moi ma bat dau bang 'L.' ton tai va con hieu luc."""

    def check_citation(self, uid):
        ok = uid.startswith("L.")
        return {"id": uid, "ton_tai": ok, "van_ban": "L" if ok else None, "status": "con_hieu_luc" if ok else None}


UNITS = [
    {"id": "L.D7", "level": "dieu", "heading": "Hành vi bị nghiêm cấm", "text": "", "lead": "", "parent_id": "L", "order": 1},
    {"id": "L.D7.K6", "level": "khoan", "heading": "", "text": "Mua, bán dữ liệu cá nhân, trừ trường hợp luật có quy định khác.",
     "lead": "", "parent_id": "L.D7", "order": 2},
    {"id": "L.D9", "level": "dieu", "heading": "Xử phạt", "text": "", "lead": "", "parent_id": "L", "order": 3},
    {"id": "L.D9.K1", "level": "khoan", "heading": "", "text": "Phạt tiền từ 5.000.000 đồng đến 10.000.000 đồng đối với bên kiểm soát:",
     "lead": "Phạt tiền từ 5.000.000 đồng đến 10.000.000 đồng đối với bên kiểm soát:", "parent_id": "L.D9", "order": 4},
    {"id": "L.D9.K1.Pa", "level": "diem", "heading": "", "text": "Không thông báo cho chủ thể dữ liệu trong 72 giờ;",
     "lead": "", "parent_id": "L.D9.K1", "order": 5},
]
VT = unit_texts(UNITS)


def codes(ans, ctx):
    return sorted({e[0] for e in check(ans, ctx, G(), VT)["loi"]})


def test_van_ban_doi_chieu_gom_ten_dieu_loi_dan_cha_va_cap_con():
    assert "Hành vi bị nghiêm cấm" in VT["L.D7.K6"]
    assert "Phạt tiền từ 5.000.000 đồng" in VT["L.D9.K1.Pa"]          # loi dan cap cha
    assert "72 giờ" in VT["L.D9.K1"]                                 # noi dung cap con


def test_quy_doi_tien_va_thoi_han():
    assert {v for v, _ in numbers("phạt 5 triệu đồng")} == {v for v, _ in numbers("phạt 5.000.000 đồng")}
    assert codes("Bên kiểm soát bị phạt từ 5 triệu đồng [L.D9.K1].", {"L.D9.K1"}) == []
    assert codes("Bên kiểm soát bị phạt từ 50 triệu đồng [L.D9.K1].", {"L.D9.K1"}) == ["E4"]


def test_trich_cap_cha_cua_doan_trong_ngu_canh_khong_phai_E2():
    assert codes("Phạt tiền bên kiểm soát không thông báo cho chủ thể dữ liệu trong 72 giờ [L.D9.K1].", {"L.D9.K1.Pa"}) == []
    assert codes("Không thông báo cho chủ thể dữ liệu trong 72 giờ [L.D9.K1.Pa].", {"L.D9.K1"}) == ["E2"]


def test_dao_phu_dinh():
    assert codes("Mua, bán dữ liệu cá nhân là hành vi không bị nghiêm cấm [L.D7.K6].", {"L.D7.K6"}) == ["E5"]
    assert codes("Mua, bán dữ liệu cá nhân là hành vi bị nghiêm cấm [L.D7.K6].", {"L.D7.K6"}) == []
    assert negation_flips("Bên kiểm soát được chuyển dữ liệu [X].", "Bên kiểm soát không được chuyển dữ liệu khi chưa đánh giá.")
    assert negation_flips("Bảo vệ không gian mạng [X].", "bảo vệ không gian mạng") == []      # "không gian" khong phai phu dinh


def test_noi_dung_bia_va_doi_chu_the():
    assert codes("Doanh nghiệp phải đặt máy chủ tại Việt Nam [L.D7.K6].", {"L.D7.K6"}) == ["E6"]
    assert codes("Phạt tiền từ 5.000.000 đồng đối với bên xử lý không thông báo [L.D9.K1].", {"L.D9.K1"}) == ["E7"]


def test_canh_bao_W1_W3_va_E3_theo_ngay():
    rep = check("Không. Bên kiểm soát bị phạt tiền từ 5.000.000 đồng [L.D9.K1].", {"L.D9.K1"}, G(), VT)
    assert rep["dat"] and not rep["canh_bao"]                                   # "Không." <= 4 tu: khong W1
    rep = check("Theo các quy định, mua bán dữ liệu cá nhân là hành vi bị nghiêm cấm. Mua, bán dữ liệu cá nhân [L.D7.K6].",
                {"L.D7.K6"}, G(), VT)
    assert [w[0] for w in rep["canh_bao"]] == ["W1", "W3"]                       # cau 1 khong ma; doan trich co "trừ trường hợp"
    rep = check("Mua, bán dữ liệu cá nhân bị nghiêm cấm [L.D7.K6].", {"L.D7.K6"}, G(), VT, hieu_luc=lambda u: False)
    assert [e[0] for e in rep["loi"]] == ["E3"]
