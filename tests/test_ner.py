import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ner_bio import align_labels, to_bio  # noqa: E402
from ner_rules import tag  # noqa: E402


def labels(text, mode="van_ban"):
    return [(e["label"], e["text"]) for e in tag(text, mode)]


def test_cum_dai_nhat_thang():
    t = "bên kiểm soát và xử lý dữ liệu cá nhân phải thông báo"
    assert labels(t) == [("CHU_THE", "bên kiểm soát và xử lý dữ liệu cá nhân")]


def test_ngay_thang_khong_phai_thoi_han():
    assert labels("Luật này có hiệu lực thi hành từ ngày 01 tháng 01 năm 2026.") == []
    assert ("THOI_HAN", "72 giờ") in labels("chậm nhất là 72 giờ kể từ khi phát hiện")


def test_muc_phat():
    assert labels("bằng một phần hai mức phạt tiền") == [("MUC_PHAT", "một phần hai")]
    assert labels("là 03 tỷ đồng.") == [("MUC_PHAT", "03 tỷ đồng")]


def test_khong_gan_du_lieu_ca_nhan_chung_chung():
    assert labels("xử lý dữ liệu cá nhân") == []


def test_che_do_cau_hoi():
    assert ("KHAI_NIEM", "chuyển dữ liệu ra nước ngoài") in labels("chuyển dữ liệu ra nước ngoài", "cau_hoi")
    assert labels("thông tin cá nhân của tôi", "cau_hoi") == []


def test_bio_va_can_chinh():
    text = "trong thời gian 60 ngày kể từ"
    words = ["trong", "thời_gian", "60", "ngày", "kể", "từ"]
    tags, broken = to_bio(text, tag(text), words)
    assert tags == ["O", "O", "B-THOI_HAN", "I-THOI_HAN", "O", "O"] and broken == 0
    fake = lambda w: [w[:2] + "@@", w[2:]] if len(w) > 3 else [w]   # gia lap tokenizer BPE
    pieces, labs = align_labels(words, tags, fake)
    assert pieces[:4] == ["tr@@", "ong", "th@@", "ời_gian"] and labs[1:5] == [0, -100, 0, -100]
    assert pieces[4] == "60" and labs[5] == 7            # B-THOI_HAN
    assert labs[0] == -100 and labs[-1] == -100 and len(labs) == len(pieces) + 2
