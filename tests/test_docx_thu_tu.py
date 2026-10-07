"""Truong hop moi (corpus-v1.0, 12 van ban tu thuvienphapluat.vn):
ban .docx dat quoc hieu va khoi chu ky ('Noi nhan | TM. CHINH PHU') trong BANG. Neu noi bang xuong
cuoi file (v2 cu) thi parser khong thay diem dung, doc lan phu luc mau bieu (co 'Dieu 1.' gia) va
chen dong quoc hieu vao Dieu cuoi. Yeu cau: trich xuat theo DUNG THU TU trong file."""
import sys
from pathlib import Path

import docx

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
import parse_legal as pl  # noqa: E402


def _mau(tmp_path):
    d = docx.Document()
    t = d.add_table(rows=2, cols=2)
    t.cell(0, 0).text, t.cell(0, 1).text = "CHÍNH PHỦ", "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM"
    t.cell(1, 0).text, t.cell(1, 1).text = "Số: 1/2026/NĐ-CP", "Hà Nội, ngày 1 tháng 1 năm 2026"
    for s in ["NGHỊ ĐỊNH", "Căn cứ Luật X;", "Điều 1. Phạm vi", "Nghị định này quy định về X.",
              "Điều 2. Hiệu lực", "Nghị định này có hiệu lực từ ngày ký."]:
        d.add_paragraph(s)
    t = d.add_table(rows=1, cols=2)
    t.cell(0, 0).text, t.cell(0, 1).text = "Nơi nhận:\n- Lưu: VT.", "TM. CHÍNH PHỦ\nTHỦ TƯỚNG"
    for s in ["PHỤ LỤC", "Mẫu số 01", "QUYẾT ĐỊNH", "Điều 1. Cấp giấy phép cho ...", "Điều 2. Quyết định này ..."]:
        d.add_paragraph(s)
    p = tmp_path / "X.docx"
    d.save(p)
    return p


def test_trich_xuat_giu_thu_tu_bang(tmp_path):
    lines = pl.clean_text(pl.extract_docx(_mau(tmp_path))).split("\n")
    assert lines[0].startswith("CHÍNH PHỦ | CỘNG HÒA")            # quoc hieu o DAU, khong o cuoi
    assert lines.index("Điều 2. Hiệu lực") < next(i for i, l in enumerate(lines) if l.startswith("Nơi nhận"))


def test_dung_truoc_phu_luc(tmp_path):
    lines = pl.clean_text(pl.extract_docx(_mau(tmp_path))).split("\n")
    head, body, tail = pl.split_sections(lines)
    assert [l for l in body if l.startswith("Điều")] == ["Điều 1. Phạm vi", "Điều 2. Hiệu lực"]
    assert all("CỘNG HÒA" not in l for l in body)                    # quoc hieu khong lot vao Dieu cuoi
    assert any(l == "PHỤ LỤC" for l in tail)                           # phu luc nam o phan ket


def test_cau_bat_dau_bang_chu_Muc_khong_phai_tieu_de():
    """ND330 khoan 1 Dieu 7 co doan 'Muc 6 Chuong II Nghi dinh nay quy dinh ...' (cau van thuong).
    v2 cu nhan nham la tieu de Muc -> tao Muc gia CI.M6, lam mat khoan 2-4 cua Dieu 7."""
    p = pl.Parser("X", "X", "con_hieu_luc")
    for ln in ["Chương I", "QUY ĐỊNH CHUNG", "Điều 7. Mức phạt",
               "1. Từ Mục 1 đến Mục 5 Chương II Nghị định này quy định về mức phạt.",
               "Mục 6 Chương II Nghị định này quy định về mức phạt đối với tổ chức.",
               "2. Thẩm quyền xử phạt ...", "3. Mức phạt tối đa ...",
               "Chương II", "HÀNH VI VI PHẠM", "Mục 1. VI PHẠM QUY ĐỊNH VỀ X", "Điều 8. Vi phạm X", "Nội dung."]:
        p.feed(ln)
    u = {x["id"]: x for x in p.finalize()}
    assert "X.CI.M6" not in u
    assert {"X.D7.K1", "X.D7.K2", "X.D7.K3"} <= set(u)
    assert "Mục 6 Chương II" in u["X.D7.K1"]["text"]
    assert u["X.CII.M1"]["heading"] == "VI PHẠM QUY ĐỊNH VỀ X" and u["X.D8"]["parent_id"] == "X.CII.M1"
