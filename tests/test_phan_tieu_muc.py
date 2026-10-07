"""Bo cuc day du theo Luat Ban hanh VBQPPL 64/2025/QH15: Phan > Chuong > Muc > Tieu muc > Dieu > Khoan > Diem.
12 van ban hien co KHONG dung Phan/Tieu muc, nhung van ban them sau (vd Bo luat) co the dung.
Doan mau duoi day la tu soan theo dung hinh thuc trinh bay (khong phai nguyen van mot van ban)."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
import build_tree as bt  # noqa: E402
import parse_legal as pl  # noqa: E402

MAU = """PHẦN THỨ NHẤT
NHỮNG QUY ĐỊNH CHUNG
Chương I
ĐIỀU KHOẢN CƠ BẢN
Điều 1. Nhiệm vụ
Bộ luật này có nhiệm vụ bảo vệ X.
Chương II
QUY ĐỊNH VỀ Y
Mục 1. MỤC A
Tiểu mục 1. QUY ĐỊNH CHUNG
Điều 2. Nguyên tắc
1. Việc Y phải tuân theo nguyên tắc sau đây:
a) Nguyên tắc một;
b) Nguyên tắc hai.
Tiểu mục 2. TRƯỜNG HỢP RIÊNG
Điều 3. Trường hợp riêng
Trường hợp riêng áp dụng theo Tiểu mục 1.
PHẦN THỨ HAI
CÁC QUY ĐỊNH CỤ THỂ
Chương III
QUY ĐỊNH VỀ Z
Điều 4. Phạm vi
Nội dung của Điều này.
Phần thứ hai của Bộ luật này áp dụng cho mọi trường hợp.
Tiểu mục 1 Mục 1 Chương II được áp dụng tương tự."""


def _units():
    p = pl.Parser("X", "Bộ luật X", "con_hieu_luc")
    for ln in MAU.split("\n"):
        p.feed(ln)
    return {u["id"]: u for u in p.finalize()}


def test_phan_va_tieu_muc_duoc_nhan_dien():
    u = _units()
    assert u["X.PH1"]["level"] == "phan" and u["X.PH1"]["heading"] == "NHỮNG QUY ĐỊNH CHUNG"
    assert u["X.PH2"]["heading"] == "CÁC QUY ĐỊNH CỤ THỂ"
    assert u["X.CI"]["parent_id"] == "X.PH1" and u["X.CIII"]["parent_id"] == "X.PH2"
    assert u["X.CII.M1.TM1"]["level"] == "tieu_muc" and u["X.CII.M1.TM1"]["parent_id"] == "X.CII.M1"
    assert u["X.CII.M1.TM1"]["heading"] == "QUY ĐỊNH CHUNG"
    assert u["X.D2"]["parent_id"] == "X.CII.M1.TM1" and u["X.D3"]["parent_id"] == "X.CII.M1.TM2"
    assert u["X.D4"]["parent_id"] == "X.CIII"


def test_cau_van_bat_dau_bang_Phan_Tieu_muc_khong_phai_tieu_de():
    u = _units()
    assert "X.PH0" not in u and len([x for x in u.values() if x["level"] == "phan"]) == 2
    assert "Phần thứ hai của Bộ luật này" in u["X.D4"]["text"]
    assert "Tiểu mục 1 Mục 1 Chương II" in u["X.D4"]["text"]


def test_ngu_canh_va_duong_dan():
    u = _units()
    pa = u["X.D2.K1.Pa"]
    assert pa["path"] == ["Phần thứ nhất. NHỮNG QUY ĐỊNH CHUNG", "Chương II. QUY ĐỊNH VỀ Y", "Mục 1. MỤC A",
                          "Tiểu mục 1. QUY ĐỊNH CHUNG", "Điều 2. Nguyên tắc", "Khoản 1"]
    assert pa["text_with_context"].startswith("Bộ luật X > Điều 2.")        # nhu Chuong/Muc: khong dua vao passage


def test_cay_co_du_7_cap():
    units = list(_units().values())
    tree = bt.build(units, [{"doc_id": "X", "title": "Bộ luật X"}])
    doc = tree[0]
    ph1 = doc["phan"][0]                                                     # Van ban > Phan
    assert ph1["id"] == "X.PH1" and ph1["chuong"][0]["id"] == "X.CI"          # Phan > Chuong
    c2 = next(c for c in ph1["chuong"] if c["id"] == "X.CII")
    tm = c2["muc"][0]["tieu_muc"][0]                                          # Chuong > Muc > Tieu muc
    assert tm["id"] == "X.CII.M1.TM1" and tm["dieu"][0]["khoan"][0]["diem"][0]["id"] == "X.D2.K1.Pa"
    keys = ("id", "doc_id", "level", "number", "parent_id", "order", "heading", "lead", "text")
    assert [{k: x[k] for k in keys} for x in units] == bt.flatten(tree)
