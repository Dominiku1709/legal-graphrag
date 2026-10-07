import sys, pathlib, unicodedata
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from text_norm import normalize_text, normalize_tone


def test_tone():
    assert normalize_tone("xoá") == "xóa"
    assert normalize_tone("quý") == "quý"
    assert normalize_tone("uỷ ban") == "ủy ban"
    assert normalize_tone("hoàn") == "hoàn"


def test_chars():
    assert normalize_text("\u201cĐiều 1\u201d") == '"Điều 1"'
    assert normalize_text("\u00d0iều  1") == "Điều 1"


def test_nfd_input():
    assert normalize_text(unicodedata.normalize("NFD", "Điều")) == "Điều"
